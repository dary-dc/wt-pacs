// node lab/cache-arms/cells.test.mjs — each row check fails on the row its mutant leaves, and the cells' sizes.
import { backlogAt5s, checks, E_STEPS, inflightOf, keptOnReopen, lBars, moduleOf, params, pageQuery, pilotOf, pssAA, pssGrowth, sameSet } from "./cells.mjs";

let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));

const good = { config: { rateMBps: 125 }, verify: { ok: 50, notOk: 0 }, unwrittenAt5s: 0, deliveredMBps: 124, opened: { writer: true } };
const all = (c) => Object.values(c).every(Boolean);
check(all(checks("L", good)), "an unmutated L row passes every check");
check(!checks("W", { ...good, verify: { ok: 0, notOk: 50 } }).exact, "drop-writes: the read-back fails");
check(!checks("K", { ...good, verify: { ok: 63, notOk: 1 } }).exact, "one frame of 64 not exact fails the row");
check(!checks("L", { ...good, deliveredMBps: 60 }).delivered, "slot-held: the delivered rate fails");
check(!checks("L", { ...good, unwrittenAt5s: 3 }).allWritten, "a writer behind: frames unwritten at +5 s");
const k = { ...good, read: { damaged: [] }, damagedAsked: 7 };
check(!checks("K", k).damageReported, "no-recheck: the damaged frame goes unreported");
check(checks("K", { ...k, read: { damaged: [7] } }).damageReported, "the damaged frame reported");
const reader = { ...good, opened: { writer: false }, store: { storeWrites: 0 }, rest: { storeWrites: 0 } };
check(checks("T", reader).readerWroteNothing, "a reading tab that writes nothing passes");
check(!checks("T", { ...reader, rest: { storeWrites: 2 } }).readerWroteNothing, "tab-writes: the reading tab's writes fail");
check(checks("T", { opened: { writer: false }, rest: { storeWrites: 0 } }).readerWroteNothing, "a reading tab's reopen row, no fill of its own");
check(!checks("T", { opened: { writer: false } }).readerWroteNothing, "a reading tab with no write count says nothing passed");
check(!checks("L", { error: "x" }).ran, "a row that did not run says so");

check(moduleOf("OPFS-SYNC-aa") === "opfs-sync" && moduleOf("none") === "none", "an A/A twin loads its arm's module");
check(params("L", "2560", "none").n === 4 + 74 && params("L", "2560", "none").floor === 0, "L at S2: 10 s at 125 MB/s of 17.0 MB frames, no floor for none");
check(params("W", "512", "stub").n === 4 + 1908 && params("W", "512", "stub").credits === 3, "W at S1: 1 000 MB on credit");
// A fill key feeds the whole volume, warm frames first, in its loopback fill time: dbts_b1's 50 decoded frames of
// 17.04 MB in 4.6 s are 185 MB/s, and its coded ones 5.0 MB/s.
const b1 = params("L", "b1-decoded", "none");
check(b1.n === 4 + 50 && Math.abs(b1.rate - 185.2) < 0.1 && b1.w * b1.h === 2560 * 3328, "L at b1-decoded: 50 frames at 185 MB/s");
check(Math.abs(params("L", "b1-coded", "none").rate - 5.04) < 0.01, "L at b1-coded: 5.0 MB/s");
check(params("O", "3328", "stub").n === 32 && params("O", "512", "stub").n === 256, "O: 32 × S3, 256 × S1");
check(sameSet(E_STEPS.at(-1).expect, ["D", "A"]) && E_STEPS.length === 5, "E's sequence ends {A, D}");

/** The backlog is sampled at the last post + 5 s, not after every frame is handled: a writer 9 s behind leaves frames
 *  unwritten there (review, harness B1). */
{
  let t = 0;
  const backlog = await backlogAt5s({
    due: 10, timeoutMs: 60000, now: () => t, sleep: async (ms) => void (t += Math.max(ms, 1)),
    posted: async () => ({ count: t >= 1000 ? 10 : 5, lastAt: t >= 1000 ? 1000 : 500 }),
    progress: async () => ({ handled: t >= 10000 ? 14 : 13 }),
  });
  check(backlog.at === 6000 && backlog.handled === 13, `the backlog sampled at last post + 5 s (${backlog.at} ms, ${backlog.handled} handled)`);
}

/** K's bar: present on reopen ≥ written at the kill − the arm's writes in flight; queued frames are not written, so
 *  they buy no slack (review, harness B2). */
check(inflightOf("") === 1 && inflightOf("inflight=3&body=buffered") === 3, "writes in flight: 1 by default, else the pilot's");
check(!keptOnReopen({ written: 35, queued: 8 }, 24, ""), "K: 11 frames lost of 35 written fails, whatever is queued");
check(keptOnReopen({ written: 35, queued: 8 }, 34, "") && !keptOnReopen({ written: 35 }, 33, ""), "K: one write in flight by default");
check(keptOnReopen({ written: 35 }, 32, "inflight=3"), "K: three in flight at inflight=3");

/** The frozen pilot (`pilot-<engine>.json`) gives each arm its own picks; a plain string applies to every arm. */
check(pilotOf({ "opfs-async": "group=8MiB", cachestorage: "inflight=3" }, "cachestorage") === "inflight=3", "an arm's own picks");
check(pilotOf({ "opfs-sync": "piece=2MiB" }, "OPFS-SYNC-aa") === "piece=2MiB" && pilotOf({}, "idb") === "", "the A/A twin shares its arm's picks; none means defaults");
check(pilotOf("read=sync", "idb") === "read=sync", "a string is every arm's");

/** A mutant runs in the arm only: `none` stays clean, so L's bars against it can catch view-copy (review, harness B3). */
check(pageQuery({ arm: "none", n: 4 }, "view-copy", "inflight=3").mutant === undefined, "none runs unmutated");
check(pageQuery({ arm: "opfs-sync" }, "view-copy", "").mutant === "view-copy" && pageQuery({ arm: "idb" }, "", "").mutant === undefined, "the arm runs the mutant");

/** L's bars against `none` in the same round (§8.3): a delay p99 above `none`'s + 4 ms in every round fails the arm. */
{
  const row = (round, unit, delay, extra = {}) => ({ cell: "L", round, unit, prev: null, shown: { missedShare: 0.02, paintDelayP99: delay },
    deliveredMBps: 124, unwrittenAt5s: 0, pssGrowthMiB: 100, verify: { ok: 50, notOk: 0 }, ...extra });
  const rows = [0, 1, 2, 3].flatMap((r) => [row(r, "none", 8.5), row(r, "stub", 9), row(r, "copy", 15)]);
  const bars = lBars(rows, { frameBytes: 512 * 512 * 2, pilot: "" });
  check(bars.stub.pass && !bars.copy.pass && bars.copy.share.delayP99 === 0, "L: view-copy fails delay p99 against a clean none");
  check(bars.none === undefined && bars.stub.rounds === 4, "L: one summary an arm, over its rounds");
  const pss = lBars([row(0, "none", 8), row(0, "stub", 8, { pssGrowthMiB: 100 + 64 + 0.5 + 1 })], { frameBytes: 2 ** 19, pilot: "" });
  check(!pss.stub.pass && pss.stub.share.pss === 0, "L: PSS over none's + in flight × frame + 64 MiB fails");
  const picks = { "opfs-async": "inflight=3", cachestorage: "" };
  const perArm = lBars([row(0, "none", 8), row(0, "opfs-async", 8, { pssGrowthMiB: 100 + 64 + 1 }), row(0, "cachestorage", 8, { pssGrowthMiB: 100 + 64 + 1 })],
    { frameBytes: 2 ** 19, pilot: picks });
  check(perArm["opfs-async"].share.pss === 1 && perArm.cachestorage.share.pss === 0, "L: each arm's PSS slack is its own pilot's writes in flight");
  const late = lBars([row(0, "none", 8), row(0, "stub", 8, { unwrittenAt5s: 1 }), row(1, "none", 8), row(1, "stub", 8), row(2, "none", 8),
    row(2, "stub", 8), row(3, "none", 8), row(3, "stub", 8)], { frameBytes: 2 ** 19, pilot: "" });
  check(late.stub.pass && late.stub.share.backlog === 0.75, "L: a bar met in 3 rounds of 4 passes (≥ 75 %)");
  const four = (bad, from = 3) => lBars([0, 1, 2, 3].flatMap((r) => [row(r, "none", 8), row(r, "stub", 8, r >= from ? bad : {})]), { frameBytes: 1, pilot: "" });
  check(!four({ verify: { ok: 49, notOk: 1 } }).stub.pass, "L: one round of 4 not exact fails the arm");
  check(!four({ unwrittenAt5s: 2 }, 2).stub.pass, "L: a bar met in 2 rounds of 4 fails");
  check(!four({ shown: { missedShare: 0.04, paintDelayP99: 8 } }, 0).stub.pass, "L: missed share over none's + 1 % fails");
  check(!four({ deliveredMBps: 0.9 * 124 }, 0).stub.pass, "L: a delivered rate under 0.95 × none's fails");
}

/** An arm round that errored is a counted round with no bar met, so an arm that errors in 3 rounds of 4 fails; a round
 *  whose `none` errored judges no arm and is named (re-review, N1). */
{
  const row = (round, unit, extra = {}) => ({ cell: "L", round, unit, shown: { missedShare: 0.02, paintDelayP99: 8 },
    deliveredMBps: 124, unwrittenAt5s: 0, pssGrowthMiB: 100, verify: { ok: 50, notOk: 0 }, ...extra });
  const failed = (round, unit) => ({ cell: "L", round, unit, error: "timed out" });
  const bars = (errored) => lBars([0, 1, 2, 3].flatMap((r) => [row(r, "none"), errored.includes(r) ? failed(r, "stub") : row(r, "stub")]),
    { frameBytes: 1, pilot: "" }).stub;
  const three = bars([0, 1, 2]);
  check(!three.pass && three.rounds === 4 && three.share.exact === 0.25, `L: an arm errored in 3 rounds of 4 fails (${JSON.stringify(three)})`);
  const one = bars([0]);
  check(!one.pass && one.share.delivered === 0.75 && one.share.exact === 0.75, "L: an errored round is never exact, so one of 4 fails the arm");
  const noRef = lBars([0, 1, 2, 3].flatMap((r) => [r === 1 ? failed(r, "none") : row(r, "none"), row(r, "stub")]), { frameBytes: 1, pilot: "" }).stub;
  check(noRef.void && noRef.pass === null && noRef.noneErrored.join() === "1", `L: a round whose none errored makes the cell VOID (cache item 3) (${JSON.stringify(noRef)})`);
}

/** The PSS window opens once the page's floor probe is done: the floor's memory counts in no arm's growth (review,
 *  harness B7). */
{
  let pss = 100;
  let floorDone = false;
  const load = async () => {
    await new Promise((r) => setTimeout(r, 20));
    pss = 800;
    await new Promise((r) => setTimeout(r, 20));
    floorDone = true;
    pss = 700;
    await new Promise((r) => setTimeout(r, 20));
    pss = 760;
    await new Promise((r) => setTimeout(r, 40));
    return { ok: true };
  };
  const g = await pssGrowth({ load, floorDone: async () => floorDone, pss: () => pss, everyMs: 5 });
  check(g.row.ok && g.pssGrowthMiB === 60, `the growth from after the floor (${g.pssGrowthMiB} MiB)`);
}

/** L's PSS bar is VOID when the A/A pair's median |ΔPSS| exceeds 32 MiB: an arm failing PSS alone then passes, one
 *  failing another bar still fails (cache-plan.md §10.4 item 1). */
{
  const row = (round, unit, pssGrowthMiB, extra = {}) => ({ cell: "L", round, unit, shown: { missedShare: 0.02, paintDelayP99: 8 },
    deliveredMBps: 124, unwrittenAt5s: 0, pssGrowthMiB, verify: { ok: 50, notOk: 0 }, ...extra });
  const cell = (aaGap) => [0, 1, 2, 3].flatMap((r) => [row(r, "none", 25), row(r, "opfs-sync", 125), row(r, "opfs-sync-aa", 125 + aaGap[r])]);
  const tight = lBars(cell([2, 4, 6, 40]), { frameBytes: 2 ** 19, pilot: "" });
  check(!tight["opfs-sync"].pssAA.void && tight["opfs-sync"].pssAA.medianMiB === 5 && !tight["opfs-sync"].pass, "L: an A/A pair within 32 MiB judges PSS, 100 MiB over none fails");
  const loose = lBars(cell([30, 34, 40, 2]), { frameBytes: 2 ** 19, pilot: "" });
  check(!loose["opfs-sync"].pssAA.void && loose["opfs-sync"].pssAA.medianMiB === 32, "L: an A/A median of exactly 32 MiB is not over the line");
  const over = lBars(cell([33, 34, 40, 2]), { frameBytes: 2 ** 19, pilot: "" });
  check(over["opfs-sync"].pssAA.void && over["opfs-sync"].pass, `L: an A/A median over 32 MiB voids the PSS bar (${JSON.stringify(over["opfs-sync"].pssAA)})`);
  const slow = lBars(cell([33, 34, 40, 2]).map((r) => (r.unit === "opfs-sync" ? { ...r, deliveredMBps: 60 } : r)), { frameBytes: 2 ** 19, pilot: "" });
  check(!slow["opfs-sync"].pass, "L: a VOID PSS bar leaves the others judged");
  check(pssAA([row(0, "none", 1), row(0, "stub", 1)]) === null, "L: no A/A pair, no PSS rule");
}

/** Each process's PSS baseline and peak, a process born after the baseline from 0; the tree's growth unchanged. */
{
  let t = 0;
  const load = async () => { await new Promise((r) => setTimeout(r, 60)); return { ok: true }; };
  const byProcess = () => (t++ === 0 ? [{ pid: 1, type: "browser", pssMiB: 100 }, { pid: 2, type: "renderer", pssMiB: 50 }]
    : t === 2 ? [{ pid: 1, type: "browser", pssMiB: 110 }, { pid: 2, type: "renderer", pssMiB: 150 }, { pid: 3, type: "storage", pssMiB: 20 }]
      : [{ pid: 1, type: "browser", pssMiB: 105 }, { pid: 2, type: "renderer", pssMiB: 60 }, { pid: 3, type: "storage", pssMiB: 10 }]);
  const g = await pssGrowth({ load, floorDone: async () => true, byProcess, everyMs: 5 });
  const p = Object.fromEntries(g.pssByProcess.map((x) => [x.type, x]));
  check(g.pssGrowthMiB === 130 && p.renderer.peakMiB - p.renderer.baseMiB === 100 && p.storage.baseMiB === 0 && p.storage.peakMiB === 20,
    `PSS by process: each baseline and peak (${JSON.stringify(g.pssByProcess)})`);
}

if (failed) process.exit(1);
console.log("cache-arms: the cells' parameters and row checks hold");
