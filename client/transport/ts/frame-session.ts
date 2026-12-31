/**
 * What every session does whatever carries its bytes: the newest list, its frames pushed as they
 * land, refusals, and the reader of `[4B BE len][4B BE index][codestream…]`. The carrier —
 * WebTransport (`session.ts`) or a WebSocket (`ws-session.ts`) — only dials, sends and feeds bytes.
 */

import { MAX_FRAME_LEN, type FodMsg } from "./wire.ts";

export type ConnectOptions = {
  /** A first list of one range the session URL carries, served behind the accept. docs/ARCHITECTURE.md */
  list?: OpeningList;
  /** Wire buffers to keep for reuse; 0 allocates one per frame. docs/decode/README.md §The wire buffer ring */
  wireBuffers?: number;
  /** ms: a dial whose `ready` has not settled by then is closed and rejected with a `DialTimeoutError`.
   *  docs/ARCHITECTURE.md §A dial that never settles */
  dialMs?: number;
  /** The transport file's `ws_url`: where the WebSocket is when not on the QUIC URL's host and port. WebSocket only. */
  wsUrl?: string;
};

/** `from` to `to`, either way. */
export type OpeningList = {
  from: number;
  to: number;
  onFrame: (f: FrameResult) => void;
  onError: (frameIndex: number, reason: string) => void;
};

/** Times are `performance.now()` milliseconds; `lastChunkMs` is when the whole envelope was parsed. */
export type FrameResult = {
  frameIndex: number;
  bytes: Uint8Array;
  timing: { askMs: number; lastChunkMs: number };
};

/** Closes a dial whose `ready` outlives `ms`, so an abandoned dial leaves nothing open; no `ms`, no deadline. */
export function settleWithin(ready: Promise<unknown>, close: () => void, ms?: number): Promise<void> {
  if (!ms) return ready.then(() => {});
  let timer: ReturnType<typeof setTimeout> | undefined;
  const late = new Promise<never>((_, reject) => {
    timer = setTimeout(() => {
      // First: `close()` rejects a connecting `ready` at once, and the race must see this error.
      reject(Object.assign(new Error(`the dial did not settle in ${ms} ms`), { name: "DialTimeoutError" }));
      close();
    }, ms);
  });
  return Promise.race([ready, late]).then(() => {}).finally(() => clearTimeout(timer));
}

export function closedReasonOf(info: { closeCode?: number; reason?: string } | undefined): string {
  const code = info?.closeCode ?? 0;
  const why = info?.reason ? `: ${info.reason}` : "";
  return `session closed (code ${code})${why}`;
}

/** The newest list: what it still owes, and where each frame goes. Every frame that arrives is taken, listed or not,
 *  since the server finishes what it wrote. No timer per frame. */
type List = {
  pending: Set<number>;
  askMs: number;
  onFrame: (f: FrameResult) => void;
  onError: (frameIndex: number, reason: string) => void;
};

/**
 * The ring: a frame is read into a buffer the consumer hands back, so a list's peak is the pool
 * and not the series. A buffer too small for the frame being read is dropped rather than grown.
 */
class WireBuffers {
  private free: ArrayBuffer[] = [];

  constructor(private readonly cap: number) {}

  take(len: number): Uint8Array {
    const buf = this.free.pop();
    return new Uint8Array(buf && buf.byteLength >= len ? buf : new ArrayBuffer(len), 0, len);
  }

  release(buffer: ArrayBuffer) {
    if (this.free.length < this.cap) this.free.push(buffer);
  }
}

export abstract class FrameSession {
  private list: List | null = null;
  /** `performance.now()` of the last byte any stream delivered: what a dead path stops moving. */
  private lastByteAt = 0;
  private reads = 0;
  /** Set once the session is gone. */
  private closedReason: string | null = null;
  private readonly wire: WireBuffers;

  protected constructor(options: ConnectOptions) {
    this.wire = new WireBuffers(options.wireBuffers ?? 0);
  }

  protected abstract sendFod(msg: FodMsg): Promise<void>;

  abstract close(): void;

  /** First reason wins: the stream ending and `closed` settling are the same event twice. */
  protected failAll(reason: string) {
    this.closedReason ??= reason;
    const list = this.list;
    this.list = null;
    // A list that lost a frame is not complete: what it was still owed is named, not dropped.
    if (list) for (const index of list.pending) list.onError(index, this.closedReason);
  }

  /** Gone, though the bytes already here are still read: a frame they cut short is then a loss of the session's, not a refusal. */
  protected markClosed(reason: string) {
    this.closedReason ??= reason;
  }

  private deliver(frameIndex: number, bytes: Uint8Array, receivedMs: number) {
    const list = this.list;
    list?.pending.delete(frameIndex);
    list?.onFrame(toResult(frameIndex, list.askMs, bytes, receivedMs));
  }

  protected failFrame(frameIndex: number, reason: string) {
    if (this.list?.pending.delete(frameIndex)) this.list.onError(frameIndex, reason);
  }

  protected onControl(msg: FodMsg) {
    if (msg.op === "frame_error") this.failFrame(msg.frame_index, msg.reason ?? "frame error");
  }

  protected newAccumulator(): ByteAccumulator {
    return new ByteAccumulator(() => (this.lastByteAt = performance.now()));
  }

  /** Read envelopes until the stream ends. docs/CLIENTS.md#a-truncated-frame-is-a-failure */
  protected async pumpFramedStream(stream: ReadableStream<Uint8Array>) {
    const onRead = () => {
      this.lastByteAt = performance.now();
      this.reads += 1;
    };
    const reader = stream.getReader();
    const buf = new ByteAccumulator(onRead);
    try {
      for (;;) {
        const env = await readEnvelope(reader, buf, this.wire);
        if (!env) break;
        if (env.ok) {
          this.deliver(env.index, env.codestream, performance.now());
          continue;
        }
        // One stream carrying the whole run loses every frame behind the cut one too.
        if (env.index >= 0) this.failFrame(env.index, env.lost);
        break;
      }
    } catch {
      /* stream ended */
    }
    // The stop on a stream left unread, so the server drops its rest; the session goes on. docs/WIRE.md#fod-messages
    await reader.cancel().catch(() => {});
  }

  /** The list, on the wire as `want`, replacing the last; `forget` names the frames had here to be written again.
   *  docs/WIRE.md §The list */
  want(
    order: [number, number][],
    forget: number[],
    onFrame: (f: FrameResult) => void,
    onError: (frameIndex: number, reason: string) => void = () => {},
  ) {
    if (this.closedReason) throw new Error(`session unavailable: ${this.closedReason}`);
    this.arm(order, onFrame, onError);
    // A write that fails means the session is going, and its closure names what the list owed.
    this.sendFod(forget.length ? { op: "want", order, forget } : { op: "want", order }).catch(() => {});
  }

  /** A list the server is already serving, as the dial's opening ask is. */
  protected arm(order: [number, number][], onFrame: (f: FrameResult) => void, onError: (frameIndex: number, reason: string) => void) {
    const pending = new Set<number>();
    for (const [a, b] of order) for (let i = a; a <= b ? i <= b : i >= b; i += a <= b ? 1 : -1) pending.add(i);
    this.list = { pending, askMs: performance.now(), onFrame, onError };
  }

  stats() {
    return {
      closed: this.closedReason,
      lastByteAt: this.lastByteAt,
      mediaReads: this.reads,
    };
  }

  /** A wire buffer the consumer has finished with, back into the ring. */
  releaseWireBuffer(buffer: ArrayBuffer) {
    this.wire.release(buffer);
  }
}

function toResult(frameIndex: number, askMs: number, bytes: Uint8Array, receivedMs: number): FrameResult {
  return { frameIndex, bytes, timing: { askMs, lastChunkMs: receivedMs } };
}

/** A frame off a media stream, or the index of the one a stream that ended mid-frame lost. */
type Envelope =
  | { ok: true; index: number; codestream: Uint8Array }
  | { ok: false; index: number; lost: string };

const be32 = (b: Uint8Array) => new DataView(b.buffer, b.byteOffset, 4).getUint32(0, false);
export const le32 = (b: Uint8Array) => new DataView(b.buffer, b.byteOffset, 4).getUint32(0, true);

/** Read until `buf` holds `n` bytes; false when the stream ended before that. */
export async function fillTo(
  reader: ReadableStreamDefaultReader<Uint8Array>,
  buf: ByteAccumulator,
  n: number,
): Promise<boolean> {
  while (buf.length < n) {
    const { value, done } = await reader.read();
    if (done) return false;
    if (value) buf.push(value);
  }
  return true;
}

/** `[4B BE len][4B BE index][codestream…]`: the index is read first so a loss can be named. */
async function readEnvelope(
  reader: ReadableStreamDefaultReader<Uint8Array>,
  buf: ByteAccumulator,
  wire: WireBuffers,
): Promise<Envelope | null> {
  if (!(await fillTo(reader, buf, 4))) return null;
  const len = be32(buf.take(4));
  if (!(await fillTo(reader, buf, 4))) return { ok: false, index: -1, lost: "truncated before its index" };
  const index = be32(buf.take(4));
  if (len < 4 || len > MAX_FRAME_LEN) return { ok: false, index, lost: `invalid frame length ${len}` };
  if (!(await fillTo(reader, buf, len - 4))) return { ok: false, index, lost: `truncated: ${buf.length} of ${len - 4} bytes` };
  return { ok: true, index, codestream: buf.take(len - 4, wire.take(len - 4)) };
}

export class ByteAccumulator {
  private parts: Uint8Array[] = [];
  private len = 0;

  constructor(private onBytes: () => void) {}

  push(chunk: Uint8Array) {
    this.onBytes();
    this.parts.push(chunk);
    this.len += chunk.length;
  }

  get length() {
    return this.len;
  }

  /** Consume `n` bytes from the front, into `out` when the caller owns a buffer for them. */
  take(n: number, out: Uint8Array = new Uint8Array(n)): Uint8Array {
    if (n > this.len) throw new Error("take past length");
    let filled = 0;
    while (filled < n) {
      const head = this.parts[0];
      const need = n - filled;
      if (head.length <= need) {
        out.set(head, filled);
        filled += head.length;
        this.parts.shift();
      } else {
        out.set(head.subarray(0, need), filled);
        this.parts[0] = head.subarray(need);
        filled += need;
      }
    }
    this.len -= n;
    return out;
  }
}
