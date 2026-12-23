state: done
started: 2026-12-23 20:44 UTC
heartbeat: 2026-12-23 20:52 UTC
by: m7a9KuR7
outputs: review of claude/native-nearby-depth 2f8e2b6ad (PR 778): ready to merge; findings docs/queue/NATIVE-NEARBY-DEPTH-REVIEW/findings.md

## Plan

Decides: whether PR 778 (`claude/native-nearby-depth` 2f8e2b6ad) is ready to merge into `claude/native-first-version-trial`, or which fix rows it needs.
Checks, in order: (1) the page `docs/native/evidence/nearby-depth.md` pushed at d9765dcf7 before run 51427584719 started (commit and run times from git and gh api), and the run at the page's protocol (cells, depths, rounds, seed, interleaving); (2) the rows recomputed with a script of my own, not the row's `nearby_depth_rows.py`: lateness per run, misses, the band k·P − W < φ < T_w from the fix's rows; (3) the derivation k = ⌈(W + T_w)/P⌉ checked algebraically and against the trial's §5 late frames; (4) design.md's nearby line and first-version.md §2's correction against the result; (5) code: `--depths` in `first_version.py`, the reading script's test mutated, nothing outside the brief changed, the gate's added line; (6) scope stays inside the emulated fixtures. Not merged (the brief).
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-23 20:46 UTC: 2026-12-23 20:50 UTC: checked: page pushed 20:11:11 before run created 20:11:25 (activity API); committed rows byte-identical to artifact 17702874695; own reader reproduces every N1-N4 count, the 10 late runs, W, T_w and §2's inputs from §6's rows; φ lists match the page. Next: design.md/first-version.md diffs, test mutation, scratch-merge gate, findings.
2026-12-23 20:44 UTC: claimed. Next: the brief.

## Result

NATIVE-NEARBY-DEPTH-REVIEW done: no blocker. Ready to merge: claude/native-nearby-depth, 2f8e2b6ad (PR 778, into claude/native-first-version-trial). Not merged, as the brief says.
The page was pushed at 20:11:11 UTC, before run 51427584719 was created at 20:11:25 (the workflow's only run). §1–4 are unchanged after it.
The committed rows are byte-identical to the run's artifact 17702874695.
A reader written here recomputes every count from the 144 runs: 0 misses. The only late runs are the 10 reconnect-arm runs at k = 1 inside the band, late by 8.3–17.5 ms. None was late at k = 2 or for the move. N1–N4 hold.
§2's inputs (W, T_w, the re-ask and due times, the slack near the edge) recompute from §6's rows. The floor ⌈(W+T_w)/P⌉ = 2 holds.
The lab gate is green on a scratch --no-ff merge onto the base. The line doc is 11 484 bytes. The product gate was not run here or in CI (gate.yml skips this base), and the diff touches no product file.
Minors, for the gathering row: m1, the 27 ms in design.md is a derived bound labelled measured (8–18 ms measured); m2, first-version.md §2's D_os bounds are not restated after the correction; m3, four mutants of nearby_depth_rows.py survive its test (the result is unaffected); m4, two wording slips. Details: docs/queue/NATIVE-NEARBY-DEPTH-REVIEW/findings.md.
The line doc's "Its blind review next" is left for the merging row: this review does not push to the work's branch.
For the owner: the test was planned before it ran, its data is what the machine produced, and a recount agrees. One image ahead was late by at most 0.018 s, and only when Wi-Fi dropped right at the end of a download. Two images ahead were never late. The app holds far more than two, so nothing needs building. Emulated, not a phone.
