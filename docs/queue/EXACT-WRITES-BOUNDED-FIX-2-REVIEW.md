state: done
started: 2026-12-26 22:09 UTC
heartbeat: 2026-12-26 22:39 UTC
by: nsUYiJsq
outputs: claude/work-ledger docs/queue/EXACT-WRITES-BOUNDED-FIX-2-REVIEW/; reviewed claude/exact-writes-bounded 881427310, PR #1026 (not merged)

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

Done: `claude/exact-writes-bounded` at `881427310` (PR #1026, draft, into `claude/release-gather-13`) reviewed blind against `a09efc571`: ready to merge: claude/exact-writes-bounded, 881427310. Not merged.
Read: only `is_exact`'s upper bound (`f < frames`), two planner tests, m1's comment and two doc lines changed; nothing else in the planner.
Measured (this container, pure planner tests and loopback through the datagram-dropping relay, 8-entry paired fixture; behaviour only): the previous review's probe and both new tests pass on the fix and fail on `a09efc571`; a new mixed probe (10 000 view, repeated and distinct in-range exact, and out-of-range asks without room) keeps at most `ASKS_AHEAD + 8` in hand and serves exact asks in arrival order once room returns, failing on `a09efc571`; the review's four mutants and two new ones (`<= frames`, repeats not dropped) each fail a test; `-- exact` 17 pass, suite 206 passed, 5 ignored.
Gate: `--quick --no-browser --parts lab,native` green; the product part's server steps by hand (comment budget, both feature sets, no-io_uring) green; wasm build and browser steps not run here; CI did not run.
m1 (minor, no fix row): an out-of-range ask past `exact_from` now ends a running fill (measured, `probe3.rs`); on `a09efc571` the fill went on. Same as any other refused ask.
Files: `docs/queue/EXACT-WRITES-BOUNDED-FIX-2-REVIEW/` (findings.md, probe2.rs, probe3.rs, gate.log, server-steps.log).
In plain words: the server again refuses a bad lossless ask at once and keeps only a short list of real ones while they wait; every broken version tried was caught. One side effect: such a bad ask also stops a running range request, as other bad asks already do.
Owner: keep m1's behaviour (one rule: a refused ask ends the fill) or ask for the fill kept on such asks.
