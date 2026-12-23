/**
 * A WebTransport stand-in for Node: one shared media uni, a control stream whose asks are served
 * FIFO by a server `tfMs` per frame behind a link of `rttMs`, and what it saw.
 */

/** `chunk`: bytes a piece, each a task apart; `cutAfter`: the media stream ends inside the first envelope;
 *  `plain`: the media stream is not a byte stream, so it has no BYOB reader; `failWrites`: every
 *  control write rejects. */
export type StubLink = {
  rttMs: number; tfMs: number; bytes: number; chunk?: number; cutAfter?: number; plain?: boolean; failWrites?: boolean;
};

export class StubTransport {
  static link: StubLink = { rttMs: 0, tfMs: 0, bytes: 16 };
  static last: StubTransport | null = null;
  options: unknown;

  readonly ready = Promise.resolve();
  /** The session watches this to notice a closure; a stub session never closes on its own. */
  readonly closed = new Promise<void>(() => {});
  readonly incomingUnidirectionalStreams: ReadableStream<ReadableStream<Uint8Array>>;
  readonly askOrder: number[] = [];
  /** Every control message's `op`, and the frames whose stream the client stopped (`openStream`'s). */
  readonly ops: string[] = [];
  readonly stopped: number[] = [];
  private incoming!: ReadableStreamDefaultController<ReadableStream<Uint8Array>>;
  maxInFlight = 0;
  private inFlight = 0;
  private serverFreeAt = 0;
  private media!: ReadableByteStreamController;
  private readonly link: StubLink;

  constructor(url: string, opts: unknown) {
    this.options = opts;
    this.link = StubTransport.link;
    StubTransport.last = this;
    const mediaStream = this.link.plain
      ? new ReadableStream<Uint8Array>({ start: (c) => void (this.media = c as unknown as ReadableByteStreamController) })
      : new ReadableStream({ type: "bytes", start: (c) => void (this.media = c) });
    this.incomingUnidirectionalStreams = new ReadableStream({
      start: (c) => {
        this.incoming = c;
        c.enqueue(mediaStream);
      },
    });
    // An opening fill, served behind the accept as the server serves `?ask=fill:a-b`.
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

  close() {}

  /** A stream of its own for frame `index`, `sent` bytes of its envelope on it and the rest held, as a server mid-write. */
  openStream(index: number, sent: number) {
    const env = envelope(index, this.link.bytes);
    this.incoming.enqueue(new ReadableStream({
      start: (c) => c.enqueue(env.slice(0, sent)),
      cancel: () => void this.stopped.push(index),
    }));
  }

  private onAsk(chunk: Uint8Array) {
    const len = new DataView(chunk.buffer, chunk.byteOffset, 4).getUint32(0, true);
    const msg = JSON.parse(new TextDecoder().decode(chunk.subarray(4, 4 + len)));
    this.ops.push(msg.op);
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
    // As a browser ends a stream: a BYOB read waiting on it resolves done with what it holds.
    setTimeout(() => {
      this.media.close();
      this.media.byobRequest?.respond(0);
    }, 0);
  }
}

function envelope(index: number, bytes: number): Uint8Array {
  const out = new Uint8Array(8 + bytes);
  const v = new DataView(out.buffer);
  v.setUint32(0, 4 + bytes, false);
  v.setUint32(4, index, false);
  for (let i = 0; i < bytes; i++) out[8 + i] = codestreamByte(index, i);
  return out;
}

export const codestreamByte = (index: number, i: number) => (index * 7 + i) & 255;
