state: done
started: 2026-12-26 21:47 UTC
heartbeat: 2026-12-26 22:08 UTC
by: x8yE91Lo
outputs: claude/exact-writes-bounded, 881427310, PR #1026

## Resume

2026-12-26 21:56 UTC: Fix ccb05fd08 + docs 87a3ce692 pushed; 4 review mutants caught. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EXACT-WRITES-BOUNDED-FIX-2/gate.log, merge-target line-doc size check, PR #1026 body, done
2026-12-26 21:50 UTC: Fix pushed ccb05fd08 (is_exact bounded by frames, two planner tests, mutated). Next: review mutants.py + front-push mutant in /tmp/wt-fix, then docs, gate.sh --brief, PR #1026 body
2026-12-26 21:47 UTC: claimed. Next: the brief.

## Result

Done: review B1 fixed on `claude/exact-writes-bounded` at `881427310` (fix `ccb05fd08`), PR #1026 (draft, into `claude/release-gather-13`), body updated.
Change: `Planner::is_exact` also needs `f < frames`; an out-of-range ask past `exact_from` counts toward `ASKS_AHEAD` and is refused at its turn, past held exact asks, as on `bf428ac6f`; the hold is at most `ASKS_AHEAD` + the exact file's entries. m1's comment fixed. Removes nothing; one bound restored. Read: such an ask now ends a fill, as any refused ask does.
Measured (this container, pure planner tests and loopback through the datagram-dropping relay, 8-entry paired fixture; behaviour only): the review's probe kept as `without_exact_room_out_of_range_asks_are_not_held_without_bound` and a new refusal test pass and both fail on `a09efc571`'s form; the review's four mutants each still fail a test (`mutants.md`); `-- exact` 15 pass; suite 203 passed, 5 ignored, beside the load-sensitive `a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank`, which failed on `a09efc571` too, interleaved (owned by CONTROLLER-RELEASE-DEFAULT's B2).
Gate: `--quick --no-browser --parts lab,native` green; the product part cannot run here (`wasm-pack` absent), its server steps run by hand; CI did not run. Line doc 12 257 bytes on the merged tree.
In plain words: the server again refuses at once an app's ask for a lossless frame that does not exist, instead of keeping it in a growing list while real lossless frames wait; the next review checks this.
