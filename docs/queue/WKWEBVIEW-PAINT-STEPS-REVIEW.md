state: done
started: 2026-12-25 03:50 UTC
heartbeat: 2026-12-25 03:56 UTC
by: 4tqPyuUf
outputs: claude/work-ledger docs/queue/WKWEBVIEW-PAINT-STEPS-REVIEW/; claude/app-features-by-route aba2b97a4 (line doc); fix rows appended

## Plan

Decided: whether WKWEBVIEW-PAINT-STEPS's Verdict 4 (item 11 passes for I-app and I-net on the iOS 26.5 simulator) stands on its raw rows.
Checks, simplest first: (1) Protocol 4 pushed before the first counted run (commit times vs run start), the amendment before the rerun; (2) the rows are what the protocol says (18 rows, seeded interleaved order, arms, rounds); (3) each round's 7 steps and the view worker's longest silence recomputed from held.jsonl.gz/beats.txt with my own script, not the row's steps_table.py, against §13's bound (<2 s); (4) the claim stays inside the fixtures (simulator, behaviour only); (5) no arm below its best (the store-fed run's handling); (6) the harness read for a way it could pass a held worker.
Ends "ready to merge: branch, commit" or fix rows appended. Output: docs/queue/WKWEBVIEW-PAINT-STEPS-REVIEW/findings.md on claude/work-ledger.

## Resume

2026-12-25 03:54 UTC: 2026-12-25 04:25 UTC: recomputed all 36 rounds (own script); numbers agree with Results 4/5; pre-registration ok (acec1ac56 ancestor of run 51711966549's 87f72df21, amendment 9403291a0 ancestor of 1124b0f6c); found B1: run 51711966549 order 6's first key never taken (controls registered after await connectView/pairing, viewer.js:108-168); gate --quick running on 435097354; next: findings.md, fix rows appended
2026-12-25 03:52 UTC: 2026-12-25 04:05 UTC: claimed, plan pushed; reading Protocol 4, paint-steps.js, ios-paint-steps.sh at 435097354; next: own recomputation of each round from probe/51711966549 and probe/51716190582 held.jsonl.gz + server.log, pre-registration times from gh api
2026-12-25 03:50 UTC: claimed. Next: the brief.

## Result

**Done: one blocker; fix rows appended.** Blind review of WKWEBVIEW-PAINT-STEPS at `435097354` (PR 838, into `claude/app-options`). Findings: `docs/queue/WKWEBVIEW-PAINT-STEPS-REVIEW/findings.md`, this review's own reader `recompute.py` and its output `recomputed.txt` beside it.
*Holds*: Protocol 4 (`acec1ac56`) and its amendment (`9403291a0`) are ancestors of the counted runs' commits, and those are the workflow's only two runs; 36 of 36 rounds follow the seeded order (1224 + round); in run 51716190582, 18 server sessions with no store hit, so each round was fed from the network. *Measured*, recomputed: every silence, step count and last-frame time in Results 4 and 5 agrees to 0.01 s. Counted from the first step (the 45 s wait included), no view-worker silence is over 1.87 s and no other worker's is over 0.44 s. **Verdict 4 (item 11 passes for I-app and I-net) stands.**
*B1*: in run 51711966549 order 6 (frames from the store, first picture 454 ms), the first key moved nothing: seven keys moved six slices (*measured*). Results 4 calls this a superseded frame. *Derived*: `client/viewer/viewer.js` registers every reader control after `await connectView()` and `await pairing`, and `claude/release-v0` does the same. So a picture painted before those resolve ignores the reader on any browser. That is not a simulator time, so Verdict 4's "nothing to be done" does not cover it. Fix rows WKWEBVIEW-PAINT-STEPS-FIX and -FIX-REVIEW are appended: the correction in place, and the controls moved above the awaits on a new branch with a mutated test.
*Minor* m1: Results 5's `cleared.log` sentence.
*Fixtures, limits*: the row's own raw rows (one iPhone 16 simulator, iOS 26.5, macos-26), behaviour only. `gate --quick` stops at its prerequisites in this container (no WASM build), so it was not run. check_links shows the row's 4 links to others' files, comment budget ok, a clean scratch merge onto `claude/app-options`, line docs within size. CI did not run. Line doc: `aba2b97a4`.
**For the owner, in plain words.** The iPhone-simulator check holds up: I recomputed every number from the raw records and the finding stands, with no long freeze in the app's built-in browser. One small real problem turned up along the way. When a picture appears very fast, because it is already saved on the device, the viewer ignores the arrow key for a moment, until its connection finishes setting up. A fix is queued.
