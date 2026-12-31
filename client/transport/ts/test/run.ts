/**
 * Tests for the TypeScript client's lists and reads, against the Node stub — run with:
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

/** One list of frames `0..frames`, until all have come. */
async function drive(link: StubLink, frames: number) {
  StubTransport.link = link;
  const session = await TransportSession.connect("https://stub/", HASH);
  const stub = StubTransport.last!;
  const results: { frameIndex: number; bytes: Uint8Array }[] = [];
  await new Promise<void>((done) => session.want([[0, frames - 1]], [], (f) => results.push(f) === frames && done()));
  return { session, stub, results };
}

function inOrder(v: number[]): boolean {
  return v.every((x, i) => i === 0 || v[i - 1] < x);
}

/** A list is one `want`, with no `forget` unless one names a frame, and every frame comes back in its order. */
async function aListIsOneWantAndItsFramesComeInOrder() {
  const { session, stub, results } = await drive({ rttMs: 20, tfMs: 2, bytes: 16 }, 6);
  assert(stub.lists.length === 1 && !("forget" in stub.lists[0]), `one want, no forget (${JSON.stringify(stub.lists)})`);
  assert(results.length === 6 && inOrder(results.map((r) => r.frameIndex)), "all frames, in order");
  session.want([[2, 2]], [2], () => {});
  await new Promise((r) => setTimeout(r, 10));
  assert(JSON.stringify(stub.lists[1]) === '{"order":[[2,2]],"forget":[2]}', `forget rides the list that names it (${JSON.stringify(stub.lists[1])})`);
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
  const why = await new Promise<string>((r) => session.want([[0, 0]], [], () => r("delivered"), (_, reason) => r(reason)));
  assert(why.includes("truncated: 5000 of 10000 bytes"), `a cut frame is named, saw "${why}"`);
}

/** A list whose control write fails leaves no rejection unobserved, and its frames owed are named once the session goes. */
async function aFailedListWriteLeavesNoRejectionUnobserved() {
  const unobserved: string[] = [];
  const onUnobserved = (e: unknown) => void unobserved.push(String(e));
  process.on("unhandledRejection", onUnobserved);
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16, failWrites: true };
  const session = await TransportSession.connect("https://stub/", HASH);
  session.want([[0, 1]], [1], () => {});
  await new Promise((r) => setTimeout(r, 50));
  process.off("unhandledRejection", onUnobserved);
  assert(unobserved.length === 0, `failed list write: no rejection goes unobserved (${unobserved.join("; ") || "none"})`);
}

/** A frame the server wrote under an older list and finishes after a newer list dropped it reaches the newest
 *  list's callback: the server will not write it again, so dropping it would lose it. docs/WIRE.md §The list */
async function aFrameFinishedAfterTheListDroppedItIsTaken() {
  // Writes fail, so the stub serves nothing of its own: only the frame the test sends.
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 16, failWrites: true };
  const session = await TransportSession.connect("https://stub/", HASH);
  const older: number[] = [];
  const newest: number[] = [];
  session.want([[0, 3]], [], (f) => older.push(f.frameIndex));
  session.want([[5, 6]], [], (f) => newest.push(f.frameIndex));
  StubTransport.last!["send"](envelope(2, 16));
  await new Promise((r) => setTimeout(r, 20));
  assert(older.length === 0 && newest.join() === "2", `a frame the newest list does not name is taken by it (${newest})`);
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

/** A WebSocket reset inside a list's frame: the session reads closed when that frame's cut is named, so the
 *  downloader resumes rather than failing the run as refused; the whole frame before it is delivered. */
async function aResetWebSocketIsClosedWhenItsCutFrameIsNamed() {
  (globalThis as { WebSocket?: unknown }).WebSocket = FakeWebSocket;
  const session = await WebSocketSession.connect("https://stub/", HASH);
  const delivered: number[] = [];
  const cut: string[] = [];
  session.want([[0, 1]], [], (f) => delivered.push(f.frameIndex), (i, why) => cut.push(`${i} ${why} closed=${session.stats().closed !== null}`));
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

/** A frame cut on its way under an older list is named to the newest list's `onError`, so the page counts it had and
 *  names it in `forget` when it wants it again. */
async function aFrameCutUnderAnOlderListIsNamed() {
  (globalThis as { WebSocket?: unknown }).WebSocket = FakeWebSocket;
  const session = await WebSocketSession.connect("https://stub/", HASH);
  const named: string[] = [];
  session.want([[0, 1]], [], () => {});
  session.want([[5, 6]], [], () => {}, (i, why) => named.push(`${i} ${why}`));
  const head = new DataView(new ArrayBuffer(8));
  head.setUint32(0, 4 + 100, false);
  head.setUint32(4, 0, false);
  FakeWebSocket.last.onmessage!({ data: Uint8Array.from([...new Uint8Array(head.buffer), ...new Uint8Array(10)]).buffer });
  FakeWebSocket.last.onclose!({ code: 1006, reason: "" });
  await new Promise((r) => setTimeout(r, 20));
  assert(named.some((n) => n.startsWith("0 truncated")), `a frame cut under an older list is named to the newest (${named})`);
}

for (const t of [aListIsOneWantAndItsFramesComeInOrder, aFrameIsReadAPieceARead, aCutFrameIsNamedWithItsBytes, aFailedListWriteLeavesNoRejectionUnobserved, aFrameFinishedAfterTheListDroppedItIsTaken, aResetWebSocketIsClosedWhenItsCutFrameIsNamed, aFrameCutUnderAnOlderListIsNamed]) {
  await t();
}
console.log(failed === 0 ? "all tests passed" : `${failed} failed`);
process.exit(failed === 0 ? 0 : 1);
