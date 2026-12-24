state: done
started: 2026-12-24 04:20 UTC
heartbeat: 2026-12-24 04:31 UTC
by: 1JVR19Aw
outputs: claude/bbr-bound-first-round 5d1453d3a, PR 803; claude/bbr-start-for-release 6cf1d9535, PR 785

## Resume

2026-12-24 04:31 UTC: Steps 1 and 2 pushed: claude/bbr-bound-first-round 5d1453d3a; claude/bbr-start-for-release 6cf1d9535 (PR 785). Next: line-doc size on merged trees, PR for the code branch, done.
2026-12-24 04:27 UTC: Step 2 code pushed: claude/bbr-bound-first-round de04f65a5 (tests fail on parent, 3 mutants). Next: gate on it; step 1 §8 + design line + line doc on claude/bbr-start-for-release; then PRs, done.
2026-12-24 04:20 UTC: claimed. Next: the brief.

## Result

Done. (1) Page, no code: `bbr-clock-at-start.md` §8 corrected in place on `claude/bbr-start-for-release` 6cf1d9535 (PR 785): "46 packets" is 46 bytes, a `loss_bound.rs` defect, not the overshoot; the cell's loss comes in bursts (measured, `bursts.py`: under the bound 26–27 events a visit of median 11 packets, 4–5 % one packet; REL/FIX median 27 and 40); "theory refuted" becomes not tested; bytes undecided (A: +0.026, 95 % −0.17 to +0.29, at `1000-40-q10`; −0.059, −0.18 to +0.14, at `300-40-l1`; `recompute.py`); m2's FIX-B 8 of 20 against FIX 1 of 20. Design line and line doc rescoped. The verdict does not move: the patch waits for T1.
(2) Code: `claude/bbr-bound-first-round` 5d1453d3a, draft PR 803 into `claude/release-v0`. A round closes only once it has delivered the window's floor (4 packets), and is judged at the end of its closing batch with that batch's in-flight. This removes the stale in-flight and the verdict on a tiny round, and adds no constant. `transport-conclusions.md` §1 corrected in place, with draft-ietf-ccwg-bbr-07 (2026-11-18) quoted verbatim. Two tests replay the trace: both fail on the parent, and each of three mutants is caught.
Fixtures: the run's rows at `bd9e305a3` (two cells, 40 ms, one GitHub runner); unit tests only, no rerun (T1's).
Gate: `scripts/gate.sh` stops at its prerequisites in this container (no WASM toolchain, not installed by rule). Server tests (both features), both `cargo check`s, comment budget and links pass (`docs/queue/BBR-START-UNDER-BOUND-FIX/steps-code.log`). CI's gate does not run for either branch: the full gate is owed to the review. Each branch's line doc fits on a merge onto the release (12 068 and 12 243 B). PR 785 already conflicted with the release in the line doc's header before this row.
For the owner: the bound's slow fill at 1 % loss was partly the bound's own bug. It capped a connection at 4 packets after losing one tiny packet before its first real round trip. That is fixed and tested. The rig's losses come in clumps of ~11 packets, not one at a time, so the 17 % is a cost under clumped loss only. The bytes test was too noisy to say whether the clock patch still costs bytes under the bound. Nothing changes for you: the patch still waits for T1.
