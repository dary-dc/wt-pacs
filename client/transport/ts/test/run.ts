/**
 * Tests for the TypeScript client's asks and reads, against the Node stub — run with:
 *   bash client/transport/ts/build.sh && node client/transport/ts/test/run.mjs
 */

import { TransportSession } from "../session.ts";
import { TransportSession as WebSocketSession } from "../ws-session.ts";
import { codestreamByte, StubTransport, type StubLink } from "./stub.ts";

(globalThis as { WebTransport?: unknown }).WebTransport = StubTransport;
const HASH = "00".repeat(32);

let failed = 0;
function assert(cond: boolean, msg: string) {
  if (!cond) {
    console.error("FAIL:", msg);
    failed += 1;
  } else {
    console.log("ok:", msg);
  }
}

async function drive(link: StubLink, asks: number, options?: Parameters<typeof TransportSession.connect>[2]) {
  StubTransport.link = link;
  const session = await TransportSession.connect("https://stub/", HASH, options);
  const stub = StubTransport.last!;
  const results = await Promise.all(
    Array.from({ length: asks }, (_, i) => session.requestFrame(i)),
  );
  return { session, stub, results };
}

function inOrder(v: number[]): boolean {
  return v.every((x, i) => i === 0 || v[i - 1] < x);
}

/** Every ask goes out at once, and every frame comes back in ask order. */
async function everyAskGoesOutAtOnce() {
  const { stub, results } = await drive({ rttMs: 20, tfMs: 2, bytes: 16 }, 6);
  assert(stub.maxInFlight === 6, `6 asks in flight, saw ${stub.maxInFlight}`);
  assert(results.length === 6 && inOrder(results.map((r) => r.frameIndex)), "all frames, in order");
}

const intact = (r: { frameIndex: number; bytes: Uint8Array }) => r.bytes.every((b, i) => b === codestreamByte(r.frameIndex, i));

/** A frame dribbled in 1 KB pieces takes one read a piece by default, and two — head, body — read whole. */
async function readWholeTakesTwoReadsAFrame() {
  const link = { rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 };
  const plain = await drive(link, 3);
  const whole = await drive(link, 3, { readMin: 1 << 30 });
  const reads = (d: typeof plain) => d.session.stats().mediaReads;
  assert(reads(plain) >= 3 * 64, `default reader: a read a piece, saw ${reads(plain)} for 3 frames`);
  assert(reads(whole) === 6, `readMin whole: 2 reads a frame, saw ${reads(whole)} for 3 frames`);
  assert(whole.results.every(intact), "readMin whole: every frame bit-exact");
}

/** At 16 KB a read, a 64 000-byte body resolves in 4 reads of at least 16 384, the last the rest. */
async function readMinBoundsEachRead() {
  const { session, results } = await drive({ rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 }, 3, { readMin: 16_384 });
  const reads = session.stats().mediaReads;
  assert(reads === 15, `readMin 16 KB: a head and 4 body reads a frame, saw ${reads} for 3 frames`);
  assert(results.every(intact), "readMin 16 KB: every frame bit-exact");
}

/** A media stream with no BYOB reader is read the default way under `readMin`, every frame intact. */
async function readMinWithoutByobFallsBack() {
  const { session, results } = await drive({ rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000, plain: true }, 3, { readMin: 65_536 });
  assert(results.length === 3 && results.every(intact), "readMin, no BYOB reader: every frame delivered bit-exact");
  assert(session.stats().mediaReads >= 3 * 64, `readMin, no BYOB reader: a read a piece, saw ${session.stats().mediaReads}`);
}

/** A stream cut inside a frame is named truncated with the bytes it carried, whichever reader. */
async function aCutFrameIsNamedWithItsBytes() {
  for (const readMin of [undefined, 1 << 30, 4096]) {
    StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 10_000, chunk: 1000, cutAfter: 5008 };
    const session = await TransportSession.connect("https://stub/", HASH, { readMin });
    const why = await session.requestFrame(0).then(() => "delivered", (e) => String(e.message));
    assert(why.includes("truncated: 5000 of 10000 bytes"), `readMin ${readMin}: a cut frame is named, saw "${why}"`);
  }
}

/** Under `readMin` too, an asked frame's `onHead` runs once, with its envelope head read and its body not yet;
 *  the default reader's is client/contract/clauses.ts `onHeadRunsBeforeTheBody`. */
async function onHeadRunsBeforeTheBodyUnderReadMin() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 };
  const session = await TransportSession.connect("https://stub/", HASH, { readMin: 4096 });
  const heads: number[] = [];
  const r = await session.requestFrame(0, () => heads.push(session.stats().mediaReads));
  const reads = session.stats().mediaReads;
  assert(heads.length === 1 && heads[0] < reads / 4 && intact(r), `readMin 4096: one head at read ${heads}, of ${reads}`);
}

/** A control write that fails takes its waiter with it: the same frame asked again is a fresh
 *  ask, not "already requested", and neither it nor a fill leaves a rejection unobserved. */
async function aFailedAskWriteDisarmsItsWaiter() {
  const unobserved: string[] = [];
  const onUnobserved = (e: unknown) => void unobserved.push(String(e));
  process.on("unhandledRejection", onUnobserved);
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16, failWrites: true };
  const session = await TransportSession.connect("https://stub/", HASH);
  const why = (p: Promise<unknown>) => p.then(() => "delivered", (e) => String(e.message));
  const first = await why(session.requestFrame(4));
  const again = await why(session.requestFrame(4));
  session.fillFrames(0, 1, () => {});
  await new Promise((r) => setTimeout(r, 50));
  process.off("unhandledRejection", onUnobserved);
  assert(/reset/.test(first), `failed ask write: the ask rejects with the write's error, saw "${first}"`);
  assert(/reset/.test(again), `failed ask write: asking again is a fresh ask, saw "${again}"`);
  assert(session.stats().inFlight === 0, `failed ask write: no waiter is left armed (${session.stats().inFlight})`);
  assert(unobserved.length === 0, `failed ask write: no rejection goes unobserved (${unobserved.join("; ") || "none"})`);
}

/** A WebSocket that opens at once and takes its server's messages and close from the test. */
class FakeWebSocket {
  static last: FakeWebSocket;
  binaryType = "blob";
  onopen: (() => void) | null = null;
  onclose: ((e: { code: number; reason: string }) => void) | null = null;
  onmessage: ((e: { data: ArrayBuffer | string }) => void) | null = null;
  constructor(readonly url: string) {
    FakeWebSocket.last = this;
    queueMicrotask(() => this.onopen?.());
  }
  send() {}
  close() {}
}

/** A WebSocket reset inside a fill's frame: the session reads closed when that frame's cut is named, so the
 *  downloader resumes rather than failing the run as refused; the whole frame before it is delivered. */
async function aResetWebSocketIsClosedWhenItsCutFrameIsNamed() {
  (globalThis as { WebSocket?: unknown }).WebSocket = FakeWebSocket;
  const session = await WebSocketSession.connect("https://stub/", HASH);
  const delivered: number[] = [];
  const cut: string[] = [];
  session.fillFrames(0, 1, (f) => delivered.push(f.frameIndex), (i, why) => cut.push(`${i} ${why} closed=${session.stats().closed !== null}`));
  const socket = FakeWebSocket.last;
  const head = (index: number, len: number) => {
    const v = new DataView(new ArrayBuffer(8));
    v.setUint32(0, 4 + len, false);
    v.setUint32(4, index, false);
    return new Uint8Array(v.buffer);
  };
  socket.onmessage!({ data: Uint8Array.from([...head(0, 8), ...new Uint8Array(8), ...head(1, 100), ...new Uint8Array(10)]).buffer });
  socket.onclose!({ code: 1006, reason: "" });
  await new Promise((r) => setTimeout(r, 20));
  assert(delivered.join() === "0", `reset WebSocket: the whole frame before the cut is delivered (${delivered})`);
  assert(cut.length === 1 && cut[0].startsWith("1 truncated: 10 of 100 bytes") && cut[0].endsWith("closed=true"), `reset WebSocket: the cut frame is named with the session closed (${cut})`);
}

/** Lab `want`: a frame whose head is read is `arriving` until its body is, and a later want that leaves it out
 *  still takes it when it lands. */
async function aFrameArrivingIsKeptOwedByTheNextWant() {
  (globalThis as { WebSocket?: unknown }).WebSocket = FakeWebSocket;
  const session = await WebSocketSession.connect("https://stub/", HASH);
  const delivered: number[] = [];
  session.want([[0, 1]], () => {});
  const socket = FakeWebSocket.last;
  const head = new DataView(new ArrayBuffer(8));
  head.setUint32(0, 4 + 8, false);
  socket.onmessage!({ data: Uint8Array.from([...new Uint8Array(head.buffer), 1, 2]).buffer });
  await new Promise((r) => setTimeout(r, 20));
  const during = session.arriving.has(0);
  session.want([[1, 1]], (f) => delivered.push(f.frameIndex));
  socket.onmessage!({ data: new Uint8Array(6).buffer });
  await new Promise((r) => setTimeout(r, 20));
  assert(during && !session.arriving.has(0), `want: frame 0 arriving after its head (${during}), not after its body`);
  assert(delivered.join() === "0", `want: the frame left out of the next want is still delivered to it (${delivered})`);
}

/** Lab `want`: a frame a newer want leaves out before its head is read is thrown away when it lands whole, though the
 *  server, having started it, finishes it; neither want's callback is handed it. */
async function aFrameLeftOutBeforeItsHeadIsDroppedWhenItLands() {
  (globalThis as { WebSocket?: unknown }).WebSocket = FakeWebSocket;
  const session = await WebSocketSession.connect("https://stub/", HASH);
  const delivered: number[] = [];
  session.want([[0, 1]], (f) => delivered.push(f.frameIndex));
  session.want([[1, 1]], (f) => delivered.push(f.frameIndex));
  const whole = new DataView(new ArrayBuffer(8 + 8));
  whole.setUint32(0, 4 + 8, false);
  FakeWebSocket.last.onmessage!({ data: whole.buffer });
  await new Promise((r) => setTimeout(r, 20));
  assert(delivered.length === 0, `want: frame 0, left out before its head, is dropped when it lands whole (${delivered})`);
}

/** Lab `want`: a stream the server resets after its frame's head arrived leaves that frame neither arriving nor owed
 *  by the want, and names it not landed, so the next want asks it again; a stream reset before any head names none. */
async function aFrameWhoseStreamIsResetAfterItsHeadIsNotLanded() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 };
  const session = await TransportSession.connect("https://stub/", HASH);
  const notLanded: number[] = [];
  session.notLanded = (i) => notLanded.push(i);
  const errors: number[] = [];
  session.want([[5, 6]], () => {}, (i) => errors.push(i));
  const head = new DataView(new ArrayBuffer(8));
  head.setUint32(0, 4 + 100, false);
  head.setUint32(4, 5, false);
  const reset = (bytes: Uint8Array) =>
    new ReadableStream<Uint8Array>({ pull: (c) => (bytes.length ? c.enqueue(bytes.slice()) : c.error(new Error("reset")), (bytes = new Uint8Array(0))) });
  const pump = (s: ReadableStream<Uint8Array>) => (session as unknown as { pumpFramedStream(s: ReadableStream<Uint8Array>): Promise<void> }).pumpFramedStream(s);
  await pump(reset(Uint8Array.from([...new Uint8Array(head.buffer), 1, 2, 3])));
  await pump(reset(new Uint8Array(0)));
  const pending = (session as unknown as { fill: { pending: Set<number> } }).fill.pending;
  assert(notLanded.join() === "5" && !session.arriving.has(5) && !pending.has(5) && pending.has(6), `reset after its head: frame 5 not landed (${notLanded}), not arriving, not owed`);
  assert(errors.length === 0, `reset: no frame failed (${errors})`);
}

/** Today's fill, no not-landed handler set: a frame whose stream is cut after its head stays owed, and the session's
 *  close names it to the fill's `onError`, as before the lab's rescue. */
async function aFillFrameCutAfterItsHeadIsFailedAtCloseWithNoHandler() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 };
  const session = await TransportSession.connect("https://stub/", HASH);
  const errors: number[] = [];
  session.fillFrames(5, 6, () => {}, (i) => errors.push(i));
  const head = new DataView(new ArrayBuffer(8));
  head.setUint32(0, 4 + 100, false);
  head.setUint32(4, 5, false);
  let bytes = Uint8Array.from([...new Uint8Array(head.buffer), 1, 2, 3]);
  const cut = new ReadableStream<Uint8Array>({ pull: (c) => (bytes.length ? c.enqueue(bytes.slice()) : c.error(new Error("cut")), (bytes = new Uint8Array(0))) });
  await (session as unknown as { pumpFramedStream(s: ReadableStream<Uint8Array>): Promise<void> }).pumpFramedStream(cut);
  (session as unknown as { failAll(reason: string): void }).failAll("session closed: test");
  assert(errors.sort().join() === "5,6", `cut after its head, no handler: frame 5 failed at close with 6 (${errors})`);
}

for (const t of [aFillFrameCutAfterItsHeadIsFailedAtCloseWithNoHandler, aFrameWhoseStreamIsResetAfterItsHeadIsNotLanded, everyAskGoesOutAtOnce, readWholeTakesTwoReadsAFrame, readMinBoundsEachRead, readMinWithoutByobFallsBack, aCutFrameIsNamedWithItsBytes, onHeadRunsBeforeTheBodyUnderReadMin, aFailedAskWriteDisarmsItsWaiter, aResetWebSocketIsClosedWhenItsCutFrameIsNamed, aFrameArrivingIsKeptOwedByTheNextWant, aFrameLeftOutBeforeItsHeadIsDroppedWhenItLands]) {
  await t();
}
console.log(failed === 0 ? "all tests passed" : `${failed} failed`);
process.exit(failed === 0 ? 0 : 1);
