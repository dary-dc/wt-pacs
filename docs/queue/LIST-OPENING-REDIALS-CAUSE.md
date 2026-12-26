state: done
started: 2026-12-26 18:36 UTC
heartbeat: 2026-12-26 22:31 UTC
by: fqS4jncs
outputs: claude/list-opening-redials, e427eb683, PR 1038

## Resume

2026-12-26 22:25 UTC: Both sets done: second dials 0 of 159 with the repair (W 60 a link), 19 of 79 on the mutant; the server test fails on the mutant. All pushed. Now: scripts/gate.sh --brief, then draft PR into claude/list-bounded, line doc, done.
2026-12-26 21:55 UTC: Set 2 past 60 of 80. Same next steps.
2026-12-26 21:25 UTC: Set 2 running (rows/redial-fix-w.jsonl, about 22:00 UTC end); §4, §5 written for set 1 and list-with-a-bound §8 corrected (pushed). Then tests + mutation, gate, line doc, PR.
2026-12-26 21:05 UTC: Set 1 done, 159 of 160 (the last visit, R r150 round 19, cut by the session's 2 h job limit): second dials W 0/40, R 0/39, W-before 8/40, R-before 11/40, at both links. Set 2 (W, RUNS=40, rows/redial-fix-w.jsonl) running, about 65 min. Then: tests + mutation, gate, results §4, correct list-with-a-bound §8 in place, line doc, PR.
2026-12-26 20:50 UTC: Counted run: set 1 near its end (mutants re-dial at both links, the repair none so far); set 2 (W 80 visits) follows. Same next steps.
2026-12-26 20:22 UTC: Counted run: set 1 past 100 of 160, rows pushed; same next steps.
2026-12-26 19:43 UTC: Counted run: 53 of set 1's 160 visits pushed; one second dial so far, in R-before (the mutant) at r40, none with the repair. Test drafted uncommitted in server.rs (under_ranked_frames_the_session_is_answered_first), compiled after the run. Same next steps.
2026-12-26 19:12 UTC: Counted run going (about 48 s a visit: set 1 to about 21:10, set 2 to about 22:15 UTC); rows pushed as they land. Resume: if /tmp/claude-0/counted.sh died, rerun the set with FIRST=<next round> into the same OUT; then results §4 of docs/design/evidence/list-opening-redials.md, server test + mutation, gate, line doc, draft PR into claude/list-bounded.
2026-12-26 19:01 UTC: Cause traced and pre-registered at ee72bcbd3 (docs/design/evidence/list-opening-redials.md §3): the 200 at rank 0 behind media ranked above it; repair patches/wtransport-0.7.2-response-first.patch. Counted run in progress: bash /tmp/claude-0/counted.sh (set 1 rows/redial-fix.jsonl 160 visits, set 2 rows/redial-fix-w.jsonl 80); mutant binary target/before/series-server built from aedff3378. Next: push rows as they land, results §4, server test of the order + mutation, gate, line doc, draft PR into claude/list-bounded.
2026-12-26 18:43 UTC: Repro running (target/want-message, rows/redial-trace.jsonl; quinn STREAM trace, Chromium net log via NETLOG, run.mjs SERVER_LOG hook uncommitted). First R visit at r40 re-dialled: the 200 response (client bidi 0, 9 B) was first transmitted 6.3 s after accept, after the media ranked above 0. Next: per-connection timeline for every visit, then r150, then the repair.
2026-12-26 18:38 UTC: Reading done in part: redialling arms (L, LR, R) all rank the opening's frames above 0 (walk = asks, i32::MAX-n; ranks >0), non-redialling (A4, B, A*-bound) open with a fill at 0, -1...; next: wtransport accept + quinn scheduling, build rig (README of lab/want-message), reproduce at r40 with logs. Branch claude/list-opening-redials.
2026-12-26 18:36 UTC: claimed. Next: the brief.

## Result

Cause found and repaired (measured, docs/design/evidence/list-opening-redials.md on claude/list-opening-redials, draft PR 1038 into claude/list-bounded).
Cause: the 200 that the browser's `ready` waits for sat at quinn's priority 0 on the CONNECT stream, behind the opening's frames ranked above 0 (L's walk at the asks' rank, R's and LR's --rank-by-want); quinn sends the highest priority first, so in the visits where the first frame was queued before the 200 left, the 200 waited behind up to 17 MB, past the page's 5 s deadline. Shown by quinn's STREAM trace (rows/redial-trace*.jsonl, -sessions.txt). The server's order, not the rig or the list's message.
Repair: patches/wtransport-0.7.2-response-first.patch sets the CONNECT stream to i32::MAX before the 200 (3 lines, no lever, no media rank changed).
Run, pre-registered at ee72bcbd3, cell JUMP, r40 and r150: second dials 0 of 159 with the repair (W 60 a link, the proposal's bar; R 39), 19 of 79 on the binary without it, at both links; first picture with the repair within 1.4 % / 1.7 % of A4's. Set 1 has 159 of 160 visits (one cut by the job limit, named).
Corrected in place: list-with-a-bound.md §8 (r150 is not spared: 7 of 39 there without the repair; why the earlier rows had none at r150 is not shown).
Test: under_ranked_frames_the_session_is_answered_first passes 5 of 5, fails at its first dial without the patch.
Shipped server: no path found by reading (opening fill at or under 0, asks only after ready); the patch is in its build at no cost. No fix row appended.
Limits: one 4-core container, userspace relay at 20 Mbit/s without loss, headless Chromium, dbts_b1's 2 MB frames; a lost 200 argued, not run; no time is a phone's.
Gate: not whole here: the product part needs wasm-pack (absent); the lab part stops at lab/disk-access-bench/arms/*.patch, failing on the base aedff3378 too. By hand: comment budget, the patch check, series-server tests default, lab-levers, telemetry: all pass (docs/queue/LIST-OPENING-REDIALS-CAUSE/). CI did not run.
For the owner: loss 1 of the list proposal is repaired, and LIST-PROPOSAL §4 item 1 can say so once LIST-OPENING-REDIALS-CAUSE-REVIEW agrees. In plain words: when a study opens, the browser waits for a short "connected" reply before anything else; the new ordering sent images ahead of that reply, so about one opening in four waited behind 17 MB of images, gave up after 5 s and connected again (first image at 8 to 12 s instead of 2 to 5). The reply now always goes first; with it no opening connected twice in 159.
