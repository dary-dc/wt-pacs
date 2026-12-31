state: done
started: 2026-12-31 18:46 UTC
heartbeat: 2026-12-31 18:51 UTC
by: zuXhatP2
outputs: claude/work-ledger 1b8f69235e, 220bbefbad, 1ac03b2c38; no PR

## Resume

2026-12-31 18:50 UTC: page corrected and results-wider (CUT=1) pushed; waiting on CUT=1 results.txt (all ways), then §3 counts
2026-12-31 18:49 UTC: checker pushed at 1b8f69235e (cut, let-go set, faults put back); running CUT=1 results.txt and CUT=1 WIDER=1 build 7-forget R-redial 6-count; next: page.md fixes B1 B2 m1-m3
2026-12-31 18:47 UTC: taken 18:50; brief's plan; next: orders.py gets cut (CUT=1) + 7-forget deferred rule from orders_rev.py, rerun results*.txt, then page.md fixes
2026-12-31 18:46 UTC: claimed. Next: the brief.

## Result

Done, nothing built: `docs/queue/LIST-NEVER-TWICE/page.md` and its `check/` corrected in place with dated notes; the answer, proposals A (`forget`) and B (a new connection) and the recommendation unchanged.
B1: `check/orders.py` gets the cut (`CUT=1`: a frame fails on its way and never lands, sharing the losses' budget); both pages treat it as had (A puts it in its let-go set, B re-dials); §1's row, §2's rows and both pseudocodes say so.
B2: 7′'s page keeps the frames let go since their last `forget` and names those its list names, once each; §2's state column is that set; the "every listed frame once had" reading is a fault put back (`fault:7-forget-every-had`: held, twice).
m1 paraphrased (`bytesAgain`, l. 825–828, read); m2 the server's BBR-based startup beside §4's figures (read, theory); m3 the cut in §3's events and the limits.
Checked (`CUT=1`, cloud container; 3 frames, 3 views, 3 moves, 1 loss, 1 redial, 2 on the way; wider 4, 2, 1, 3): 7′ holds, 36 085 states, wider 575 871; R holds, 10 619, wider 57 049; build unwanted as before; 6 now finds never (its page has no rule for a cut; not proposed, not designed here). Faults put back: the cut not treated as had, under 7′ and R, each caught (never) only with the cut.
A diff of the page shows only these lines. Orders only, no time or bytes; no phone, browser or lab host.
For the owner: both fixes are one page rule each, no new field; with them neither proposal can lose a frame or send it twice in any order the checker tries.
