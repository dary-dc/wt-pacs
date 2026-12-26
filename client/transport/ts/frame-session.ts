/**
 * What every session does whatever carries its bytes: one waiter per asked frame, a fill pushed
 * as it lands, refusals, and the reader of `[4B BE len][4B BE index][codestream…]`. The carrier —
 * WebTransport (`session.ts`) or a WebSocket (`ws-session.ts`) — only dials, sends and feeds bytes.
 */

import { MAX_FRAME_LEN, type FodMsg } from "./wire.ts";

const FRAME_TIMEOUT_MS = 15_000;

export type ConnectOptions = {
  /** A fill the session URL carries, served behind the accept. docs/ARCHITECTURE.md */
  fill?: OpeningFill;
  /** Wire buffers to keep for reuse; 0 allocates one per frame. docs/decode/README.md §The wire buffer ring */
  wireBuffers?: number;
  /** ms: a dial whose `ready` has not settled by then is closed and rejected with a `DialTimeoutError`.
   *  docs/ARCHITECTURE.md §A dial that never settles */
  dialMs?: number;
  /** The list offered at the dial; WebTransport only. docs/WIRE.md §The list */
  list?: boolean;
  /** The transport file's `ws_url`: where the WebSocket is when not on the QUIC URL's host and port. WebSocket only. */
  wsUrl?: string;
};

export type OpeningFill = {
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

type Waiter = {
  resolve: (v: { bytes: Uint8Array; receivedMs: number }) => void;
  reject: (e: Error) => void;
  timer: ReturnType<typeof setTimeout>;
  onHead?: () => void;
};

/** A fill pushed as it lands: what is still owed, and where each frame goes. No timer per frame. */
type Fill = {
  pending: Set<number>;
  askMs: number;
  onFrame: (f: FrameResult) => void;
  onError: (frameIndex: number, reason: string) => void;
};

/**
 * The ring: a frame is read into a buffer the consumer hands back, so a fill's peak is the pool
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
  private waiters = new Map<number, Waiter>();
  private fill: Fill | null = null;
  /** Frames whose head is read and whose body is not: a list that drops one still takes it. */
  private readonly arriving = new Set<number>();
  /** Set once the server says it takes the list; `onList` then runs, once. docs/WIRE.md §The list */
  takesList = false;
  onList?: () => void;
  /** `performance.now()` of the last byte any stream delivered: what a dead path stops moving. */
  private lastByteAt = 0;
  private reads = 0;
  /** Set once the session is gone; a waiter armed after this would only reach the timeout. */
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
    const fill = this.fill;
    this.fill = null;
    for (const [index, w] of this.waiters) {
      clearTimeout(w.timer);
      w.reject(new Error(`frame ${index} unavailable: ${this.closedReason}`));
    }
    this.waiters.clear();
    // A fill that lost a frame is not complete: what it was still owed is named, not dropped.
    if (fill) for (const index of fill.pending) fill.onError(index, this.closedReason);
  }

  /** Gone, though the bytes already here are still read: a frame they cut short is then a loss of the session's, not a refusal. */
  protected markClosed(reason: string) {
    this.closedReason ??= reason;
  }

  /** Throws, rather than rejecting, so a refused ask never reaches the wire. */
  private armWaiter(frameIndex: number, onHead?: () => void): Promise<{ bytes: Uint8Array; receivedMs: number }> {
    if (this.closedReason) throw new Error(`frame ${frameIndex} unavailable: ${this.closedReason}`);
    if (this.waiters.has(frameIndex)) throw new Error(`frame ${frameIndex} already requested`);
    return new Promise((resolve, reject) => {
      const armedAt = performance.now();
      // Late when the session goes quiet, not when the ask is old: a long burst still owes its tail.
      const expire = () => {
        const quiet = performance.now() - Math.max(armedAt, this.lastByteAt);
        if (quiet < FRAME_TIMEOUT_MS) return void (w.timer = setTimeout(expire, FRAME_TIMEOUT_MS - quiet));
        this.waiters.delete(frameIndex);
        const late = new Error(`timeout waiting for frame ${frameIndex}: no byte for ${FRAME_TIMEOUT_MS} ms`);
        reject(Object.assign(late, { name: "FrameTimeoutError" }));
      };
      const w = { resolve, reject, timer: setTimeout(expire, FRAME_TIMEOUT_MS), onHead };
      this.waiters.set(frameIndex, w);
    });
  }

  /** An asked frame settles its waiter; a fill frame goes straight to the fill's callback. */
  private deliver(frameIndex: number, bytes: Uint8Array, receivedMs: number) {
    const fill = this.fill;
    const owed = fill?.pending.delete(frameIndex) ?? false;
    const w = this.takeWaiter(frameIndex);
    if (w) return void w.resolve({ bytes, receivedMs });
    if (fill && owed) {
      fill.onFrame(toResult(frameIndex, fill.askMs, bytes, receivedMs));
    }
  }

  protected failWaiter(frameIndex: number, reason: string) {
    const w = this.takeWaiter(frameIndex);
    const owed = this.fill?.pending.delete(frameIndex) ?? false;
    if (w) w.reject(new Error(`frame ${frameIndex} unavailable: ${reason}`));
    else if (owed) this.fill?.onError(frameIndex, reason);
  }

  private takeWaiter(frameIndex: number): Waiter | undefined {
    this.arriving.delete(frameIndex);
    const w = this.waiters.get(frameIndex);
    if (w) {
      clearTimeout(w.timer);
      this.waiters.delete(frameIndex);
    }
    return w;
  }

  protected onControl(msg: FodMsg) {
    if (msg.op === "frame_error") this.failWaiter(msg.frame_index, msg.reason ?? "frame error");
    if (msg.op === "list" && !this.takesList) (this.takesList = true), this.onList?.();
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
    const onHead = (index: number) => {
      this.arriving.add(index);
      try {
        this.waiters.get(index)?.onHead?.();
      } catch (e) {
        this.failWaiter(index, `onHead threw: ${(e as Error)?.message ?? e}`);
      }
    };
    const reader = stream.getReader();
    const buf = new ByteAccumulator(onRead);
    try {
      for (;;) {
        const env = await readEnvelope(reader, buf, this.wire, onHead);
        if (!env) break;
        if (env.ok) {
          this.deliver(env.index, env.codestream, performance.now());
          continue;
        }
        // One stream carrying the whole run loses every frame behind the cut one too.
        if (env.index >= 0) this.failWaiter(env.index, env.lost);
        break;
      }
    } catch {
      /* stream ended */
    }
    // The stop on a stream left unread, so the server drops its rest; the session goes on. docs/WIRE.md#fod-messages
    await reader.cancel().catch(() => {});
  }

  /** `onHead` runs once the frame's envelope head is read, before its body. */
  async requestFrame(frameIndex: number, onHead?: () => void): Promise<FrameResult> {
    const askMs = performance.now();
    const pending = this.armWaiter(frameIndex, onHead);
    const armed = this.waiters.get(frameIndex)!;
    try {
      await this.sendFod({ op: "request_frame", frame: frameIndex });
    } catch (e) {
      pending.catch(() => {});
      if (this.waiters.get(frameIndex) === armed) this.takeWaiter(frameIndex);
      throw e;
    }
    const { bytes, receivedMs } = await pending;
    return toResult(frameIndex, askMs, bytes, receivedMs);
  }

  /**
   * A fill pushed as it lands, on the wire as `stream_frames`: no waiter and no timer per frame,
   * so `endStream()` or a later fill simply drops what is still owed. docs/CLIENTS.md#fills-are-pushed
   */
  fillFrames(
    from: number,
    to: number,
    onFrame: (f: FrameResult) => void,
    onError: (frameIndex: number, reason: string) => void = () => {},
  ): number {
    if (to < from) throw new Error("fillFrames: to < from");
    if (this.closedReason) throw new Error(`session unavailable: ${this.closedReason}`);
    const askMs = this.armFill(from, to, onFrame, onError);
    // A write that fails means the session is going, and its closure names what the fill owed.
    this.sendFod({ op: "stream_frames", from, to }).catch(() => {});
    return askMs;
  }

  protected armFill(
    from: number,
    to: number,
    onFrame: (f: FrameResult) => void,
    onError: (frameIndex: number, reason: string) => void,
  ): number {
    const pending = new Set<number>();
    for (let i = from; i <= to; i++) pending.add(i);
    return this.arm(pending, onFrame, onError);
  }

  private arm(pending: Set<number>, onFrame: (f: FrameResult) => void, onError: (frameIndex: number, reason: string) => void): number {
    const askMs = performance.now();
    this.fill = { pending, askMs, onFrame, onError };
    return askMs;
  }

  /** The frames of `order`'s inclusive ranges, pushed as a fill is, on the wire as `want`; replaces the last fill or list. */
  want(order: [number, number][], onFrame: (f: FrameResult) => void, onError: (frameIndex: number, reason: string) => void = () => {}) {
    if (this.closedReason) throw new Error(`session unavailable: ${this.closedReason}`);
    const pending = new Set<number>();
    for (const [a, b] of order) for (let i = a; a <= b ? i <= b : i >= b; i += a <= b ? 1 : -1) pending.add(i);
    // A begun frame finishes on the server, so the page takes it whatever the new list names.
    for (const i of this.arriving) if (this.fill?.pending.has(i)) pending.add(i);
    this.arm(pending, onFrame, onError);
    this.sendFod({ op: "want", order }).catch(() => {});
  }

  async endStream() {
    this.fill = null;
    await this.sendFod({ op: "end_stream" });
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
  onHead: (index: number) => void,
): Promise<Envelope | null> {
  if (!(await fillTo(reader, buf, 4))) return null;
  const len = be32(buf.take(4));
  if (!(await fillTo(reader, buf, 4))) return { ok: false, index: -1, lost: "truncated before its index" };
  const index = be32(buf.take(4));
  if (len < 4 || len > MAX_FRAME_LEN) return { ok: false, index, lost: `invalid frame length ${len}` };
  onHead(index);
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
