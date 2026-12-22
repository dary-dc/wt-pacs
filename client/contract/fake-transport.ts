/**
 * A WebTransport stand-in on the global scope. Both implementations reach for
 * `new WebTransport(...)` there — the TS one directly, the WASM one through web_sys — so one
 * fake drives either, in Node, with no browser and no server.
 * It speaks the format in ../transport/ts/wire.ts: `[4B LE len][JSON]` on control,
 * `[4B BE len][4B BE index][codestream]` on a unidirectional stream.
 */
import { decodeFodMsg, encodeFodMsg, type FodMsg } from "../transport/ts/wire.ts";

/** web_sys checks `instanceof` on the bidi stream, which returns false for a bare object. */
class WebTransportBidirectionalStream {
  constructor(
    readonly readable: ReadableStream<Uint8Array>,
    readonly writable: WritableStream<Uint8Array>,
  ) {}
}

export function frameBytes(index: number, codestream: Uint8Array): Uint8Array<ArrayBuffer> {
  const inner = new Uint8Array(4 + codestream.length);
  new DataView(inner.buffer).setUint32(0, index, false);
  inner.set(codestream, 4);
  const out = new Uint8Array(4 + inner.length);
  new DataView(out.buffer).setUint32(0, inner.length, false);
  out.set(inner, 4);
  return out;
}

/** The hex of the one hash a dial pins, `""` when it pins none. */
export function pinnedHash(options: unknown): string {
  const value = (options as { serverCertificateHashes?: { value: Uint8Array }[] })?.serverCertificateHashes?.[0]?.value;
  return value ? [...value].map((b) => b.toString(16).padStart(2, "0")).join("") : "";
}

export class FakeTransport {
  static last: FakeTransport;
  /** How many transports have been constructed: a dial the client did not need shows up here. */
  static dials = 0;
  /** The next `n` dials fail — a path that is still gone when the client tries to come back. */
  static failNext = 0;
  /** The next `n` dials never settle — WebKit bug 319879, or a server that takes the CONNECT and is silent. */
  static hangNext = 0;
  /** ms before the next dials are ready: a slower path, for racing it against the other. */
  static openAfterMs = 0;
  /** Set, a dial pinning another hash is refused, as a browser's handshake refuses a certificate it was not given. */
  static pin = "";
  /** Every transport dialled, oldest first: a replaced one still open is a session left sending. */
  static all: FakeTransport[] = [];
  /** Set, the next dial is accepted and closed with it before the client opens a stream: a series refused at open. */
  static refuseNext: { closeCode: number; reason: string } | null = null;
  readonly ready: Promise<void>;
  readonly closed: Promise<{ closeCode: number; reason: string }>;
  readonly sent: Uint8Array[] = [];
  didClose = false;
  private abandon?: () => void;
  readonly incomingUnidirectionalStreams: ReadableStream<ReadableStream<Uint8Array>>;
  private uni!: ReadableStreamDefaultController<ReadableStream<Uint8Array>>;
  private control: ReadableStreamDefaultController<Uint8Array> | null = null;
  private settleClosed!: (info: { closeCode: number; reason: string }) => void;

  constructor(
    readonly url: string,
    readonly options: unknown,
  ) {
    const failed = FakeTransport.failNext > 0;
    if (failed) FakeTransport.failNext -= 1;
    const refuse = failed || (FakeTransport.pin !== "" && pinnedHash(options) !== FakeTransport.pin);
    const hang = !refuse && FakeTransport.hangNext > 0;
    if (hang) FakeTransport.hangNext -= 1;
    // As Chrome does, `close()` on a dial still connecting rejects its `ready` at once.
    this.ready = refuse
      ? Promise.reject(new Error("dial refused"))
      : hang
        ? new Promise((_, reject) => { this.abandon = () => reject(new Error("close() is called while connecting.")); })
        : FakeTransport.openAfterMs
          ? new Promise((resolve) => setTimeout(resolve, FakeTransport.openAfterMs))
          : Promise.resolve();
    this.ready.catch(() => {});
    const refusal = FakeTransport.refuseNext;
    FakeTransport.refuseNext = null;
    if (refusal) void this.ready.then(() => this.serverClose(refusal.closeCode, refusal.reason));
    this.closed = new Promise((resolve) => {
      this.settleClosed = resolve;
    });
    this.incomingUnidirectionalStreams = new ReadableStream({
      start: (c) => {
        this.uni = c;
      },
    });
    FakeTransport.last = this;
    FakeTransport.all.push(this);
    FakeTransport.dials += 1;
  }

  /** The server goes away. `endStreams: false` settles `closed` and leaves the media stream open,
   *  which separates the two signals a client could be learning from. */
  serverClose(closeCode = 0, reason = "server closed the session", endStreams = true) {
    if (this.didClose) return;
    this.didClose = true;
    if (endStreams) {
      try {
        this.uni.close();
      } catch {
        /* already closed */
      }
    }
    this.settleClosed({ closeCode, reason });
  }

  async createBidirectionalStream() {
    if (this.didClose) throw new Error("Connection lost.");
    return new WebTransportBidirectionalStream(
      new ReadableStream({ start: (c) => void (this.control = c) }),
      new WritableStream({ write: (chunk) => void this.sent.push(chunk) }),
    );
  }

  /** The server refusing a frame: one `frame_error` on control, which is how a range is refused. */
  pushRefusal(index: number, reason: string) {
    this.control?.enqueue(encodeFodMsg({ op: "frame_error", frame_index: index, reason }));
  }

  /** The server ending a fill having written none of `next..=to`: one `fill_ended` on control. */
  pushFillEnded(next: number, to: number) {
    this.control?.enqueue(encodeFodMsg({ op: "fill_ended", next, to }));
  }

  /** One frame on its own uni stream — the per-frame mode. */
  pushFrame(index: number, codestream: Uint8Array) {
    this.pushOnOneStream([[index, codestream]]);
  }

  /** One media stream, ended after its chunks: a byte stream, as a WebTransport receive stream
   *  is — only those take a BYOB reader. Enqueueing detaches, so each chunk is its own. */
  private pushMediaStream(chunks: Uint8Array<ArrayBuffer>[]) {
    this.uni.enqueue(
      new ReadableStream({
        type: "bytes",
        start(c) {
          for (const chunk of chunks) c.enqueue(chunk);
          c.close();
        },
      }),
    );
  }

  /** One frame split across `chunks` reads — a real link delivers a frame in many. */
  pushFrameInChunks(index: number, codestream: Uint8Array, chunks: number) {
    const whole = frameBytes(index, codestream);
    const per = Math.ceil(whole.length / chunks);
    const parts = [];
    for (let at = 0; at < whole.length; at += per) parts.push(whole.slice(at, at + per));
    this.pushMediaStream(parts);
  }

  /** One frame whose `chunks` arrive `everyMs` apart — a link slower than the frame. */
  trickleFrame(index: number, codestream: Uint8Array, chunks: number, everyMs: number) {
    const whole = frameBytes(index, codestream);
    const per = Math.ceil(whole.length / chunks);
    this.uni.enqueue(
      new ReadableStream({
        type: "bytes",
        start(c) {
          let at = 0;
          const next = () => {
            if (at >= whole.length) return c.close();
            c.enqueue(whole.slice(at, (at += per)));
            setTimeout(next, everyMs);
          };
          next();
        },
      }),
    );
  }

  /** A frame whose stream ends after `sent` codestream bytes — the server truncating it. */
  pushTruncatedFrame(index: number, codestream: Uint8Array, sent: number) {
    this.pushMediaStream([frameBytes(index, codestream).slice(0, 8 + sent)]);
  }

  /** A frame whose envelope names a length no client reads, on a stream the server goes on writing;
   *  whether the client cancelled it, which a browser sends as the stream's stop. */
  pushUnreadableFrame(index: number): () => boolean {
    const head = new Uint8Array(16);
    new DataView(head.buffer).setUint32(0, 2, false);
    new DataView(head.buffer).setUint32(4, index, false);
    let cancelled = false;
    this.uni.enqueue(
      new ReadableStream({ type: "bytes", start: (c) => c.enqueue(head), cancel: () => void (cancelled = true) }),
    );
    return () => cancelled;
  }

  /** A frame's head and half its body on a stream left open, as one still in flight; whether the client cancelled it. */
  pushFrameInFlight(index: number, codestream: Uint8Array): () => boolean {
    const whole = frameBytes(index, codestream);
    let cancelled = false;
    this.uni.enqueue(
      new ReadableStream({
        type: "bytes",
        start: (c) => c.enqueue(whole.slice(0, 8 + (codestream.length >> 1))),
        cancel: () => void (cancelled = true),
      }),
    );
    return () => cancelled;
  }

  /** Several frames on one uni stream in one chunk — the shared mode. */
  pushOnOneStream(frames: [number, Uint8Array][]) {
    const parts = frames.map(([i, c]) => frameBytes(i, c));
    const total = parts.reduce((n, p) => n + p.length, 0);
    const merged = new Uint8Array(total);
    let at = 0;
    for (const p of parts) {
      merged.set(p, at);
      at += p.length;
    }
    this.pushMediaStream([merged]);
  }

  controlMessages(): FodMsg[] {
    return this.sent.map((b) => decodeFodMsg(b));
  }

  close() {
    this.didClose = true;
    this.abandon?.();
  }
}

export function installFakeTransport() {
  (globalThis as Record<string, unknown>).WebTransport = FakeTransport;
  (globalThis as Record<string, unknown>).WebTransportBidirectionalStream =
    WebTransportBidirectionalStream;
}
