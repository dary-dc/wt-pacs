/**
 * A WebTransport stand-in for Node: one shared media uni, a control stream whose lists' frames are
 * served in order by a server `tfMs` per frame behind a link of `rttMs`, and what it saw.
 */

/** `chunk`: bytes a piece, each a task apart; `cutAfter`: the media stream ends inside the first envelope;
 *  `failWrites`: every control write rejects. */
export type StubLink = {
  rttMs: number; tfMs: number; bytes: number; chunk?: number; cutAfter?: number; failWrites?: boolean;
};

export class StubTransport {
  static link: StubLink = { rttMs: 0, tfMs: 0, bytes: 16 };
  static last: StubTransport | null = null;
  options: unknown;

  readonly ready = Promise.resolve();
  /** The session watches this to notice a closure; a stub session never closes on its own. */
  readonly closed = new Promise<void>(() => {});
  readonly incomingUnidirectionalStreams: ReadableStream<ReadableStream<Uint8Array>>;
  /** Each `want` as it came, its `forget` included when sent. */
  readonly lists: { order: [number, number][]; forget?: number[] }[] = [];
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
    // An opening list, served behind the accept as the server serves what `fod::ask_in_address` reads.
    const list = /[?&]ask=list:(\d+)-(\d+)/.exec(url);
    if (list) for (let i = Number(list[1]); i <= Number(list[2]); i++) this.send(envelope(i, this.link.bytes));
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

  private onAsk(chunk: Uint8Array) {
    const len = new DataView(chunk.buffer, chunk.byteOffset, 4).getUint32(0, true);
    const msg = JSON.parse(new TextDecoder().decode(chunk.subarray(4, 4 + len)));
    if (msg.op !== "want") return;
    const { rttMs, tfMs, bytes } = this.link;
    this.lists.push({ order: msg.order, ...(msg.forget && { forget: msg.forget }) });
    for (const [a, b] of msg.order as [number, number][]) {
      for (let i = a; a <= b ? i <= b : i >= b; i += a <= b ? 1 : -1) {
        const now = performance.now();
        this.serverFreeAt = Math.max(now + rttMs / 2, this.serverFreeAt) + tfMs;
        setTimeout(() => this.send(envelope(i, bytes)), this.serverFreeAt + rttMs / 2 - now);
      }
    }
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
