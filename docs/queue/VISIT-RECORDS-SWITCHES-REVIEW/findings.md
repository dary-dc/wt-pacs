# VISIT-RECORDS-SWITCHES-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `claude/visit-records-switches` at `9f7241182` (draft PR 798 into
`claude/release-v0`, base `8d8f81d40`, which is still release-v0's tip), by a session that wrote none of it. 2026-12-24.

## Checked

* **Pre-registered before the counted run** (*measured*, git and the Actions API): the page at `4c741bf43` (committed 02:32:20 UTC);
  run 51493446330 at `9051a7608`, created 02:39:50 UTC, success. Between them only `drive.py` changed (+11 lines: the report read §2
  already describes) and the macOS build fix; §2's rules and §3's predictions unchanged.
* **The rows are what the page says**: `breaks_summary.py lab/redial-after-drop/rows/breaks` reproduces `breaks.txt` byte for byte,
  0 rounds against the rules, 18 rounds. The "0 to 24 ms over the rig's paint, 12 of 12" recomputed from `rows.jsonl`: 0, 1, 1, 3, 3, 5,
  6, 8, 9, 16, 19, 24 ms. Holds.
* **Tests rerun on this container**: `telemetry.test.mjs` 17 pass; `downloader.test.mjs` ok; `deploy/visit_kept_test.py` OK;
  `server/dev-server.test.py` OK.
* **Mutants redone** (`mutants.py` beside this file): 12 of 13 killed (dedupe, the idle change, `lost()`'s and `live()`'s end, silent vs
  closed, the code, the paint before a break, unowed waits, the cap, a missing type, any word as a type, `breaksLeftOut`). Survived:
  `lost()` without `!resuming` (m1).
* **The gate on the merged tree** (release-v0 + the branch, `--no-ff`, no conflict): `--quick --brief` stops at its prerequisite, the WASM
  client not built in this container (`gate.log`), as the author's did; the line-doc size step run by hand on the merged tree: every
  line doc within 12 288 bytes (`docs/lines/client.md` 12 287). **No CI gate run exists on `9f7241182`** (the Actions API lists only the
  two `breaks-across-drops` runs on this branch): owed to the fix's review.
* **Outside the brief**: `lab/safari-session/macos_build.py` (needed for the run, a problem acted on) and the receivers' schema 5
  (needed, or every report would be refused). Nothing else.

## Blocker

**B1. A series with an optimal-quality pair records each drop twice, once per session, and nothing in the report tells them apart.**
`client/view/view-worker.js` passes `onEnded: (e) => emit("ended", e)` to both downloaders: the view's (`connect`, line 95) and the exact
series' (`connectExact`, line 105). Each runs its own session (`DownloaderClient.connect` on its own port), and the page's `ended`
handler (`client/viewer/viewer.js`, `viewEvents`) adds a break for each. Every lossy AV1 series has that pair (`pairOf` in
`client/viewer/pair.js`; `viewer.js` line 116 `if (pair) connectExact(pair)`). So one lost path gives the view's `closed` at once and
the exact session's `closed` at its next ask (`live()`) or at once if its frame was owed, each with its own `owed` and wait; an idle
timeout gives two as well. The report then reads as two ends, which is what the record exists to count (the brief: "how often each
case happens"). The ADR says "each end of the visit's session", singular, and says nothing of the second. *Theory, from the code*;
not exercised: both the counted run and §6 served a one-session HTJ2K series (`lab/redial-after-drop/run.sh` line 25-33;
`lab/visit-report/breaks.mjs`'s 80 grey frames), so the page's 18 of 18 holds for that series only.
Simplest fix, by design: only the view's downloader reports its ends (drop `onEnded` from `connectExact`; the exact session shares the
path and the page's own events), and ADR §8 says the exact series' session is not recorded and why. The other way, a field naming the
session, adds a field to every break for a count nobody asked for. Checked by: a test that a pair's two sessions ending on one drop give
one break (mutated: `onEnded` restored on the exact client must fail it), and one round of the drops on a lossy AV1 pair series, Chrome,
`removed-3s`, behaviour only.

## Minors

* **m1.** `lost()`'s `!resuming` guard: removing it fails no test, and the per-session dedupe in `sessionEnded` seems to cover it. Test
  it or drop it (the simpler form).
* **m2.** `MOST_BREAKS`'s comment "each under 40 bytes" does not hold: `[86400000,"type","bluetooth",true,1234567]` is 42 bytes and a
  visit past a day longer still. The report still fits (steps are cut, breaks come first), so only the comment's reason is wrong: say
  "at most about 50 bytes" or drop the number.
* **m3.** `closedReasonOf` (`client/transport/ts/frame-session.ts`) writes code 0 when the browser's close carries none, so `detail` 0
  is "no code" as well as a real 0 (the unit test `aLostDecodeWhoseRedialFailsIsLost` expects 0). ADR §8's "`null` where none reached
  the page" should say so.
* **m4.** `client/view/view.js`'s doc of `emit` lists the events it hears and not `ended`.
* **m5.** No line doc updated by this review: it has no output branch of its own (the fix row's line doc carries it).

## Verdict

Not ready to merge: B1. VISIT-RECORDS-SWITCHES-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
