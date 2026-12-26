state: done
started: 2026-12-26 12:30 UTC
heartbeat: 2026-12-26 15:26 UTC
by: 6ViPwRaH
outputs: claude/list-every-gesture 26339e87c, PR 951 (draft)

## Plan
Decided: which want message the list sends, at each gesture, measured on the rig (`lab/want-message/`), against what ships.
Arms, interleaved by `lab/order.mjs`: S what ships (asks, depth 4, the server as built); Sb the same asks on `bbr-bound` (the bounded trial's A4);
W whole and LA less arriving on LIST-BOUNDED-TRIAL's best server (LR's: skips open, `bbr-bound`, under cwnd, `--rank-by-want --reset-unwanted`);
N new only, a page lab key, on that server: a newer list replaces the plan there, so N is run for behaviour only, labelled (no server keeps older lists).
Cells (§7 of `list-every-gesture.md`): NORMAL scroll inside held frames; RUN to a stop inside the window at a quarter frame a step; FLICK at 60 Hz
(also the thin-upstream cell's gesture); JUMPS a short jump each way; TURN. Links r40, r150 (dbts_b1); THIN: FLICK, W and S, 256 kbit/s up; WS once: W and S.
Cell 3 (raised / not raised / finished) needs two server levers not built: not run here; its row appended with its review.
Measures: the stop's wait, bytes up, bytes down for nothing (landed, never shown, outside the final window), frames twice.
Order: merge claude/list-bounded (done); build; pilot uncounted; pre-register as list-every-gesture.md §10, pushed before any counted row;
run, rows pushed as they land; §11 results, verdict with scope, plain prose for the owner; line doc; gate (CI not run); draft PR into claude/list-bounded.
## Resume

2026-12-26 15:10 UTC: Sets 1, 2 done and pushed. Set 3 running (16 visits) → gestures-thin.jsonl. Next §11 results and verdict, line doc, gate, PR.
2026-12-26 14:36 UTC: Set 2 running (11/48 at 14:30), rows pushed; then set 3: BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=S,W CELLS=FLICK LINKS=r40,r40-thin OUT=lab/want-message/rows/gestures-thin.jsonl node lab/want-message/run.mjs; then §11.
2026-12-26 14:26 UTC: Set 1 done (120 rows pushed). Set 2 running (48 visits, ~35 min) → gestures-normal.jsonl; then set 3 → gestures-thin.jsonl; then §11.
2026-12-26 14:01 UTC: Set 1 at 88/120ish, rows pushed. Next sets 2, 3 (commands in the line above), then §11.
2026-12-26 13:42 UTC: Set 1 running, rows pushed as they land (lab/want-message/rows/gestures.jsonl). Next: set 2 (ARMS=S,W,LA CELLS=NORMAL,TURN LINKS=r40,r150 RUNS=4 OUT=lab/want-message/rows/gestures-normal.jsonl), set 3 (ARMS=S,W CELLS=FLICK LINKS=r40,r40-thin RUNS=4 OUT=lab/want-message/rows/gestures-thin.jsonl), then gestures.py and §11.
2026-12-26 13:13 UTC: Set 1 at 31/120 rows (13:13), ends ~14:15. Server's written tally misattributed when arms share a server (a left session ends inside the next visit): frames twice from page landings (gestures.py). Next sets 2, 3, §11.
2026-12-26 13:02 UTC: Set 1 running (started 12:52, ~36 s a visit, 120 visits, rows pushed as they land in lab/want-message/rows/gestures.jsonl). Seen: W's server tally is one session's (W dials twice?): check sessions per visit in target/want-message/server-open-bound-cwnd-rank.log. Next sets 2, 3, then gestures.py, §11.
2026-12-26 12:52 UTC: §10 pre-registered at 9920ce10d (amended ab5992449 before any counted row: WS withdrawn). Set 1 running since 12:53 (120 visits, ~100 min) → lab/want-message/rows/gestures.jsonl; push rows as they land. Next sets 2, 3 per §10, then summary, §11, line doc, PR.
2026-12-26 12:37 UTC: 36078c8ff merged list-bounded; 1f arms/cells/newOnly pushed on claude/list-every-gesture. Next: pilot (uncounted) to set NORMAL's held range, then pre-register list-every-gesture.md §10, then counted run: BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=S,A4,W,LA,N CELLS=NORMAL,RUN,FLICK,JUMPS,TURN STEP_MS=30000 OUT=lab/want-message/rows/gestures.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
2026-12-26 12:30 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `claude/list-every-gesture` 26339e87c, draft PR 951 into `claude/list-bounded` (body updated). Merged `claude/list-bounded` c140423ad first. Protocol `list-every-gesture.md` §10 pushed before any counted row (9920ce10d, amended ab5992449: the WebSocket set withdrawn, its pilot reached no session). Results in §11, the owner's paragraph in §12, §8 corrected in place.
Built: the page lab key `wantOnWire: "newOnly"` (tested, two mutants killed); run.mjs arms S, W, LA, N, cells NORMAL, RUN, FLICK, JUMPS, TURN, r40-thin; gestures.py. 184 counted visits, none VOID or failed.
Fixtures: one 4-core cloud container, headless Chromium, the TS client, the userspace relay at 20 Mbit/s, no loss, dbts_b1 (2.1 MB frames, Tf 0.86 s), r40 and r150, 4 visits a cell. No time here is a phone's.
* Whole list against what ships, at the stop of a run, a flick or a short jump: 1.4–2.0 s against 3.6–6.1 s (2.2–3.1 × sooner), and it lands 0–2 frames for nothing where ships lands 4–8. It ties a normal scroll (4 ms) and a 256 kbit/s upstream (1.01 ×; at most 24 kbit/s up, derived).
* It loses r150's TURN: 1.3 s against 4 ms. This was not predicted, and it is the list's and not the message's (LA loses it too).
* New only: 3.6–6.6 × whole's wait, but not on a forward jump to a frame no list named (0.87–1.27 ×, which refutes that clause). It ran on a server that keeps no older list, so its figures bound it from above.
* Less arriving: ties whole (0.72–1.26 ×). The one exception is r40's turn, where 2 of 4 visits waited 2.2 s. No stall over 2.4 s, so §8's rejection holds in the model only and is corrected in place.
* Ships as built against ships on the bounded server: 0.84–1.00 × everywhere but r150 FLICK, where it is 1.36 × (refuted there).
The server's `session written` tally was misread when two arms share a server: the rig takes a session left by the arm before as the next visit's. Frames twice were counted from the page instead. This is lab-only, and named.
Gate: stops at its prerequisites (no WASM client). Run by hand: the comment budget, the links, the line doc on the tree merged onto `claude/list-bounded`, and downloader.test.mjs. CI did not run.
Actions: the r150 turn loss goes to LIST-PROPOSAL's first line (it rests on this row). Still owed: §7 cell 3 (two server levers for a begun frame, not built), the WebSocket set, the 4 Tf round trip, and a phone for every wait as a reader's.
For the owner: sending the whole list gets the image you stop on about three times sooner than today when you move fast. It costs nothing when you scroll slowly or on a thin upload line. Sending only what is new is as bad as you said. One case is worse: running forward and turning back on a slow line, where the image takes about a second. The list's design must fix that before it is adopted.
