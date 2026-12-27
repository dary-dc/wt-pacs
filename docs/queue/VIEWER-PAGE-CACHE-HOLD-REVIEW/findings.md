# VIEWER-PAGE-CACHE-HOLD-REVIEW: findings (2026-12-27, blind)

Reviewed: `claude/viewer-page-cache-hold` at `732267ac4b`, draft PR 1061 into `claude/release-v0`, its seven commits
on `claude/viewer-page-cache-test` (`562a1f7e45`). The reviewer wrote none of the work.

## Checks (measured or read here)

* **Page before the first counted run.** GitHub's branch activity: protocol `06867edfcd` created the branch 04:57:04;
  the first counted run 52060040182 (`1af1acb729`) was created 05:00:55. The fix arm's protocol `b0ef3ea650` pushed
  05:14:19; its counted run 52061465239 (`5bf1c3f61c`) created 05:14:39. Both before.
* **Rows against the artifacts.** Each run's artifact `page-cache-hold-rows` downloaded (17956900150, 17957166623,
  17958161407): byte-identical to `lab/page-cache-hold/rows-<run>.tsv` at the tip.
* **Counts recomputed** (`count.py` here, over the artifacts): unchanged 17/30 (9 restored), 18/30 (9), interleaved
  21/30 (8) refused at 1 s under the real cache; 0 refused in the other two ways; 0 refused while restored; 0 runs
  unfinished. Fix 30/30 refused in all three ways, 0 restored. Every number in the evidence table, the verdict
  (56 of 64 not restored, 56 of 90, 26 of 26) and the design line matches.
* **Interleaving.** The arm order in run 52061465239's rows equals `random.Random(20261227).shuffle` of 30+30, as
  `interleave.sh` states. Each check run starts its own server per way (`check.mjs` at `9294846345`, `onLeaving`),
  so a fix run's held place cannot reach the next run.
* **Browser.** The three job logs print `Chromium 141.0.7390.37`.
* **The fix's mutant.** No fix is kept (the tip's `client/` and `server/` equal `claude/viewer-page-cache-test`'s),
  so none is owed. The refuted fix acted as one: CI's gate (product) on `5bf1c3f61c` (run 52062347360) went red on
  `--leave`'s three stand-in ways (`Opening handshake failed`), so the gate catches a close that does not reach the
  server.
* **Gate.** Not runnable here (prerequisites: no WASM client build, `client/transport/wasm/pkg/`). CI's gate on PR
  1061 at `732267ac4b` (run 52065531021, `pull_request`, the merged tree): success. Merged here onto
  `claude/release-v0`'s tip: no conflict; every line doc within 12 288 bytes (release.md 12 277); comment budget ok.
* **Scope and arms.** The claim stays on Chromium 141 / ubuntu-24.04 / loopback / one place per address; no runner
  time is quoted. The fix arm was below no better form of itself that the brief allowed: the remaining forms are
  the design choice VIEWER-PAGE-CACHE-HOLD-FIX already carries.
* **Outside the brief.** Workflow (push to its own branch, `contents: read`, actions pinned, no secret), two lab
  scripts, three row files, `admission.md`, one design line, one line-doc line. Nothing else.

## Minors (wording only; for the gathering row, no fix row)

* **m1.** `admission.md` §2026-12-27: "on Chromium 141 a terminated worker's session is not closed" is stated as
  measured; what is measured is that the place is still held 1 s later. Label it *derived* (the session may close
  without the server freeing the place within 1 s).
* **m2.** "not kept" / "the cache does not keep" (verdict, `docs/client/design.md` line 63) is measured as "not
  restored on the step back, about 2 s after the leave": a page stored and then evicted counts as not kept. Say
  "not restored" or name that.
* **m3.** Run 52061154655 was started by the rows' push, not pre-registered; it is reported in full, which is right,
  but the page could say it is an unregistered replication.

## Merge note

PR 1061 is stacked on `claude/viewer-page-cache-test` (PR 1049, open), which is not in `claude/release-v0` (385
commits past their merge base `2c2fc1849e`). Merge 1049 first; then this branch at `732267ac4b` adds the seven commits.

Ready to merge: `claude/viewer-page-cache-hold`, `732267ac4b` (after PR 1049).

## For the owner, in plain words

The earlier worker's measurement is sound: I downloaded its raw results from GitHub and they are exactly what was
committed, and every count in the write-up adds up. It set its prediction down before running, and when the
prediction turned out wrong it said so. The fix it tried made things worse, and it was fully taken back, so this branch
changes no product code: it adds the measurement and its explanation. Three small wording points can wait for the
next tidy-up. It can be merged once the branch it builds on (PR 1049) is.
