state: done
started: 2026-12-30 17:14 UTC
heartbeat: 2026-12-30 17:37 UTC
by: edkmxEed
outputs: claude/list-losses-traced bf0ae817b, PR 1098 (draft into claude/list-under-cubic); docs/queue/LIST-LOSSES-TRACED/page.md

## Resume

2026-12-30 17:36 UTC: Page done on claude/list-losses-traced bf0ae817b. Running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-LOSSES-TRACED/gate.log; then the ledger page copy, the draft PR into claude/list-under-cubic, ledger.py done.
2026-12-30 17:34 UTC: Arms run: lab/want-message/model/arms.jsonl and arms.txt pushed. Next: the page's §4 results, §5 table, the owner's prose; then copy to the ledger page and finish.
2026-12-30 17:32 UTC: Predictions pushed at 4a9517155f (docs/design/evidence/list-losses-traced.md §3). Next: node lab/want-message/model/run.mjs (all arms, cells, links) > lab/want-message/model/arms.jsonl, then §4-§5.
2026-12-30 17:30 UTC: Rows traced (lab/want-message/losses.py) and the model built and checked against the rows (lab/want-message/model/, check.txt), pushed on claude/list-losses-traced. Next: the page's §1-§2 and predictions pushed, then run ARMS=L+fifo,L+waits,L+shallow,L+again,S.
2026-12-30 17:18 UTC: Claimed; reading the rows and the code (step 1). Branch claude/list-losses-traced from origin/claude/list-under-cubic, nothing pushed yet. Next: lab/want-message/losses.py (rows only), then the model.
2026-12-30 17:14 UTC: claimed. Next: the brief.

## Result

Done. Page: docs/queue/LIST-LOSSES-TRACED/page.md (= docs/design/evidence/list-losses-traced.md on claude/list-losses-traced, PR 1098 draft into claude/list-under-cubic).
Rows (measured; causes derived from the code): TURN-CLOCK r40/r150 is the build's newest-list-first rank plus a frame begun at every message; the same rank hides a 9.4 s stop in BURST's third burst at r40 and r150 (today 0.49 and 0.60 s) under the cell's 0.805 mean. FLICK and JUMPS c725: one frame more written ahead to quinn's send window (JUMPS' first stop: 25 waited behind 33's write). BURST c725 explained (20 under older lists' frames). Bytes twice SMALL c725: 43 frames in every visit; by the code only the delivery timer writes again; how the list came to be read that late is not shown. §7's causes corrected; VOID losses listed (c725 only).
Model (lab/want-message/model/, predictions pushed at 4fbd0df71 before the arms ran): today's orders in 17 of 18 cells, stops within 4 %; the build's at TURN-CLOCK r150, JUMPS and BURST stop by stop; not FLICK or BURST at r40/r150, BURST c725, nor bytes twice. Send window fitted (6 MB r40/r150, 8 MB c725).
By rule (model): first-written-first-sent alone takes TURN-CLOCK and BURST's 9.2 s; waiting after a message alone takes TURN-CLOCK; a shallow limit alone takes nothing; alone, FIFO loses FLICK to today by 0.9 s. The spec whole: every r40/r150 loss gone, no stop of the six gesture cells slower than today (SMALL: the model gives neither today's nor the build's, so the list's SMALL wins are not shown under the spec; scoped 12-30 by LIST-LOSSES-TRACED-FIX), one frame ahead of a stop (the one being finished); 0.4 s a jump slower than the build.
Remains under the spec, at a fitted 8 MB send window: c725 FLICK and JUMPS one frame (0.17 s) over today, set by quinn's send window under Cubic's 11 MB window (tie at 6 MB, two frames at 10 MB), not by L. LIST-FINISH-OR-CANCEL's step (2) (whether quinn's send window can hold the buffer) covers it; no fix row: the build is off and not to be built, its losses go under the spec.
Gate: not run, the WASM client's build needs tools the container lacks (gate.log); comment budget and line-doc size checked by hand; CI not run on a PR into claude/list-under-cubic.
For the owner: the build's two rules caused every loss on the slow links, including a hidden 9.4 s wait in a burst; the written design removes them in a simulation and, in the six gesture tests, is never slower than today there; the many-small-images test, where the list helped most, the simulation does not reproduce, so that win is not shown to survive the design. On the fast cellular link with its huge buffer, it stays one image (about 0.17 s) slower than today on a fast scroll or a jump: the network library's send window, under that controller, not the list. The deployed controller was not simulated. Decision: whether §4 should bound bytes in flight, not only the unsent buffer.
