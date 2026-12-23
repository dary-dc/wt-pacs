/**
 * Option C's client end, in place of the TS session module (the runner serves it at that module's path): the view's
 * downloader owns the one WebTransport session the relay serves; the exact series' downloader, another worker, is its
 * guest over a BroadcastChannel. A dial URL whose query carries `one=exact` is the guest. lab/exact-race/README.md
 */

import { decodeFodBody, encodeFodMsg, hexToBytes, type FodMsg } from "../../client/transport/ts/wire.ts";
import {
  ByteAccumulator,
  closedReasonOf,
  fillTo,
  FrameSession,
  le32,
  openingAskUrl,
  settleWithin,
  type ConnectOptions,
} from "../../client/transport/ts/frame-session.ts";

const VIEW = 0;
const EXACT = 1;

/** Owner → guest: `opened`, `chunk` (a media stream's bytes, its `stream` the owner's count), `end` (`cut` when the stream errored), `control`, `closed`. Guest → owner: `open`, `fod`. */
type Note =
  | { op: "open" }
  | { op: "opened" }
  | { op: "fod"; msg: FodMsg }
  | { op: "control"; msg: FodMsg }
  | { op: "chunk"; stream: number; bytes: Uint8Array }
  | { op: "end"; stream: number; cut: boolean }
  | { op: "closed"; reason: string };

const channel = () => new BroadcastChannel("exact-race-one-session");

export class TransportSession {
  static connect(url: string, certSha256: string, options: ConnectOptions = {}): Promise<FrameSession> {
    return new URL(url).searchParams.get("one") === "exact" ? Guest.connect(options) : Owner.connect(url, certSha256, options);
  }
}

class Owner extends FrameSession {
  private readonly notes = channel();
  private exact: Promise<WritableStreamDefaultWriter<Uint8Array>> | null = null;
  private streams = 0;

  private constructor(
    private readonly transport: WebTransport,
    private readonly control: WritableStreamDefaultWriter<Uint8Array>,
    options: ConnectOptions,
  ) {
    super(options);
  }

  static async connect(wtUrl: string, certSha256: string, options: ConnectOptions): Promise<Owner> {
    const fill = options.fill;
    const pinned = certSha256 ? { serverCertificateHashes: [{ algorithm: "sha-256", value: hexToBytes(certSha256) }] } : {};
    const transport = new WebTransport(fill ? openingAskUrl(wtUrl, fill) : wtUrl, pinned);
    await settleWithin(transport.ready, () => transport.close(), options.dialMs);
    const { readable, writable } = await openControl(transport, VIEW);
    const session = new Owner(transport, writable, options);
    if (fill) session.armFill(fill.from, fill.to, fill.onFrame, fill.onError);
    transport.closed.then(closedReasonOf, (err) => `session closed: ${err?.message ?? String(err)}`).then((why) => session.gone(why));
    session.notes.onmessage = (e: MessageEvent<Note>) => void session.fromGuest(e.data);
    session.pumpUni(transport.incomingUnidirectionalStreams);
    session.pumpControl(readable, (msg) => session.onControl(msg));
    return session;
  }

  private gone(reason: string) {
    if (this.stats().closed) return;
    this.failAll(reason);
    this.notes.postMessage({ op: "closed", reason } satisfies Note);
    this.notes.close();
  }

  /** One exact control stream a session, opened at the guest's first `open`; its writes wait for it. */
  private async fromGuest(note: Note) {
    if (note.op === "open") {
      this.exact ??= openControl(this.transport, EXACT).then(({ readable, writable }) => {
        this.pumpControl(readable, (msg) => this.notes.postMessage({ op: "control", msg } satisfies Note));
        return writable;
      });
      await this.exact;
      this.notes.postMessage({ op: "opened" } satisfies Note);
    } else if (note.op === "fod") {
      await (await this.exact)?.write(encodeFodMsg(note.msg));
    }
  }

  /** Each media stream's first byte names its series: the view's are read here, the exact's handed to the guest. */
  private async pumpUni(incoming: ReadableStream<ReadableStream<Uint8Array>>) {
    const reader = incoming.getReader();
    try {
      for (;;) {
        const { value: stream, done } = await reader.read();
        if (done || !stream) break;
        void this.route(stream.getReader());
      }
    } catch {
      /* session closed */
    } finally {
      this.gone("session closed: the media stream ended");
    }
  }

  private async route(reader: ReadableStreamDefaultReader<Uint8Array>) {
    let first = await reader.read();
    while (!first.done && first.value.length === 0) first = await reader.read();
    if (first.done) return;
    const rest = first.value.subarray(1);
    if (first.value[0] === VIEW) return void this.pumpFramedStream(prepend(rest, reader));
    const stream = ++this.streams;
    // One session, one silence: the exact series' bytes keep the view's stall watch quiet too.
    const send = (bytes: Uint8Array) => {
      this["lastByteAt"] = performance.now();
      if (bytes.length) this.notes.postMessage({ op: "chunk", stream, bytes } satisfies Note);
    };
    send(rest);
    let cut = false;
    try {
      for (let r = await reader.read(); !r.done; r = await reader.read()) send(r.value);
    } catch {
      cut = true;
    }
    if (!this.stats().closed) this.notes.postMessage({ op: "end", stream, cut } satisfies Note);
  }

  private async pumpControl(readable: ReadableStream<Uint8Array>, on: (msg: FodMsg) => void) {
    const reader = readable.getReader();
    const buf = this.newAccumulator();
    try {
      for (;;) on(await readFod(reader, buf));
    } catch {
      /* control ended */
    }
  }

  async link() {
    return null;
  }

  protected async sendFod(msg: FodMsg) {
    await this.control.write(encodeFodMsg(msg));
  }

  close() {
    try {
      this.transport.close();
    } catch {
      /* ignore */
    }
  }
}

class Guest extends FrameSession {
  private readonly notes = channel();
  private readonly streams = new Map<number, ReadableStreamDefaultController<Uint8Array>>();

  private constructor(options: ConnectOptions) {
    super(options);
  }

  /** The owner may not be up yet: `open` is said again until it answers, within the dial's deadline. */
  static async connect(options: ConnectOptions): Promise<Guest> {
    const session = new Guest(options);
    const opened = new Promise<void>((resolve) => {
      session.notes.onmessage = (e: MessageEvent<Note>) => (e.data.op === "opened" ? resolve() : undefined);
    });
    const again = setInterval(() => session.notes.postMessage({ op: "open" } satisfies Note), 50);
    session.notes.postMessage({ op: "open" } satisfies Note);
    try {
      await settleWithin(opened, () => session.close(), options.dialMs);
    } finally {
      clearInterval(again);
    }
    session.notes.onmessage = (e: MessageEvent<Note>) => session.fromOwner(e.data);
    return session;
  }

  private fromOwner(note: Note) {
    if (note.op === "chunk") {
      let c = this.streams.get(note.stream);
      if (!c) {
        void this.pumpFramedStream(new ReadableStream<Uint8Array>({ start: (ctl) => void (c = ctl) }));
        this.streams.set(note.stream, c!);
      }
      c!.enqueue(note.bytes);
    } else if (note.op === "end") {
      // A cut stream fails nothing itself, as in the product's session: the session's closure names what it owed.
      const c = this.streams.get(note.stream);
      if (note.cut) c?.error(new Error("stream cut"));
      else c?.close();
      this.streams.delete(note.stream);
    } else if (note.op === "control") {
      this.onControl(note.msg);
    } else if (note.op === "closed") {
      for (const c of this.streams.values()) c.error(new Error(note.reason));
      this.streams.clear();
      this.failAll(note.reason);
      this.notes.close();
    }
  }

  async link() {
    return null;
  }

  protected async sendFod(msg: FodMsg) {
    this.notes.postMessage({ op: "fod", msg } satisfies Note);
  }

  close() {
    this.failAll("session closed: closed by the page");
    this.notes.close();
  }
}

async function openControl(transport: WebTransport, series: number) {
  const bi = await transport.createBidirectionalStream().catch(async (err) => {
    throw new Error(await transport.closed.then(closedReasonOf, () => `session closed: ${err?.message ?? String(err)}`));
  });
  const writable = bi.writable.getWriter();
  await writable.write(new Uint8Array([series]));
  return { readable: bi.readable, writable };
}

function prepend(head: Uint8Array, reader: ReadableStreamDefaultReader<Uint8Array>): ReadableStream<Uint8Array> {
  return new ReadableStream<Uint8Array>({
    start: (c) => void (head.length && c.enqueue(head)),
    pull: async (c) => {
      const r = await reader.read();
      if (r.done) c.close();
      else c.enqueue(r.value);
    },
    cancel: (why) => reader.cancel(why),
  });
}

async function readFod(reader: ReadableStreamDefaultReader<Uint8Array>, buf: ByteAccumulator): Promise<FodMsg> {
  if (!(await fillTo(reader, buf, 4))) throw new Error("control stream ended");
  const len = le32(buf.take(4));
  if (!(await fillTo(reader, buf, len))) throw new Error("control stream ended mid-message");
  return decodeFodBody(buf.take(len));
}
