state: done
started: 2026-12-23 06:15 UTC
heartbeat: 2026-12-23 06:21 UTC
by: Pm1tUzSR
outputs: review of claude/switch-wait-first-ask at cfcae20f6, PR 714; findings docs/queue/SWITCH-WAIT-FIRST-ASK-REVIEW/findings.md

## Plan

Blind review of PR 714 (`claude/switch-wait-first-ask` at `cfcae20f6`) against SWITCH-WAIT-FIRST-ASK's brief, §Reviews (code).
1. Read the diff of `emulated_rows.py`: the wait from the frame's first ask or the switch, the later; `land_ms` from the switch.
2. Rerun the test; redo its mutants (last-ask rule, switch not floored, land from ask) and see it fail.
3. Recompute the committed `runs.tsv`/`summary.tsv` from the inputs on the branch; diff against the commit.
4. Check the page's corrected medians and verdict line against the summaries; the *was* kept in place.
5. Nothing outside the brief changed (`gate.sh`, line doc); the simpler form looked for.
6. Line-doc size step on a scratch merge onto `claude/release-v0`.
Ends "ready to merge: branch, commit" or fix rows appended. Not merged (the row says so).

## Resume

2026-12-23 06:17 UTC: 06:2x: test reruns green, 4 mutants killed; interventions-1/2 and appears-2 recomputed byte for byte. Next: runner-cells from run 50949525501's artifacts, then the page's medians, scratch merge, findings.
2026-12-23 06:15 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: blind review of PR 714 (`claude/switch-wait-first-ask` at `cfcae20f6`); nothing run but the reader and its test on committed rows. Not merged.
Rerun: the test green; four mutants (last ask, no floor at the switch, landing from the ask, always from the switch) each fail it.
Recomputed byte for byte: all four directories' runs.tsv and summary.tsv, runner-cells from run 50949525501's 14 artifacts with captures; release-v0's reader reproduces release-v0's files. 27 runs change, all D1 pace; inside counts equal everywhere. The page's medians, band and landing ranges recomputed equal.
No blocker. Minors m1–m4 (wording: the 600 ms cut includes asks just before the switch; one cut for the page and the sitting-3 rule; §5.3's own statistic quoted beside the floor at the switch; `python3` for `"$PYTHON"` in gate.sh) in docs/queue/SWITCH-WAIT-FIRST-ASK-REVIEW/findings.md, for the row that gathers minors; no fix row.
Gate: scratch merge onto release-v0 (9a3ad2a8e) clean; comment budget, line-doc sizes, check_links (3 unresolved, as on release-v0) green; gate.sh stops at its prerequisites (no WASM build here, nothing installed); no CI on cfcae20f6. The line doc is the author's branch's (no output branch here).
Fixtures: the page's: Linux namespaces on ubuntu-24.04 runners, 4 vCPUs, netem, quinn 0.11.19; behaviour and order only, no phone time.
ready to merge: claude/switch-wait-first-ask, cfcae20f6
For the owner: the correction is right. Counted from the first request for a picture, the reconnect and the move deliver it at the same moment after a half-second drop on the emulated link; every number the page now quotes recomputes from the raw runs. Four small wording points are left for the gathering row.
