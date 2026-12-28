state: done
started: 2026-12-28 03:05 UTC
heartbeat: 2026-12-28 03:16 UTC
by: kwWHpSFJ
outputs: review of claude/fill-frames-sent-twice 7116106679 (PR 1090): ready to merge; findings docs/queue/FILL-FRAMES-SENT-TWICE-CAUSE-REVIEW/findings.md; rows FILL-FRAMES-ASKED-THEN-ACKED(-REVIEW) appended

## Plan

Decided: a blind review of `claude/fill-frames-sent-twice` 7116106679 (PR 1090) against its brief and §Reviews; no new run.
1. Recount the twice-sent frames from run 52200230052's `relay.log` with my own counter, not `twice.py`; then check `twice.py` agrees.
2. Read the side named (server, `link.rs` `Media::ranks_up`) against the source: is a fill-written, unacked frame really written again on an ask at the parent; does the page's ask follow `docs/WIRE.md`.
3. The test `an_ask_finishes_ahead_of_the_fill_queued_before_it` on the parent (fails) and on the fix (passes); redo the two mutants.
4. Recompute run 52209410254's counts and byte ratios from its rows; protocol commit 3981210102 before the run's first counted visit; arms interleaved by seed.
5. Nothing outside the brief changed; the simpler form looked for. Gate where this container can run it; line-doc size on the tree merged onto `claude/iphone-scheme-check-stall`.
Ends "ready to merge: branch, commit", or fix rows appended.

## Resume

2026-12-28 03:10 UTC: Counts of 52209410254 recomputed independently (server-N.out windows, my relay counter): all match, seeded order matches, protocol 3981210102 at 02:11 before run 02:25, 24/24 whole. M1 found: 6 of 11 residual twice frames were asked BEFORE the relay had the fill copy whole; server served the ask 0.15-2.6 s later, after the copy was acked (page's 'What the fix leaves' wrong for those). Next: server tests at tip running (cargo test -p series-server), then test on parent link.rs/pipeline.rs and two mutants.
2026-12-28 03:07 UTC: Recount of 52200230052 relay.log done by my own counter: 181 of 181 twice frames asked, all under the fill's k, 19 asked-under-k once in sessions 2,9,15,17-19,21 (agrees). Code read: client delivers by index, no stop on ask. Next: server tests at tip 7116106679, test on parent's link.rs/pipeline.rs, two mutants; then recompute 52209410254 counts.
2026-12-28 03:05 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/fill-frames-sent-twice`, `7116106679`** (draft PR 1090 into `claude/iphone-scheme-check-stall`). Findings: `docs/queue/FILL-FRAMES-SENT-TWICE-CAUSE-REVIEW/findings.md`.
Rechecked blind. I recounted run 52200230052's `relay.log` with my own counter: 181 of 181 twice-sent frames were asked by the page, and every one was under the fill's k. The server's side (2) holds against the source: the page's waiter takes a frame from whichever stream brings it.
The test fails on the parent's `link.rs`/`pipeline.rs` ("carried 2 times, 65 streams"). Both mutants fail it.
I recomputed run 52209410254's counts another way (bytes per server process window), and every visit matches. The seeded order matches. Protocol `3981210102` came before the run, and 24 of 24 visits were whole.
Merged onto the target's tip `dcc6b77b79` with no conflict. Server tests (193; telemetry 199), the no-default check, the comment budget, links and line-doc size all pass there. `gate.sh --quick` stops at its prerequisites (no WASM build). CI did not run.
M1 (measured): the page's reading of what the fix leaves is wrong for 6 of 11 frames. They were asked before the fill's copy was whole at the relay, and the server served the ask 0.15–2.57 s later, after the copy was acknowledged. Part of the residual is the server's.
m2: an untested path, where a fill stream that was acknowledged or stopped is forgotten (mutant D passes). There is also a stop-then-ask race (theory).
m3 and m4 are minors.
Appended FILL-FRAMES-ASKED-THEN-ACKED and its review.
Fixtures: `dbts_a1`, iOS 27.2 simulator, one xcode-27 runner, the scheme via the loopback relay. Behaviour only.
For the owner: the fix does what it says. The frame the server already queued is moved forward instead of being sent again, and the extra data drops from about 16 % to about 4 %. Some of what is left is the server deciding a little late, and a follow-up row looks at that.
