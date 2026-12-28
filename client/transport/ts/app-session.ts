/**
 * The WebSocket mapping's bytes carried to the app with no socket: on the app's own scheme (`viewer:`), or on a
 * `MessagePort` the app handed the page (`port:`). docs/native/evidence/viewer-without-socket.md §The links
 */

import type { FodMsg } from "./wire.ts";
import { closedReasonOf, FrameSession, openingAskUrl, settleWithin, type ConnectOptions } from "./frame-session.ts";

export type { ConnectOptions, FrameResult, OpeningFill } from "./frame-session.ts";

type Link = {
  opened: Promise<void>;
  send(text: string): void;
  close(): void;
  /** A frame read in place, its shared memory given back to the app. */
  release?(buffer: ArrayBufferLike, at: number): boolean;
};

/**
 * Android's shared memory reaches only the page's window (androidx.webkit's postWebMessage), so it comes beside the
 * port; with a `journal` the app tells of its writes there and posts a `wake` only to a reader asleep.
 */
export type AppGift = { port: MessagePort; ring: SharedArrayBuffer | null; journal?: SharedArrayBuffer | null };

/** The journal's words: its header's, then a record of four from `RECORDS` on. docs/native/evidence/ring-fewer-notices.md §The journal */
const WRITTEN = 0, READ = 1, ASLEEP = 2, RECORDS = 4;

/**
 * The app's `at` notices as records in shared memory, read by one reader for every session of the gift: each record
 * names its dial, so one an ended session left is given back rather than read by the next.
 */
export class Journal {
  private readonly words: Int32Array;
  private readonly slots: number;
  private taken = 0;
  private readonly dials = new Map<number, (at: number, n: number) => void>();
  private lastDial = 0;

  constructor(memory: SharedArrayBuffer, private readonly orphan: (at: number, n: number) => void) {
    this.words = new Int32Array(memory);
    this.slots = (this.words.length - RECORDS) / 4;
    this.wake();
  }

  /** A new dial's number, its records handed to `placed` until `end`. */
  open(placed: (at: number, n: number) => void): number {
    this.dials.set(++this.lastDial, placed);
    return this.lastDial;
  }

  end(dial: number) {
    this.dials.delete(dial);
  }

  /** Reads all there is, then says it sleeps and looks once more: a record written between the two is not left unread. */
  wake() {
    for (;;) {
      this.drain();
      Atomics.store(this.words, ASLEEP, 1);
      if (Atomics.load(this.words, WRITTEN) === this.taken) return;
      Atomics.store(this.words, ASLEEP, 0);
    }
  }

  private drain() {
    const written = Atomics.load(this.words, WRITTEN);
    while (this.taken !== written) {
      const r = RECORDS + 4 * ((this.taken >>> 0) % this.slots);
      const dial = this.words[r], at = this.words[r + 1], n = this.words[r + 2];
      this.taken = (this.taken + 1) | 0;
      Atomics.store(this.words, READ, this.taken);
      (this.dials.get(dial) ?? this.orphan)(at, n);
    }
  }
}

const journals = new WeakMap<AppGift, Journal>();

/** The places are the app's, one set for every dial of a gift: its writer waits on the page only while one is held. */
type Hold = { held: number; open: Set<Sink> };
const holds = new WeakMap<AppGift, Hold>();

type Sink = {
  text(message: string): void;
  bytes(chunk: Uint8Array): void;
  /** More of a frame's bytes landed in shared memory; its head the first time. */
  landing(index: number, first: boolean): void;
  /** A whole frame in shared memory; false when the session wanted it no more. */
  placed(index: number, codestream: Uint8Array): boolean;
  cut(index: number, reason: string): void;
  /** The app's writer waits for a place the page holds. */
  full(): void;
  /** The last place the page held went back. */
  givenBack(): void;
  closed(code: number, reason: string): void;
};

export class TransportSession extends FrameSession {
  private carrier!: Link;

  private constructor(options: ConnectOptions) {
    super({ ...options, readMin: undefined });
  }

  /** `options.wsUrl` names the link; `options.app` is what the app gave the page for `port:`. */
  static async connect(
    _url: string,
    _certSha256: string,
    options: ConnectOptions & { app?: AppGift } = {},
  ): Promise<TransportSession> {
    const at = options.wsUrl ?? "";
    const target = options.fill ? openingAskUrl(at, options.fill) : at;
    const session = new TransportSession(options);
    let media!: ReadableStreamDefaultController<Uint8Array>;
    let closed = "session closed: the media stream broke";
    const sink: Sink = {
      text: (m) => session.onControl(JSON.parse(m) as FodMsg),
      bytes: (b) => media.enqueue(b),
      landing: (index, first) => session.landing(index, first),
      placed: (index, codestream) => session.deliverPlaced(index, codestream),
      cut: (index, reason) => session.failWaiter(index, reason),
      full: () => session.writerWaits(),
      givenBack: () => session.placeGivenBack(),
      closed: (code, reason) => {
        closed = closedReasonOf({ closeCode: code > 4000 && code < 5000 ? code - 4000 : code, reason });
        // One link carries the session, so a frame its end cuts short is the session's loss.
        session.markClosed(closed);
        media.close();
      },
    };
    const stream = new ReadableStream<Uint8Array>({ start: (c) => void (media = c) });
    if (at.startsWith("port:")) {
      if (!options.app) throw new Error("the app gave the page no port");
      session.carrier = portLink(options.app, target, sink);
    } else session.carrier = schemeLink(target, sink);
    await settleWithin(session.carrier.opened, () => session.carrier.close(), options.dialMs);
    void session.pumpFramedStream(stream).then(() => {
      session.failAll(closed);
      session.close();
    });
    // The app's native part sends the opening fill behind its open, as the server does behind the 101.
    if (options.fill) session.armFill(options.fill.from, options.fill.to, options.fill.onFrame, options.fill.onError);
    return session;
  }

  protected async sendFod(msg: FodMsg) {
    this.carrier.send(JSON.stringify(msg));
  }

  close() {
    this.carrier.close();
  }

  releaseWireBuffer(buffer: ArrayBufferLike, at?: number) {
    if (at === undefined || !this.carrier.release?.(buffer, at)) super.releaseWireBuffer(buffer);
  }
}

/** Kinds of a record on the scheme's body, each `[kind u8][len u32 LE][payload]`; the app writes them (ios/Shell.swift). */
const BYTES = 0, TEXT = 1, CLOSE = 2;

function schemeLink(target: string, sink: Sink): Link {
  const abort = new AbortController();
  let session = "";
  let ended = false;
  const end = (code: number, reason: string) => {
    if (!ended) (ended = true), sink.closed(code, reason);
  };
  const response = fetch(target, { signal: abort.signal, cache: "no-store" }).then((r) => {
    if (!r.ok || !r.body) throw new Error(`the app's scheme answered ${r.status}`);
    session = r.headers.get("Carrier-Session") ?? "";
    return r.body;
  });
  void response.then(
    (body) => readRecords(body, sink).then(
      (close) => end(close?.code ?? 1006, close?.reason ?? "the app's stream ended"),
      (e) => end(1006, String(e)),
    ),
    (e) => end(1006, String(e)),
  );
  const up = (m: string) =>
    void fetch(`${target.split("?")[0]}/up?session=${session}&m=${encodeURIComponent(m)}`, { cache: "no-store" }).catch(() => {});
  return {
    opened: response.then(() => {}),
    send: up,
    close: () => {
      // The abort is the close: the app's handler is stopped and closes the relay (ios/Shell.swift, `stop`).
      abort.abort();
      end(1000, "closed by the page");
    },
  };
}

/** A BYTES payload is handed on as it lands, a view of the chunk with no copy; a TEXT or CLOSE payload is gathered. */
async function readRecords(body: ReadableStream<Uint8Array>, sink: Sink): Promise<{ code: number; reason: string } | null> {
  const head = new Uint8Array(5);
  let have = 0, kind = -1, left = 0;
  let gathered: Uint8Array[] = [];
  const reader = body.getReader();
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return null;
    let i = 0;
    while (i < value.length) {
      if (kind < 0) {
        const n = Math.min(5 - have, value.length - i);
        head.set(value.subarray(i, i + n), have);
        (have += n), (i += n);
        if (have < 5) break;
        kind = head[0];
        left = new DataView(head.buffer).getUint32(1, true);
        (have = 0), (gathered = []);
      }
      const n = Math.min(left, value.length - i);
      const part = value.subarray(i, i + n);
      (left -= n), (i += n);
      if (kind === BYTES) {
        if (n) sink.bytes(part);
      } else gathered.push(part);
      if (left > 0) continue;
      if (kind !== BYTES) {
        const text = new TextDecoder().decode(join(gathered));
        if (kind === TEXT) sink.text(text);
        if (kind === CLOSE) return JSON.parse(text);
      }
      kind = -1;
    }
  }
}

function join(parts: Uint8Array[]): Uint8Array {
  const out = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
  let at = 0;
  for (const p of parts) out.set(p, at), (at += p.length);
  return out;
}

const WAKE = '{"link":"wake"}', OPEN = '{"link":"open"}', CLOSE_TEXT = '{"link":"close"';

/** The gift's one journal reader; a record of no open dial is an ended session's, its whole envelope given back. */
function journalOf(app: AppGift, shared: Uint8Array): Journal {
  let journal = journals.get(app);
  if (!journal) {
    const whole = (at: number) => 4 + new DataView(shared.buffer, at, 4).getUint32(0, false);
    const giveBack = (at: number) => app.port.postMessage(JSON.stringify({ link: "read", at }));
    journal = new Journal(app.journal!, (at, n) => void (n === whole(at) && giveBack(at)));
    journals.set(app, journal);
  }
  return journal;
}

/**
 * Text on a dial's port is a FoD message, or the link's own when it carries `link`: `open`, `close`, `at` (a frame's
 * whole envelope, `n` bytes at `at` in the shared memory, read in place until given back by `read`), `wake` (the
 * journal has records) and `full` (the app's writer waits for a place). An `ArrayBuffer` message is media stream bytes:
 * the messages link, or an envelope too large for the shared memory. docs/native/evidence/shared-memory-one-copy.md
 */
function portLink(app: AppGift, target: string, sink: Sink): Link {
  // Each dial gets its own channel, so a re-dial's session never reads the last one's messages.
  const { port1: port, port2 } = new MessageChannel();
  let resolve!: () => void, reject!: (e: Error) => void;
  const opened = { promise: new Promise<void>((y, n) => ((resolve = y), (reject = n))), resolve: () => resolve(), reject: (e: Error) => reject(e) };
  const shared = app.ring && new Uint8Array(app.ring);
  const journal = shared && app.journal ? journalOf(app, shared) : null;
  let ended = false;
  const end = (code: number, reason: string) => {
    if (ended) return;
    ended = true;
    hold.open.delete(sink);
    if (journal) journal.end(dial);
    opened.reject(new Error(`the app's link closed (${code} ${reason})`));
    sink.closed(code, reason);
    cutShort();
  };
  // The app's part outlives this session's port, so frames read after a re-dial still go back: viewer-shell's Ring.
  const giveBack = (at: number) => app.port.postMessage(JSON.stringify({ link: "read", at }));
  const hold = holds.get(app) ?? { held: 0, open: new Set<Sink>() };
  holds.set(app, hold);
  hold.open.add(sink);
  // The downloader gives every frame back through its newest session, whichever delivered it.
  const giveBackHeld = (at: number) => {
    giveBack(at);
    if (--hold.held === 0) for (const s of hold.open) s.givenBack();
  };
  /** Envelopes told of but not yet whole, by where they start: each frame's index. */
  const landing = new Map<number, number>();
  const placed = (at: number, n: number) => {
    const head = new DataView(shared!.buffer, at, 8);
    const whole = 4 + head.getUint32(0, false), index = head.getUint32(4, false);
    // A frame the app finished after this session ended is not read, but its place still goes back.
    if (ended) return void (n === whole && giveBack(at));
    if (n < 8 || n > whole) return end(1002, `the app told of ${n} bytes of an envelope of ${whole}`);
    sink.landing(index, !landing.has(at));
    if (n < whole) return void landing.set(at, index);
    landing.delete(at);
    if (sink.placed(index, shared!.subarray(at + 8, at + whole))) hold.held += 1;
    else giveBack(at);
  };
  const cutShort = () => {
    for (const index of landing.values()) sink.cut(index, `truncated: the link ended inside frame ${index}`);
    landing.clear();
  };
  const dial = journal ? journal.open(placed) : 0;
  port.onmessage = ({ data }) => {
    if (data === WAKE) return void journal?.wake();
    // A dial's edge is read behind its records, and a wake lost to a stopped reader comes back: ring-fewer-notices.md §Why no wake is lost
    if (journal && (data === OPEN || (typeof data === "string" && data.startsWith(CLOSE_TEXT)))) journal.wake();
    if (ended && !(typeof data === "string" && data.startsWith('{"link":"at"'))) return;
    if (typeof data !== "string") return void sink.bytes(new Uint8Array(data as ArrayBuffer));
    if (!data.startsWith('{"link"')) return void sink.text(data);
    const m = JSON.parse(data) as { link: string; at?: number; n?: number; code?: number; reason?: string };
    if (m.link === "open") opened.resolve();
    else if (m.link === "at" && shared) placed(m.at!, m.n!);
    else if (m.link === "full" && hold.held > 0) sink.full();
    else if (m.link === "close") end(m.code ?? 1006, m.reason ?? "");
  };
  port.onmessageerror = () => end(1011, "the app's message could not be read here");
  app.port.postMessage(JSON.stringify({ link: "dial", url: target, ...(journal && { dial }) }), [port2]);
  opened.promise.catch(() => {});
  return {
    opened: opened.promise,
    send: (text) => port.postMessage(text),
    close: () => {
      if (!ended) port.postMessage(JSON.stringify({ link: "close" }));
      end(1000, "closed by the page");
    },
    // Any shared memory is this one: a decoder's worker hands back its own object for it, not `app.ring`.
    release: (buffer, at) => shared !== null && buffer instanceof SharedArrayBuffer && (giveBackHeld(at - 8), true),
  };
}
