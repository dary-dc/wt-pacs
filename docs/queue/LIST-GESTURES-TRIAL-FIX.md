state: done
started: 2026-12-26 15:44 UTC
heartbeat: 2026-12-26 16:15 UTC
by: 81FnQxoA
outputs: claude/list-every-gesture aedff3378, PR 951 (draft)

## Resume

2026-12-26 16:13 UTC: 2026-12-26 16:40 UTC: B1 (rows + TURN-CLOCK), m1–m5 pushed at a21b73379 (m3 tested, 3 mutants killed). Next: line-doc size on a scratch merge into claude/list-bounded, gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-GESTURES-TRIAL-FIX/gate.log), PR 951 body, done.
2026-12-26 16:11 UTC: 2026-12-26 16:30 UTC: TURN-CLOCK done, 24 rows; outcome (ii): W ties S at 17 (4–5 ms), LA loses (1.6 s r150); §11, §12, transport design line pushed e7e237b22. Next: m3 (remove named.frames.delete clause, mutants), line doc, gate, PR 951 body.
2026-12-26 16:03 UTC: 2026-12-26 16:14 UTC: TURN-CLOCK 15/24 rows pushed (20ae1b2e4). Next as below.
2026-12-26 15:56 UTC: 2026-12-26 16:06 UTC: TURN-CLOCK 8/24 rows pushed (aeb8634e5). Next as below.
2026-12-26 15:52 UTC: 2026-12-26 15:54 UTC: §11's TURN both stops + m1,m2,m4,m5 pushed; TURN-CLOCK counted run in progress (3/24 rows pushed, ~1 min a visit) → lab/want-message/rows/gestures-turn-clock.jsonl; if the run died, rerun the missing rounds with FIRST=<k> RUNS=<n>. Next: m3 after the run (client code is served live), TURN-CLOCK result, verdict, §12, transport design line, line doc, gate, PR 951 body.
2026-12-26 15:49 UTC: 2026-12-26 16:00 UTC: TURN-CLOCK pre-registered at 66e5d7120 (§10 set 5); pilot (2 visits, uncounted, not kept) ran. Counted run started: BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=S,W,LA CELLS=TURN-CLOCK LINKS=r40,r150 OUT=lab/want-message/rows/gestures-turn-clock.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs (rig: README build + series.mjs /tmp/wm). Next: §11 corrections, m1–m5, §12, transport design line, line doc.
2026-12-26 15:45 UTC: 2026-12-26 15:55 UTC: claimed; TURN measures recomputed from rows (match B1; TURN's stop is 18, not 17: up(17,23).reverse() ends at 18). Next: build rig (README commands), TURN-CLOCK cell + §10 pre-registration pushed, then run ARMS=S,W,LA CELLS=TURN-CLOCK LINKS=r40,r150 RUNS=4 OUT=lab/want-message/rows/gestures-turn-clock.jsonl
2026-12-26 15:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `claude/list-every-gesture` aedff3378, draft PR 951 into `claude/list-bounded` (body updated). Brief's (1) and (2), then m1–m5.
B1 from the rows: TURN turned only once 24 was shown, and its stop is 18 (`up(17, 23).reverse()`), not 17 as written. §11 now gives both stops and the time from the first input to 18 shown: W 7 487 / 9 281 ms against S 10 169 / 10 717 (r40 / r150). The turn's "loss", its theory, the verdict, §12, `docs/transport/design.md`'s line and the line doc are corrected in place.
TURN-CLOCK (one gesture 0→24→17 at 215 ms a step, every arm inputs 17 at 6 464–6 467 ms): pre-registered as §10 set 5 at 66e5d7120 before its first counted row. Arms S, W, LA; links r40, r150; 4 rounds by `lab/order.mjs`; 24 visits, none VOID or missed; `lab/want-message/rows/gestures-turn-clock.jsonl`. Measured, wait at 17, median: S 5.0 / 4.0 ms, W 4.5 / 4.0 ms: outcome (ii), no loss, and the prediction is refuted. LA 414 / 1 558 ms: less arriving loses the turn (all 4 visits on r150, 2 of 4 on r40). No fix is owed because less arriving is not the proposed form.
m1–m5 answered in §10 and §11. m3: a new test, "a landed frame wanted again is named again", fails with the clause removed; the review's two mutants still fail.
Fixtures: one 4-core cloud container, headless Chromium, the TS client, the userspace relay at 20 Mbit/s, no loss, dbts_b1 (2.1 MB frames, Tf 0.86 s), 4 visits a cell, not balanced by position. No time here is a phone's.
Gate: `scripts/gate.sh` stops at its prerequisites (no WASM client, no wasm32 target). By hand: comment budget, line docs (12 277 B), links and unset settings (same as 26339e87c), downloader tests. CI did not run.
For the owner: no, a reader who turns back does not wait longer with the whole list. Our first test let today's viewer wait longer before turning, which gave it time to fetch the image. Turned at the same moment, the whole list shows the image as fast as today on both the 40 ms and the 150 ms line. The list that leaves out what is already arriving does make you wait 1–2 s on the 150 ms line. LIST-PROPOSAL need not lead with a turn loss.
