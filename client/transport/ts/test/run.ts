/**
 * Tests for the TypeScript client's asks and reads, against the Node stub — run with:
 *   bash client/transport/ts/build.sh && node client/transport/ts/test/run.mjs
 */

import { TransportSession } from "../session.ts";
import { StubTransport, type StubLink } from "./stub.ts";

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
  assert(session.stats().inFlight === 0, `failed ask write: no waiter is left armed (${session.stats().inFlight})`);
  assert(unobserved.length === 0, `failed ask write: no rejection goes unobserved (${unobserved.join("; ") || "none"})`);
}

for (const t of [everyAskGoesOutAtOnce, aCutFrameIsNamedWithItsBytes, aFailedAskWriteDisarmsItsWaiter]) {
  await t();
}
console.log(failed === 0 ? "all tests passed" : `${failed} failed`);
process.exit(failed === 0 ? 0 : 1);
