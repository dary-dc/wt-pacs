/**
 * A WebTransport stand-in for Node: one shared media uni, a control stream whose asks are served
 * FIFO by a server `tfMs` per frame behind a link of `rttMs`, and what it saw.
 */

/** `chunk`: bytes a piece, each a task apart; `cutAfter`: the media stream ends inside the first envelope;
 *  `failWrites`: every control write rejects. */
export type StubLink = {
  rttMs: number; tfMs: number; bytes: number; chunk?: number; cutAfter?: number; failWrites?: boolean;
};

function decoded(chunk: Uint8Array) {
  const len = new DataView(chunk.buffer, chunk.byteOffset, 4).getUint32(0, true);
  return JSON.parse(new TextDecoder().decode(chunk.subarray(4, 4 + len)));
}

export class StubTransport {
  static link: StubLink = { rttMs: 0, tfMs: 0, bytes: 16 };
  static last: StubTransport | null = null;
  options: unknown;

  readonly ready = Promise.resolve();
  /** The session watches this to notice a closure; a stub session never closes on its own. */
  readonly closed = new Promise<void>(() => {});
  readonly incomingUnidirectionalStreams: ReadableStream<ReadableStream<Uint8Array>>;
  readonly askOrder: number[] = [];
  maxInFlight = 0;
  private inFlight = 0;
  private serverFreeAt = 0;
  private media!: ReadableByteStreamController;
  private readonly link: StubLink;

  constructor(url: string, opts: unknown) {
    this.options = opts;
    this.link = StubTransport.link;
    StubTransport.last = this;
    const mediaStream = new ReadableStream({ type: "bytes", start: (c) => void (this.media = c) });
    this.incomingUnidirectionalStreams = new ReadableStream({
      start: (c) => c.enqueue(mediaStream),
    });
    // An opening fill, served behind the accept as the server serves what `fod::ask_in_address` reads.
    const fill = /[?&]ask=fill:(\d+)-(\d+)/.exec(url);
    if (fill) for (let i = Number(fill[1]); i <= Number(fill[2]); i++) this.send(envelope(i, this.link.bytes));
  }

  async createBidirectionalStream() {
    const readable = new ReadableStream<Uint8Array>();
    const writable = new WritableStream<Uint8Array>({
      write: (chunk) => {
        if (this.link.failWrites) throw new Error("the control stream was reset");
        this.onAsk(chunk);
      },
    });
    return { readable, writable };
  }

  /** Unidirectional opens it takes before rejecting one, as Chromium does when no stream is free. */
  unisFree = Infinity;
  /** Each `want` as it was written: its carrier and its first frame. */
  readonly lists: { on: "control" | "uni"; first: number }[] = [];

  /** ms each open takes, in turn; a stream's place in `lists` is its write's, as its ID would be its open's. */
  openMs: number[] = [];

  async createUnidirectionalStream() {
    if (this.unisFree <= 0) throw new Error("no stream available");
    this.unisFree -= 1;
    const ms = this.openMs.shift();
    if (ms) await new Promise((r) => setTimeout(r, ms));
    return new WritableStream<Uint8Array>({ write: (chunk) => void this.lists.push({ on: "uni", first: decoded(chunk).order[0][0] }) });
  }

  close() {}

  private onAsk(chunk: Uint8Array) {
    const msg = decoded(chunk);
    if (msg.op === "want") this.lists.push({ on: "control", first: msg.order[0][0] });
    if (msg.op !== "request_frame") return;
    const { rttMs, tfMs, bytes } = this.link;
    this.askOrder.push(msg.frame);
    this.inFlight += 1;
    this.maxInFlight = Math.max(this.maxInFlight, this.inFlight);
    const now = performance.now();
    const start = Math.max(now + rttMs / 2, this.serverFreeAt);
    this.serverFreeAt = start + tfMs;
    setTimeout(() => {
      this.inFlight -= 1;
      this.send(envelope(msg.frame, bytes));
    }, this.serverFreeAt + rttMs / 2 - now);
  }

  private send(env: Uint8Array) {
    const { chunk = env.length, cutAfter } = this.link;
    const end = cutAfter ?? env.length;
    for (let at = 0; at < end; at += chunk) {
      setTimeout(() => this.media.enqueue(env.slice(at, Math.min(at + chunk, end))), 0);
    }
    if (cutAfter === undefined) return;
    setTimeout(() => this.media.close(), 0);
  }
}

export function envelope(index: number, bytes: number): Uint8Array {
  const out = new Uint8Array(8 + bytes);
  const v = new DataView(out.buffer);
  v.setUint32(0, 4 + bytes, false);
  v.setUint32(4, index, false);
  for (let i = 0; i < bytes; i++) out[8 + i] = codestreamByte(index, i);
  return out;
}

export const codestreamByte = (index: number, i: number) => (index * 7 + i) & 255;
