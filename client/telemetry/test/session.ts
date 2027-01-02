/**
 * Tests for the recorder around the TypeScript client, against its Node stub — run with:
 *   bash client/telemetry/build.sh && node client/telemetry/test/session.mjs
 */

import { install, uninstall } from "../install.ts";
import { getTap } from "../tap.ts";
import { wrapSession } from "../wrap-session.ts";
import { TransportSession, type FrameResult } from "../../../client/transport/ts/session.ts";
import { codestreamByte, StubTransport } from "../../../client/transport/ts/test/stub.ts";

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

const intact = (r: { frameIndex: number; bytes: Uint8Array }) => r.bytes.every((b, i) => b === codestreamByte(r.frameIndex, i));

async function until(cond: () => boolean, ms: number) {
  const t0 = Date.now();
  while (!cond() && Date.now() - t0 < ms) await new Promise((r) => setTimeout(r, 10));
}

/** Under the telemetry patch every frame of a session read in 1 KB pieces arrives bit-exact, and the Tap closes a row for each. */
async function telemetryKeepsEveryFrameWhole() {
  const tap = install({ client: "transport-ts" });
  try {
    StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 64_000, chunk: 1000 };
    const session = wrapSession(await TransportSession.connect("https://stub/", HASH));
    const results: FrameResult[] = [];
    session.want([[0, 2]], [], (f) => results.push(f));
    await until(() => results.length >= 3, 2000);
    assert(results.length === 3 && results.every(intact), `telemetry: every frame delivered bit-exact (${results.length}/3)`);
    const report = tap.finish();
    const closed = report.client_frames.filter((r) => r.closed_at === "last_byte" && r.deliver_us != null).length;
    assert(closed === 3 && report.summary.integrity.valid === true,
      `telemetry: the Tap closes a row per frame (${closed} of 3, ${report.summary.integrity.invalid_reasons?.join("; ") || "valid"})`);
  } finally {
    uninstall();
  }
}

/** An opening list rides the session URL, yet the Tap opens a row per frame and drops none. */
async function telemetryOpensRowsForAnOpeningList() {
  StubTransport.link = { rttMs: 0, tfMs: 0, bytes: 1000 };
  // Imported here: it patches WebTransport when it loads, and must find the stub there.
  const { TransportSession: Telemetry } = await import("../session-telemetry.ts");
  const got: number[] = [];
  await Telemetry.connect("https://stub/", HASH, { list: { from: 0, to: 2, onFrame: (f) => got.push(f.frameIndex), onError: () => {} } });
  await until(() => got.length >= 3, 2000);
  const report = getTap()!.finish();
  assert(got.length === 3, `opening list under telemetry: every frame delivered (${got.length}/3)`);
  assert(report.client_frames.length === 3 && report.summary.integrity.rows_dropped === 0,
    `opening list under telemetry: a row per frame and none dropped (${report.client_frames.length} rows, ${report.summary.integrity.rows_dropped} dropped)`);
  uninstall();
}

for (const t of [telemetryKeepsEveryFrameWhole, telemetryOpensRowsForAnOpeningList]) {
  await t();
}
console.log(failed === 0 ? "all tests passed" : `${failed} failed`);
process.exit(failed === 0 ? 0 : 1);
