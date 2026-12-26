state: started
started: 2026-12-26 22:09 UTC
heartbeat: 2026-12-26 22:28 UTC
by: nsUYiJsq
outputs: (none yet)

## Plan

Review `claude/exact-writes-bounded` at `881427310` against `a09efc571` and FIX-2's plan, blind (this session wrote none of it).
1. Diff `a09efc571..881427310`: only `is_exact`'s upper bound, two planner tests, m1's comment, two doc lines; anything else is a finding.
2. Probe (`EXACT-WRITES-BOUNDED-FIX-REVIEW/probe.diff`) on the fix (passes) and on `a09efc571` (fails); the two new tests on `a09efc571` (fail).
3. The review's mutants redone on the fix: `mutants.py` removed, acks, insend; the front-push order mutant; each caught.
4. The hold bounded in range and out of range: a planner probe mixing in-range repeats, distinct in-range asks and out-of-range asks without room.
5. `-- exact` and the library suite; `scripts/gate.sh` parts this container can run.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-26 22:28 UTC: Probes and 7 mutants done on 881427310 (all caught; a09efc571 fails 4 tests). Next: library suite in /tmp/wt-fix/server, then scripts/gate.sh --brief --quick --no-browser, findings.md, done
2026-12-26 22:10 UTC: Plan pushed; worktrees /tmp/wt-fix (881427310) and /tmp/wt-old (a09efc571). Next: cargo test --release planner probe on both, then mutants.py
2026-12-26 22:09 UTC: claimed. Next: the brief.

## Result
