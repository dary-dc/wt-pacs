state: started
started: 2026-12-30 23:19 UTC
heartbeat: 2026-12-30 23:19 UTC
by: tZz5g1v3
outputs: (none yet)

## Plan

Blind review (§Reviews of `queue-measure-2026-12-22.md`; this session wrote none of the work) of ORDERED-LIST-LIMITS-BUILD on `claude/ordered-list` at `2b7c5af0da` (PR 1101), against its brief and its plan.
(1) Scope: the diff from `a974573ffc` holds exactly (a) LIST-MESSAGES-UNDER-OVERLOAD's reviewed `way.diff` and (b) LIST-UNDER-WAY-LIMIT's reviewed proposal, off by default, nothing more. Checked by diffing against `way.diff` and the reviewed page.
(2) Off by default: with both switches off the config and the wire are today's. Checked by reading `tuning.rs`/`link.rs` and the off-switch tests.
(3) The claims rerun: `cargo test --lib` and `--features lab-levers`.
(4) The mutants redone, each alone: no window, body whole, idle check removed, frame sizes; each new test must fail.
(5) The model's window matches quinn-proto 0.11.19's send-buffer accounting, read from its source.
(6) The simpler form looked for.
Ends "ready for the trial: branch, commit" or fix rows (amendment 17's loop).

## Resume

2026-12-30 23:19 UTC: claimed. Next: the brief.

## Result
