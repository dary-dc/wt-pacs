/**
 * Tests for the TypeScript client's asks and reads, against the Node stub — run with:
 *   bash client/transport/ts/build.sh && node client/transport/ts/test/run.mjs
 */

import { TransportSession } from "../session.ts";
import { TransportSession as WebSocketSession } from "../ws-session.ts";
import { codestreamByte, envelope, StubTransport, type StubLink } from "./stub.ts";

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

/** A frame dribbled in 1 KB pieces takes one read a piece, every frame intact. */
async function aFrameIsReadAPieceARead() {
  const { session, results } = await drive({ rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 }, 3);
  assert(session.stats().mediaReads >= 3 * 64, `a read a piece, saw ${session.stats().mediaReads} for 3 frames`);
  assert(results.every(intact), "every frame bit-exact");
}

/** A stream cut inside a frame is named truncated with the bytes it carried. */
async function aCutFrameIsNamedWithItsBytes() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 10_000, chunk: 1000, cutAfter: 5008 };
  const session = await TransportSession.connect("https://stub/", HASH);
  const why = await session.requestFrame(0).then(() => "delivered", (e) => String(e.message));
  assert(why.includes("truncated: 5000 of 10000 bytes"), `a cut frame is named, saw "${why}"`);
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
  assert(session["waiters"].size === 0, `failed ask write: no waiter is left armed (${session["waiters"].size})`);
  assert(unobserved.length === 0, `failed ask write: no rejection goes unobserved (${unobserved.join("; ") || "none"})`);
}

/** A frame the server wrote under an older list and finishes after a newer list dropped it reaches the newest
 *  list's callback: the server will not write it again, so dropping it would lose it. docs/WIRE.md §The list */
async function aFrameFinishedAfterTheListDroppedItIsTaken() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16 };
  const session = await TransportSession.connect("https://stub/", HASH);
  const older: number[] = [];
  const newest: number[] = [];
  session.want([[0, 3]], (f) => older.push(f.frameIndex));
  session.want([[5, 6]], (f) => newest.push(f.frameIndex));
  StubTransport.last!["send"](envelope(2, 16));
  await new Promise((r) => setTimeout(r, 20));
  assert(older.length === 0 && newest.join() === "2", `a frame the newest list does not name is taken by it (${newest})`);
}

/** Under `listStreams` each list leaves on a stream of its own, opened in the lists' order, and none on the control
 *  stream. docs/WIRE.md §A stream for each list */
async function eachListLeavesOnItsOwnStreamInOrder() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16 };
  const session = await TransportSession.connect("https://stub/", HASH, { listStreams: true });
  for (const first of [1, 2, 3]) {
    session.want([[first, 9]], () => {});
    await new Promise((r) => setTimeout(r, 5));
  }
  const lists = StubTransport.last!.lists.map((l) => `${l.on}:${l.first}`).join();
  assert(lists === "uni:1,uni:2,uni:3", `each list on its own stream, in order (${lists})`);
}

/** An open rejected for want of a free stream is tried again with the newest list only: those it overtook are never
 *  sent. docs/WIRE.md §A stream for each list */
async function aRejectedOpenSendsTheNewestListOnly() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16 };
  const session = await TransportSession.connect("https://stub/", HASH, { listStreams: true });
  const stub = StubTransport.last!;
  stub.unisFree = 0;
  for (const first of [1, 2, 3]) session.want([[first, 9]], () => {});
  await new Promise((r) => setTimeout(r, 5));
  stub.unisFree = Infinity;
  await new Promise((r) => setTimeout(r, 40));
  const lists = stub.lists.map((l) => `${l.on}:${l.first}`).join();
  assert(lists === "uni:3", `after a rejected open, the newest list alone (${lists})`);
}

/** A slow open holds the lists behind it rather than letting a newer one open first, and takes the newest when it
 *  resolves: the lists overtaken meanwhile, its own included, are never sent. docs/WIRE.md §A stream for each list */
async function aSlowOpenIsNeverOvertaken() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16 };
  const session = await TransportSession.connect("https://stub/", HASH, { listStreams: true });
  const stub = StubTransport.last!;
  stub.openMs = [30, 1, 1];
  for (const first of [1, 2, 3]) {
    session.want([[first, 9]], () => {});
    await new Promise((r) => setTimeout(r, 5));
  }
  await new Promise((r) => setTimeout(r, 60));
  const lists = stub.lists.map((l) => `${l.on}:${l.first}`).join();
  assert(lists === "uni:3", `a slow open sends the newest list alone (${lists})`);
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

for (const t of [everyAskGoesOutAtOnce, aFrameIsReadAPieceARead, aCutFrameIsNamedWithItsBytes, aFailedAskWriteDisarmsItsWaiter, aFrameFinishedAfterTheListDroppedItIsTaken, eachListLeavesOnItsOwnStreamInOrder, aRejectedOpenSendsTheNewestListOnly, aSlowOpenIsNeverOvertaken, aResetWebSocketIsClosedWhenItsCutFrameIsNamed]) {
  await t();
}
console.log(failed === 0 ? "all tests passed" : `${failed} failed`);
process.exit(failed === 0 ? 0 : 1);
