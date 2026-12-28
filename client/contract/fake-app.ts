/**
 * The app shells' native side (lab/viewer-shell), written once more over the fake WebSocket, so each link of
 * app-session.ts is driven by every clause the WebSocket client is. docs/native/evidence/viewer-without-socket.md
 */
import type { ConnectOptions } from "./clauses.ts";

/** Where the shells' native part dials: the relay, a stand-in for an in-process QUIC client. */
const RELAY = "ws://relay.test/";
/** Small, so a fill wraps it and waits on the page's credit many times over. */
export const RING_BYTES = 64 * 1024;

type Native = { relay: (url: string) => WebSocket };
const native: Native = {
  relay: (url) => {
    const ws = new WebSocket(RELAY + (url.includes("?") ? url.slice(url.indexOf("?")) : ""));
    ws.binaryType = "arraybuffer";
    return ws;
  },
};

/**
 * The shared memory's places, as the app's native part keeps them (lab/viewer-shell/android/ring): taken in write
 * order, whole and contiguous, given back in any order; a place is written again only once every older one is back.
 */
export class Places {
  private held: { at: number; n: number; whole: boolean; back: boolean }[] = [];
  private used = 0;
  private next = 0;

  constructor(readonly size: number) {}

  /** Where `n` bytes go, or null until enough comes back; a place that would cross the end starts the next lap. */
  take(n: number): number | null {
    if (this.used === 0) this.next = 0;
    const skip = this.next + n > this.size ? this.size - this.next : 0;
    if (this.used + skip + n > this.size) return null;
    const at = skip ? 0 : this.next;
    this.held.push({ at, n: skip + n, whole: false, back: false });
    this.used += skip + n;
    this.next = (at + n) % this.size;
    return at;
  }

  /** False for a place not held: given back twice, or never taken. */
  giveBack(at: number): boolean {
    const place = this.held.find((p) => p.at === at && !p.back);
    if (!place) return false;
    place.back = true;
    while (this.held[0]?.back) this.used -= this.held.shift()!.n;
    return true;
  }

  toldWhole(at: number) {
    const place = this.held.find((p) => p.at === at && !p.back);
    if (place) place.whole = true;
  }

  /** Space comes back oldest first, so a writer short of it waits on the page only while the page holds the oldest. */
  waitsOnPage(): boolean {
    return this.held[0]?.whole ?? false;
  }
}

/** What the app gives the page: its port, each dial bringing its own channel's end (`ports[0]`), and the shared memory. */
export type AppGift = { port: MessagePort; ring: SharedArrayBuffer | null; journal?: SharedArrayBuffer | null };

/** Few, so a fill fills it and waits on the page's reading. */
export const JOURNAL_SLOTS = 8;

/**
 * The app's side of the journal, as lab/viewer-shell/android/carrier's `Journal`: a record, then `wake` only if the
 * reader said it sleeps. False while the journal is full.
 */
export class JournalWriter {
  readonly memory = new SharedArrayBuffer(16 * (1 + JOURNAL_SLOTS));
  private readonly words = new Int32Array(this.memory);

  tell(dial: number, at: number, n: number, wake: () => void): boolean {
    const written = Atomics.load(this.words, 0);
    if (written - Atomics.load(this.words, 1) >= JOURNAL_SLOTS) return false;
    this.words.set([dial, at, n], 4 + 4 * ((written >>> 0) % JOURNAL_SLOTS));
    Atomics.store(this.words, 0, (written + 1) | 0);
    if (Atomics.exchange(this.words, 2, 0) === 1) wake();
    return true;
  }
}

export function appGift(shared: boolean, journaled = false): AppGift {
  const { port1, port2 } = new MessageChannel();
  const ring = shared ? new SharedArrayBuffer(RING_BYTES) : null;
  const journal = ring && journaled ? new JournalWriter() : null;
  const memory = ring && { bytes: new Uint8Array(ring), places: new Places(RING_BYTES), flush: () => {}, journal };
  port2.onmessage = ({ data, ports }) => {
    const m = JSON.parse(data as string);
    if (m.link === "dial") bridge(ports[0], m.url, memory, m.dial);
    if (m.link === "read" && memory) {
      if (!memory.places.giveBack(m.at)) return void wrongGiveBacks.push(m.at);
      // Written over at once, so a page that read after giving back reads this instead.
      memory.bytes.fill(0xee, m.at, m.at + 8 + new DataView(ring!, m.at, 4).getUint32(0, false) - 4);
      memory.flush();
    }
  };
  return { port: port1, ring, journal: journal?.memory ?? null };
}

/** Places the page gave back that it did not hold: twice, or never told of. */
const wrongGiveBacks: number[] = [];

type Memory = { bytes: Uint8Array; places: Places; flush: () => void; journal: JournalWriter | null };

/** An envelope is placed whole at its head and told as its bytes land; one too large for the memory comes as messages. */
function bridge(port: MessagePort, url: string, memory: Memory | null, dial: number) {
  const ws = native.relay(url);
  const post = (o: object) => port.postMessage(JSON.stringify(o));
  /** Records the journal had no room for yet, in order. */
  const untold: [number, number][] = [];
  let retrying = false;
  const record = () => {
    const journal = memory!.journal!;
    while (untold.length && journal.tell(dial, ...untold[0], () => post({ link: "wake" }))) untold.shift();
    if (untold.length && !retrying) {
      retrying = true;
      setTimeout(() => ((retrying = false), record()), 1);
    }
  };
  const tell = (at: number, n: number) => {
    if (!memory?.journal) return post({ link: "at", at, n });
    untold.push([at, n]);
    record();
  };
  let unplaced = new Uint8Array(0);
  let current: { at: number | null; whole: number; have: number } | null = null;
  const flush = () => {
    while (memory) {
      if (!current) {
        if (unplaced.length < 4) return;
        const whole = 4 + new DataView(unplaced.buffer, unplaced.byteOffset, 4).getUint32(0, false);
        const at = whole > RING_BYTES ? null : memory.places.take(whole);
        if (at === null && whole <= RING_BYTES) return void (memory.places.waitsOnPage() && post({ link: "full" }));
        current = { at, whole, have: 0 };
      }
      const n = Math.min(unplaced.length, current.whole - current.have);
      if (n === 0) return;
      const part = unplaced.subarray(0, n);
      if (current.at === null) port.postMessage(part.slice().buffer);
      else memory.bytes.set(part, current.at + current.have);
      current.have += n;
      unplaced = unplaced.slice(n);
      if (current.at !== null && current.have === current.whole) memory.places.toldWhole(current.at);
      if (current.at !== null && current.have >= 8) tell(current.at, current.have);
      if (current.have === current.whole) current = null;
    }
  };
  if (memory) memory.flush = flush;
  ws.onopen = () => post({ link: "open" });
  ws.onmessage = ({ data }) => {
    if (typeof data === "string") return void port.postMessage(data);
    if (!memory) return void port.postMessage(data, [data as ArrayBuffer]);
    const joined = new Uint8Array(unplaced.length + (data as ArrayBuffer).byteLength);
    joined.set(unplaced);
    joined.set(new Uint8Array(data as ArrayBuffer), unplaced.length);
    unplaced = joined;
    flush();
  };
  ws.onclose = ({ code, reason }) => {
    // An envelope never whole is the app's to take back; the page gives back every whole one.
    if (memory && current?.at != null) memory.places.giveBack(current.at);
    if (memory?.flush === flush) memory.flush = () => {};
    post({ link: "close", code, reason });
    port.close();
  };
  port.onmessage = ({ data }) => {
    if (!(data as string).startsWith('{"link"')) return void ws.send(data as string);
    if (JSON.parse(data as string).link === "close") ws.close(1000);
  };
}

export function installAppScheme() {
  const real = globalThis.fetch;
  const cut = seeded(0x5eed);
  const sessions = new Map<string, WebSocket>();
  let next = 0;
  globalThis.fetch = (async (input: string | URL | Request, init?: RequestInit) => {
    const url = new URL(String(input));
    if (url.protocol !== "viewer:") return real(input, init);
    const ws = sessions.get(url.searchParams.get("session") ?? "");
    if (url.pathname.endsWith("/up")) return ws?.send(url.searchParams.get("m")!), new Response(null, { status: 204 });
    const id = String(++next);
    const relay = native.relay(String(input));
    sessions.set(id, relay);
    return new Promise<Response>((resolve) => {
      let body!: ReadableStreamDefaultController<Uint8Array>;
      const record = (kind: number, payload: Uint8Array) => {
        const all = new Uint8Array(5 + payload.length);
        all[0] = kind;
        new DataView(all.buffer).setUint32(1, payload.length, true);
        all.set(payload, 5);
        // A media payload stays one piece after its header's cut: the clauses count a read per media chunk.
        for (let i = 0; i < all.length; ) {
          const n = kind !== 0 ? 1 + Math.floor(cut() * 8) : i === 0 ? 1 + Math.floor(cut() * 5) : all.length;
          body.enqueue(all.subarray(i, i + n));
          i += n;
        }
      };
      const stream = new ReadableStream<Uint8Array>({ start: (c) => void (body = c) });
      relay.onopen = () => resolve(new Response(stream, { headers: { "Carrier-Session": id } }));
      relay.onmessage = ({ data }) =>
        typeof data === "string" ? record(1, new TextEncoder().encode(data)) : record(0, new Uint8Array(data as ArrayBuffer));
      relay.onclose = ({ code, reason }) => {
        sessions.delete(id);
        resolve(new Response(null, { status: 502 }));
        record(2, new TextEncoder().encode(JSON.stringify({ code, reason })));
        body.close();
      };
      init?.signal?.addEventListener("abort", () => relay.close(1000));
    });
  }) as typeof fetch;
}

/** WebKit may hand the body on in pieces of any size: a record is cut at seeded boundaries, its header included. */
function seeded(seed: number) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32;
  };
}

export type AppLinkKind = "port" | "shared" | "journal" | "scheme";

/** The options a shell's page gives the `app` client for each link. */
export function appOptions(kind: AppLinkKind, options: ConnectOptions = {}): ConnectOptions & { wsUrl: string; app?: ReturnType<typeof appGift> } {
  if (kind === "scheme") return { ...options, wsUrl: "viewer://app/carrier" };
  const app = appGift(kind === "shared" || kind === "journal", kind === "journal");
  const { fill: opening } = options;
  const fill = opening && { ...opening, onFrame: (f: Parameters<typeof opening.onFrame>[0]) => opening.onFrame(copiedOut(app.port, f)) };
  return { ...options, ...(fill && { fill }), wsUrl: "port:", app };
}

type Frame = { bytes: Uint8Array };

/** A frame read in place, done with as a decoder is once it has copied it into its own memory. */
export function copiedOut<F extends Frame>(port: MessagePort, f: F): F {
  if (!(f.bytes.buffer instanceof SharedArrayBuffer)) return f;
  const bytes = f.bytes.slice();
  port.postMessage(JSON.stringify({ link: "read", at: f.bytes.byteOffset - 8 }));
  return { ...f, bytes };
}

/** Every clause but the links' own takes a frame and is done with it, so its shared memory goes back at once. */
export function doneWithEach<S extends { requestFrame: Function; fillFrames: Function }>(s: S, port: MessagePort): S {
  const ask = s.requestFrame.bind(s), fill = s.fillFrames.bind(s);
  s.requestFrame = ((i: number, onHead?: () => void) => ask(i, onHead).then((f: Frame) => copiedOut(port, f))) as S["requestFrame"];
  s.fillFrames = ((from: number, to: number, onFrame: (f: Frame) => void, onError?: unknown) =>
    fill(from, to, (f: Frame) => onFrame(copiedOut(port, f)), onError)) as S["fillFrames"];
  return s;
}

/** The links' own claims, beyond the clauses every client meets. */
export async function runAppLinkClauses(
  name: string,
  open: () => Promise<{ requestFrame(i: number): Promise<{ bytes: Uint8Array }>; close(): void }>,
  last: () => { pushFrame(i: number, c: Uint8Array): void; pushRefusal(i: number, reason: string): void },
  check: (cond: boolean, what: string) => void,
) {
  /** A FoD message the server sends reaches the session: a refused ask is rejected with the server's reason. */
  const s = await open();
  const refused = s.requestFrame(4).then(() => "delivered", (e) => String(e?.message ?? e));
  await new Promise((r) => setTimeout(r, 30));
  last().pushRefusal(4, "no such frame");
  const reason = await Promise.race([refused, new Promise((r) => setTimeout(() => r("still pending"), 2000))]);
  check(String(reason).includes("no such frame"), `${name}: a server's refusal reaches the ask (${reason})`);

  /** Frames three times the ring, back to back, arrive byte for byte: no write lands on bytes the page has not read. */
  const big = (i: number) => Uint8Array.from({ length: 3 * RING_BYTES + 17 * i }, (_, k) => (k * 31 + i) & 255);
  const asked = [5, 6, 7].map((i) => s.requestFrame(i));
  await new Promise((r) => setTimeout(r, 30));
  for (const i of [5, 6, 7]) last().pushFrame(i, big(i));
  const got = await Promise.race([Promise.all(asked), new Promise<null>((r) => setTimeout(() => r(null), 5000))]);
  const exact = got?.every((f, k) => {
    const want = big(5 + k);
    return f.bytes.length === want.length && f.bytes.every((b, j) => b === want[j]);
  });
  check(exact === true, `${name}: frames larger than the ring arrive exact (${got ? "compared" : "not all arrived"})`);

  /** The downloader's telemetry calls `session.link?.()`: a carrier's own field of that name would throw there. */
  const link = (s as { link?: unknown }).link;
  check(link === undefined || typeof link === "function", `${name}: \`link\` is the telemetry's method or absent (${typeof link})`);
  s.close();
}

export type PlacedSession = {
  requestFrame(i: number): Promise<{ bytes: Uint8Array }>;
  releaseWireBuffer(buffer: ArrayBufferLike, at?: number): void;
  stats(): { lastByteAt: number };
  close(): void;
};

type Server = { pushFrame(i: number, c: Uint8Array): void; trickleFrame(i: number, c: Uint8Array, chunks: number, everyMs: number): void };

/** The shared memory's own claims, on sessions whose frames stay where the app wrote them. */
/** app-session.ts's `Journal`, as the bundle exports it. */
export type JournalReader = new (memory: SharedArrayBuffer, orphan: (at: number, n: number) => void) => {
  open(placed: (at: number, n: number) => void): number;
  wake(): void;
};

export async function runSharedMemoryClauses(
  name: string,
  reader: JournalReader | null,
  dial: (app: AppGift) => Promise<PlacedSession>,
  last: () => Server,
  check: (cond: boolean, what: string) => void,
) {
  const journaled = reader !== null;
  const body = (i: number, n: number) => Uint8Array.from({ length: n }, (_, k) => (k * 7 + i * 13) & 255);
  const same = (a: Uint8Array, b: Uint8Array) => a.length === b.length && a.every((x, j) => x === b[j]);
  const within = <T>(p: Promise<T>, ms: number) => Promise.race([p, new Promise<null>((r) => setTimeout(() => r(null), ms))]);
  // As a decoder's worker gives it back: its own object for the same memory, not the page's.
  const back = (s: PlacedSession, f: { bytes: Uint8Array }) => s.releaseWireBuffer(structuredClone(f.bytes.buffer), f.bytes.byteOffset);

  /** A frame is read where the app wrote it: a view of the shared memory, no copy in the page. */
  const app = appGift(true, journaled);
  const s = await dial(app);
  const first = s.requestFrame(1);
  await new Promise((r) => setTimeout(r, 20));
  last().pushFrame(1, body(1, 1000));
  const one = await within(first, 2000);
  check(one?.bytes.buffer === app.ring && same(one.bytes, body(1, 1000)), `${name}: a frame is read in place in the shared memory, exact`);

  /** A session with nothing landing and its app not waiting on the page goes quiet: what the stall watch reads. */
  await new Promise((r) => setTimeout(r, 150));
  const idle = performance.now() - s.stats().lastByteAt;
  check(idle >= 100, `${name}: a session nothing reaches is quiet (${Math.round(idle)} ms)`);

  /**
   * While a frame is held, frames three times the memory wait for it rather than land on it; given back, they arrive
   * exact, each read in place.
   */
  const n = Math.floor(RING_BYTES / 3);
  const asked = [2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => s.requestFrame(i));
  await new Promise((r) => setTimeout(r, 20));
  for (let i = 2; i <= 10; i++) last().pushFrame(i, body(i, n));
  const waited = (await within(asked[2], 300)) === null;
  check(waited && one !== null && same(one.bytes, body(1, 1000)), `${name}: a held frame is not written over: the frames behind it wait (${waited ? "waited" : "did not wait"})`);
  /** While the app's writer waits for the place the page holds, the session is not quiet: the silence is the page's. */
  const holding = performance.now() - s.stats().lastByteAt;
  check(holding < 50, `${name}: a session whose app waits on the page's held frame is heard (quiet ${Math.round(holding)} ms)`);
  if (one) back(s, one);
  let exact = true;
  for (const [k, p] of asked.entries()) {
    const f = await within(p, 2000);
    exact &&= f !== null && f.bytes.buffer === app.ring && same(f.bytes, body(2 + k, n));
    if (f) back(s, f);
  }
  check(exact, `${name}: frames three times the memory arrive exact and in place as the frames before them go back`);

  /** A frame the page did not want goes back at once: the memory is not left short by it. */
  last().pushFrame(40, body(40, n));
  const after = [11, 12, 13].map((i) => s.requestFrame(i));
  await new Promise((r) => setTimeout(r, 20));
  for (const i of [11, 12, 13]) last().pushFrame(i, body(i, n));
  let kept = true;
  for (const [k, p] of after.entries()) {
    const f = await within(p, 2000);
    kept &&= f !== null && same(f.bytes, body(11 + k, n));
    if (f) back(s, f);
  }
  check(kept, `${name}: an unwanted frame's memory goes back, so the frames behind it still fit`);

  /** An envelope larger than the shared memory comes as a message, exact. */
  const big = s.requestFrame(14);
  await new Promise((r) => setTimeout(r, 20));
  last().pushFrame(14, body(14, RING_BYTES + 5));
  const large = await within(big, 2000);
  check(large !== null && large.bytes.buffer !== app.ring && same(large.bytes, body(14, RING_BYTES + 5)), `${name}: a frame larger than the shared memory arrives exact as a message`);

  /** A frame of an ended session given back after the re-dial frees its memory for the new session's frames. */
  const held = s.requestFrame(15);
  await new Promise((r) => setTimeout(r, 20));
  last().pushFrame(15, body(15, 2 * n));
  const old = await within(held, 2000);
  s.close();
  const t = await dial(app);
  const next = [16, 17].map((i) => t.requestFrame(i));
  await new Promise((r) => setTimeout(r, 20));
  for (const i of [16, 17]) last().pushFrame(i, body(i, n));
  // The downloader gives an ended session's frame back through its newest.
  if (old) back(t, old);
  let redialled = old !== null;
  for (const [k, p] of next.entries()) {
    const f = await within(p, 2000);
    redialled &&= f !== null && same(f.bytes, body(16 + k, n));
    if (f) back(t, f);
  }
  check(redialled, `${name}: a frame given back after a re-dial makes room for the new session's frames (${old ? "held" : "never arrived"})`);
  t.close();

  /** A frame the app tells whole after the page's session ended is not read, and its place goes back. */
  const late = await lateWholeGivenBack(dial, journaled);
  check(late, `${name}: a frame told whole after the session ended is given back (${late ? "given back" : "never"})`);

  const quiet = (x: PlacedSession) => performance.now() - x.stats().lastByteAt;
  const pause = (ms: number) => new Promise((r) => setTimeout(r, ms));

  /** A writer short of space behind another dial's unfinished envelope is no hold of the page's: the session goes quiet. */
  const own = appGift(true, journaled);
  const writing = await dial(own);
  void writing.requestFrame(30).catch(() => {});
  await pause(20);
  last().trickleFrame(30, body(30, Math.floor(RING_BYTES * 0.6)), 2, 1000);
  const behind = await dial(own);
  void behind.requestFrame(31).catch(() => {});
  await pause(20);
  last().pushFrame(31, body(31, Math.floor(RING_BYTES * 0.6)));
  await pause(150);
  const unheld = quiet(behind);
  check(unheld >= 100, `${name}: a session whose app's memory is full of the app's own unfinished envelope goes quiet (${Math.round(unheld)} ms)`);
  behind.close();
  writing.close();

  const h = await heldApp(dial, journaled);
  const hold = await h.keptThenGivenBack();
  /** The hold outlasts another envelope's landing: only a place going back ends it. */
  check(hold.afterLanding < 50, `${name}: a second envelope's landing keeps the page's hold (quiet ${Math.round(hold.afterLanding)} ms)`);
  /** A place given back ends the hold: a path that dies then goes quiet. */
  check(hold.afterGiveBack >= 100, `${name}: a place given back ends the page's hold (quiet ${Math.round(hold.afterGiveBack)} ms)`);
  /** A `full` while the page holds nothing is no hold, an unwanted frame following it. */
  check(hold.afterUnwanted >= 100, `${name}: a full with the page holding nothing, then an unwanted frame, sets no hold (quiet ${Math.round(hold.afterUnwanted)} ms)`);
  /** The carrier's order: the writer woken by an unwanted frame's landing tells `full` after the page gave it back. */
  check(hold.unwantedThenFull >= 100, `${name}: a full after an unwanted frame given back, the page holding nothing, sets no hold (quiet ${Math.round(hold.unwantedThenFull)} ms)`);
  h.end();
  const rd = await heldApp(dial, journaled);
  const re = await rd.redialHeld();
  /** The places are the gift's: after a re-dial, a place the ended session left held still holds the new session. */
  check(re.got && re.oldHeld < 50, `${name}: after a re-dial, a full while the page holds the ended session's place sets the hold (quiet ${Math.round(re.oldHeld)} ms)`);
  /** That place given back through the new session, as the downloader does, leaves the count true for its own. */
  check(re.got && re.ownHeld < 50, `${name}: that place given back through the new session, a full while it holds its own sets the hold (quiet ${Math.round(re.ownHeld)} ms)`);
  /** The last place back ends the hold, whichever of the gift's sessions it went back through. */
  check(re.got && re.lastBack >= 100, `${name}: the last place given back through the ended session ends the new session's hold (quiet ${Math.round(re.lastBack)} ms)`);
  rd.end();
  const two = await heldApp(dial, journaled);
  const turns = await two.twoHeldGivenBack();
  /** The hold is on every place the page holds: one of two given back keeps it, the last ends it. */
  check(turns.afterOne < 50, `${name}: one of two held places given back keeps the page's hold (quiet ${Math.round(turns.afterOne)} ms)`);
  check(turns.afterBoth >= 100, `${name}: the last held place given back ends the page's hold (quiet ${Math.round(turns.afterBoth)} ms)`);
  two.end();

  if (reader) {
    const { looked, wakes } = journalWakes(reader);
    /** A record written while the reader reads the last is read before it sleeps: one forgotten would hang the link. */
    check(looked, `${name}: a record written as the reader reads is read before it sleeps (${looked ? "read" : "hung"})`);
    /** Records written while the reader sleeps bring it one wake, not one each. */
    check(wakes === 1, `${name}: five records to a sleeping reader bring one wake (${wakes})`);
    /** A wake lost as a session ends (its reader stopped before posting it) holds back no later dial's frames. */
    const next = await lostWake(dial, "next");
    check(next, `${name}: a wake lost as a session ends, the next dial's frame still arrives (${next ? "arrived" : "hung"})`);
    /** A wake lost as one session ends, after the page closed it, while another reads: the other's frame arrives. */
    const beside = await lostWake(dial, "beside");
    check(beside, `${name}: a wake lost as a session ends, a session beside it still gets its frame (${beside ? "arrived" : "hung"})`);
  }

  /** Every place the page gave back was one it held. */
  check(wrongGiveBacks.length === 0, `${name}: each place given back once (${wrongGiveBacks.length} wrong)`);
}

/** The journal driven by hand: the app writes a record while the reader reads the one before, as it may at any time. */
function journalWakes(Reader: JournalReader): { looked: boolean; wakes: number } {
  const writer = new JournalWriter();
  const reader = new Reader(writer.memory, () => {});
  const got: number[] = [];
  let woken = 0;
  const dial = reader.open((at) => {
    got.push(at);
    if (at === 1) writer.tell(dial, 2, 8, () => (woken += 1));
  });
  writer.tell(dial, 1, 8, () => (woken += 1));
  for (let seen = 0; seen < woken; seen++) reader.wake();
  const looked = got.join() === "1,2";
  woken = 0;
  for (let at = 3; at < 8; at++) writer.tell(dial, at, 8, () => (woken += 1));
  return { looked, wakes: woken };
}

/**
 * An app of its own: a record of the first dial finds the reader asleep and its wake is never posted, then that dial's
 * `close` comes; a frame of a second dial, opened after it (`next`) or before it and alive (`beside`), must arrive.
 */
async function lostWake(dial: (app: AppGift) => Promise<PlacedSession>, second: "next" | "beside"): Promise<boolean> {
  const { port1, port2 } = new MessageChannel();
  const ring = new SharedArrayBuffer(64);
  const journal = new JournalWriter();
  const head = new DataView(ring);
  for (const [at, index] of [[0, 7], [32, 8]]) head.setUint32(at, 4 + 16, false), head.setUint32(at + 4, index, false);
  const dials: { port: MessagePort; dial: number }[] = [];
  port2.onmessage = ({ data, ports }) => {
    const m = JSON.parse(data as string);
    if (m.link === "dial") dials.push({ port: ports[0], dial: m.dial }), ports[0].postMessage(JSON.stringify({ link: "open" }));
  };
  const app = { port: port1, ring, journal: journal.memory };
  const s = await dial(app);
  const t = second === "beside" ? await dial(app) : null;
  if (t) s.close();
  journal.tell(dials[0].dial, 0, 24, () => {});
  dials[0].port.postMessage(JSON.stringify({ link: "close", code: 1006, reason: "the reader stopped" }));
  await new Promise((r) => setTimeout(r, 20));
  const u = t ?? (await dial(app));
  const frame = u.requestFrame(8);
  await new Promise((r) => setTimeout(r, 20));
  journal.tell(dials[1].dial, 32, 24, () => dials[1].port.postMessage(JSON.stringify({ link: "wake" })));
  const f = await Promise.race([frame, new Promise<null>((r) => setTimeout(() => r(null), 1000))]);
  u.close();
  port1.close();
  port2.close();
  return f !== null && f.bytes.length === 16;
}

/** An app of its own: it opens the dial, the page closes it, then the app tells a whole frame at 0 and waits for `read`. */
async function lateWholeGivenBack(dial: (app: AppGift) => Promise<PlacedSession>, journaled: boolean): Promise<boolean> {
  const { port1, port2 } = new MessageChannel();
  const ring = new SharedArrayBuffer(64);
  const journal = journaled ? new JournalWriter() : null;
  let dialled = 0;
  const head = new DataView(ring);
  head.setUint32(0, 4 + 16, false);
  head.setUint32(4, 7, false);
  let session: MessagePort | null = null;
  const read = new Promise<boolean>((resolve) => {
    port2.onmessage = ({ data, ports }) => {
      const m = JSON.parse(data as string);
      if (m.link === "dial") (session = ports[0]).postMessage(JSON.stringify({ link: "open" })), (dialled = m.dial);
      if (m.link === "read") resolve(m.at === 0);
    };
    setTimeout(() => resolve(false), 1000);
  });
  const s = await dial({ port: port1, ring, journal: journal?.memory ?? null });
  s.close();
  if (!journal) session!.postMessage(JSON.stringify({ link: "at", at: 0, n: 24 }));
  else journal.tell(dialled, 0, 24, () => session!.postMessage(JSON.stringify({ link: "wake" })));
  const given = await read;
  port1.close();
  port2.close();
  return given;
}

/**
 * An app of its own that tells only what the clause asks, then nothing, as a path that dies: frame 1 whole at 0 (the
 * page holds it), `full`, frame 2's first bytes at 32; then frame 1 given back; then `full` and an unwanted frame 9;
 * then an unwanted frame 10 and `full`. Or frames 3 and 4 whole, `full`, and each given back in turn. Or frame 1 held, the
 * session closed, a second dial on the gift, `full`; frame 1 given back through it, its own frame 2 held, `full`, given back through the first.
 */
async function heldApp(dial: (app: AppGift) => Promise<PlacedSession>, journaled: boolean) {
  const { port1, port2 } = new MessageChannel();
  const ring = new SharedArrayBuffer(256);
  const journal = journaled ? new JournalWriter() : null;
  let dialled = 0;
  let session: MessagePort | null = null;
  port2.onmessage = ({ data, ports }) => {
    const m = JSON.parse(data as string);
    if (m.link === "dial") (session = ports[0]).postMessage(JSON.stringify({ link: "open" })), (dialled = m.dial);
  };
  const gift = { port: port1, ring, journal: journal?.memory ?? null };
  const s = await dial(gift);
  const place = (at: number, index: number, n: number) => {
    const head = new DataView(ring, at, 8);
    head.setUint32(0, 4 + n, false);
    head.setUint32(4, index, false);
  };
  const tell = (at: number, n: number) => {
    if (!journal) session!.postMessage(JSON.stringify({ link: "at", at, n }));
    else journal.tell(dialled, at, n, () => session!.postMessage(JSON.stringify({ link: "wake" })));
  };
  const full = () => session!.postMessage(JSON.stringify({ link: "full" }));
  const pause = (ms: number) => new Promise((r) => setTimeout(r, ms));
  const quiet = () => performance.now() - s.stats().lastByteAt;
  return {
    async keptThenGivenBack() {
      const asked = s.requestFrame(1);
      place(0, 1, 16);
      tell(0, 24);
      const one = await Promise.race([asked, pause(1000).then(() => null)]);
      void s.requestFrame(2).catch(() => {});
      full();
      place(32, 2, 100);
      tell(32, 48);
      await pause(150);
      const afterLanding = quiet();
      if (one) s.releaseWireBuffer(structuredClone(one.bytes.buffer), one.bytes.byteOffset);
      await pause(150);
      const afterGiveBack = quiet();
      full();
      place(160, 9, 16);
      tell(160, 24);
      await pause(150);
      const afterUnwanted = quiet();
      place(192, 10, 16);
      tell(192, 24);
      await pause(20);
      full();
      await pause(150);
      return { afterLanding, afterGiveBack, afterUnwanted, unwantedThenFull: quiet() };
    },
    async redialHeld() {
      const asked = s.requestFrame(1);
      place(0, 1, 16);
      tell(0, 24);
      const one = await Promise.race([asked, pause(1000).then(() => null)]);
      s.close();
      const t = await dial(gift);
      const quietT = () => performance.now() - t.stats().lastByteAt;
      await pause(20);
      full();
      await pause(150);
      const oldHeld = quietT();
      if (one) t.releaseWireBuffer(structuredClone(one.bytes.buffer), one.bytes.byteOffset);
      await pause(20);
      const asked2 = t.requestFrame(2);
      place(32, 2, 16);
      tell(32, 24);
      const two = await Promise.race([asked2, pause(1000).then(() => null)]);
      await pause(20);
      full();
      await pause(150);
      const ownHeld = quietT();
      if (two) s.releaseWireBuffer(structuredClone(two.bytes.buffer), two.bytes.byteOffset);
      await pause(150);
      const r = { got: one !== null && two !== null, oldHeld, ownHeld, lastBack: quietT() };
      t.close();
      return r;
    },
    async twoHeldGivenBack() {
      const asked = [s.requestFrame(3), s.requestFrame(4)];
      place(0, 3, 16);
      tell(0, 24);
      place(32, 4, 16);
      tell(32, 24);
      const [a, b] = await Promise.race([Promise.all(asked), pause(1000).then(() => [null, null])]);
      full();
      await pause(20);
      if (a) s.releaseWireBuffer(structuredClone(a.bytes.buffer), a.bytes.byteOffset);
      await pause(150);
      const afterOne = quiet();
      if (b) s.releaseWireBuffer(structuredClone(b.bytes.buffer), b.bytes.byteOffset);
      await pause(150);
      return { afterOne, afterBoth: quiet() };
    },
    end() {
      s.close();
      port1.close();
      port2.close();
    },
  };
}
