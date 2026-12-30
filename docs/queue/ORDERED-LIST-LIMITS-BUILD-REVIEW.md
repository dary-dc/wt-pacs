state: done
started: 2026-12-30 23:19 UTC
heartbeat: 2026-12-30 23:32 UTC
by: tZz5g1v3
outputs: claude/ordered-list 2b7c5af0da reviewed (PR 1101); findings ledger 3b811ded41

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

2026-12-30 23:32 UTC: 2026-12-30 23:32 UTC: findings and mutants pushed (3b811ded41); verdict ready for the trial. Next: ledger.py done.
2026-12-30 23:23 UTC: 2026-12-30 23:23 UTC: (a)=way.diff exactly; lib 228 passed rerun; quinn-proto accounting read. Mutants M1-M8 running in /tmp/claude-0/wt.Ebdh. Next: CI read, findings.md, result.
2026-12-30 23:21 UTC: 2026-12-30 23:21 UTC: plan pushed; (a) checked identical to way.diff; building 2b7c5af0da's lib tests in a scratch worktree. Next: rerun claims, read quinn-proto 0.11.19 send window accounting, redo mutants.
2026-12-30 23:19 UTC: claimed. Next: the brief.

## Result

Ready for the trial: `claude/ordered-list`, `2b7c5af0da` (PR 1101, draft, not merged). No blocker and no fix row. Findings and mutants are in `docs/queue/ORDERED-LIST-LIMITS-BUILD-REVIEW/` (ledger `3b811ded41`).
* Scope (read): `8d7b79a5be` is `way.diff` line for line. `2554dd1197` is LIST-UNDER-WAY-LIMIT §6's proposal and nothing more: a 2 MiB window and 64 KiB pieces, under `--shallow-send-buffer` only. The off path writes as before. The counts of lines added and removed match the diff.
* quinn-proto 0.11.19's source (read): `buffered() = unacked_len + front_trimmed`, and `front_trimmed` is cleared only when a whole segment is acknowledged. That is what the model counts.
* Rerun (measured): the lib tests give 228 passed. CI on `2b7c5af0da` is all green (read).
* Mutants: eight were redone, each alone, and every one fails at least one test.
* Minors:
  * m1: the model's window check guards the model, not the product. The idle check and the tuning unit test are what test the product.
  * m2: at 4 or 8 MiB the model test fails only its floor of writes (seed 15: 5 writes, none broken). No window size is pinned.
  * m3: WIRE.md's "a message arriving is taken in the meantime" holds for the L wait only. While a frame waits on the window, the loop reads nothing. This is theory and not timed; the trial's jumps on 4.8 MB frames would show it.
* Fixtures: one cloud container and the paused-time model (8–100 Mbit/s, no loss, no QUIC, disk or browser). Nothing was timed, gate.sh was not run here, and no code or line doc was changed: this review has no output branch.
For the owner: the build does what the two studies proposed, and only that. I checked it against the library's own source, reran its tests and broke it eight ways, and each break was caught. One thing to watch in the trial: while a large image is being handed over, the server reads no new message, so a request for a specific image waits until that handover ends. The model says nothing is lost, but it does not time that wait.
