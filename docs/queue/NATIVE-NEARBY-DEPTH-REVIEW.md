state: started
started: 2026-12-23 20:44 UTC
heartbeat: 2026-12-23 20:44 UTC
by: m7a9KuR7
outputs: (none yet)

## Plan

Decides: whether PR 778 (`claude/native-nearby-depth` 2f8e2b6ad) is ready to merge into `claude/native-first-version-trial`, or which fix rows it needs.
Checks, in order: (1) the page `docs/native/evidence/nearby-depth.md` pushed at d9765dcf7 before run 51427584719 started (commit and run times from git and gh api), and the run at the page's protocol (cells, depths, rounds, seed, interleaving); (2) the rows recomputed with a script of my own, not the row's `nearby_depth_rows.py`: lateness per run, misses, the band k·P − W < φ < T_w from the fix's rows; (3) the derivation k = ⌈(W + T_w)/P⌉ checked algebraically and against the trial's §5 late frames; (4) design.md's nearby line and first-version.md §2's correction against the result; (5) code: `--depths` in `first_version.py`, the reading script's test mutated, nothing outside the brief changed, the gate's added line; (6) scope stays inside the emulated fixtures. Not merged (the brief).
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-23 20:44 UTC: claimed. Next: the brief.

## Result
