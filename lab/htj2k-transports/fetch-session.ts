/**
 * Lab only: the HTTP arms' carrier behind the downloader's transport seam, the fill shape. A fill is one ranged GET of
 * `series.bin` from its first owed byte to its last frame's end; an ask aborts it and GETs the asked frame's range; the
 * next fill resumes from the first byte not received. Each GET's `nextHopProtocol` is posted on `htj2k-transports`.
 * docs/transport/evidence/exact-frames-under-loss.md §5, lab/htj2k-transports/README.md
 */

import { FrameSession, type ConnectOptions } from "../../client/transport/ts/frame-session.ts";
import type { FodMsg } from "../../client/transport/ts/wire.ts";

export type { ConnectOptions, FrameResult, OpeningFill } from "../../client/transport/ts/frame-session.ts";

/** One frame's envelope in `series.bin`: its first byte and its length, the 8-byte head included. */
type Range = [offset: number, length: number];

/** A GET under way: the frame its bytes are in, the next byte's offset, and the bytes of that frame read so far. */
type Read = { frame: number; to: number; pos: number; chunks: Uint8Array[]; abort: AbortController };

const report = new BroadcastChannel("htj2k-transports");
new PerformanceObserver((list) => {
  for (const e of list.getEntries() as PerformanceResourceTiming[]) {
    if (new URL(e.name).pathname === "/series.bin") report.postMessage({ protocol: e.nextHopProtocol });
  }
}).observe({ type: "resource", buffered: true });

export class TransportSession extends FrameSession {
  private running: Read | null = null;
  /** What the last aborted fill had read of the frame it was in. */
  private kept: Read | null = null;
  private closedAt: string | null = null;

  private constructor(
    private readonly url: string,
    private readonly ranges: Range[],
    options: ConnectOptions,
  ) {
    super(options);
  }

  /** `url`: `series.bin`'s, `?index=` the URL of its `series.index.json`; `&mutate=await-restored` is check 4's mutant. */
  static async connect(url: string, _certSha256: string, options: ConnectOptions = {}): Promise<TransportSession> {
    const u = new URL(url);
    const index = await (await fetch(u.searchParams.get("index")!, { cache: "no-store" })).json();
    const session = new TransportSession(`${u.origin}${u.pathname}`, index.ranges, options);
    const fill = options.fill;
    if (fill) {
      session.armFill(fill.from, fill.to, fill.onFrame, fill.onError);
      const issued = session.startFill(fill.from, fill.to);
      // Returning before the fill has landed is what lets an ask reach it: stacks.md §6.5 on claude/transport-design.
      if (u.searchParams.get("mutate") === "await-restored") await issued;
    }
    return session;
  }

  protected async sendFod(msg: FodMsg) {
    if (this.closedAt) throw new Error(this.closedAt);
    if (msg.op === "request_frame") {
      this.endFill();
      void this.get({ frame: msg.frame, to: msg.frame, pos: this.ranges[msg.frame][0], chunks: [], abort: new AbortController() });
    } else if (msg.op === "stream_frames") {
      this.endFill();
      void this.startFill(msg.from ?? 0, msg.to ?? msg.from ?? 0);
    } else if (msg.op === "end_stream") this.endFill();
  }

  private startFill(from: number, to: number): Promise<void> {
    const kept = this.kept?.frame === from ? this.kept : null;
    this.kept = null;
    this.running = { frame: from, to, pos: kept?.pos ?? this.ranges[from][0], chunks: kept?.chunks ?? [], abort: new AbortController() };
    return this.get(this.running);
  }

  private endFill() {
    if (!this.running) return;
    this.running.abort.abort();
    this.kept = this.running;
    this.running = null;
  }

  private async get(read: Read) {
    const [offset, length] = this.ranges[read.to];
    const range = `bytes=${read.pos}-${offset + length - 1}`;
    try {
      const response = await fetch(this.url, { headers: { Range: range }, cache: "no-store", signal: read.abort.signal });
      if (response.status !== 206 || !response.body) throw new Error(`GET ${range}: HTTP ${response.status}`);
      const reader = response.body.getReader();
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        this.take(read, value);
      }
      if (read.frame <= read.to) throw new Error(`GET ${range} ended at byte ${read.pos}`);
    } catch (e) {
      if (!read.abort.signal.aborted) this.failWaiter(read.frame, String((e as Error)?.message ?? e));
    }
  }

  /** Bytes in, every envelope they complete delivered; `read` is changed in place so an abort leaves it accurate. */
  private take(read: Read, chunk: Uint8Array) {
    read.chunks.push(chunk);
    read.pos += chunk.length;
    while (read.frame <= read.to) {
      const [offset, length] = this.ranges[read.frame];
      if (read.pos < offset + length) return;
      const bytes = concat(read.chunks);
      const rest = bytes.subarray(length);
      read.chunks = rest.length ? [rest] : [];
      read.frame += 1;
      void this.pumpFramedStream(once(bytes.subarray(0, length)));
    }
  }

  close() {
    this.closedAt ??= "session closed";
    this.endFill();
    this.failAll(this.closedAt);
  }
}

function concat(chunks: Uint8Array[]): Uint8Array {
  if (chunks.length === 1) return chunks[0];
  const out = new Uint8Array(chunks.reduce((n, c) => n + c.length, 0));
  let at = 0;
  for (const c of chunks) (out.set(c, at), (at += c.length));
  return out;
}

const once = (bytes: Uint8Array) => new ReadableStream<Uint8Array>({ start: (c) => (c.enqueue(bytes), c.close()) });
