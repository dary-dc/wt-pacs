state: done
started: 2026-12-03 13:37 UTC
heartbeat: 2026-12-03 13:41 UTC
by: fUpaD9id
outputs: claude/work-ledger docs/queue/WINDOW-V1-TAIL/ (answer.md, tail.py, tail.txt); docs/lines/client.md §Open 2
## Resume
Done. Nothing left to resume. WINDOW-ONE-PAGE-REVIEW needs this answer (with WINDOW-ONE-PAGE).
## Result
Theory and arithmetic only (nothing run); fixtures dbts_b1 (W 15) and dbts_b_max (W 9) by metadata; L 133-135 ms one
phone (M, three decoders busy), 97 ms one cloud host WebCodecs at 1x (M, the only desktop-class figure), dbts_b_max's L
assumed x1.6 by pixels (A).
* A turn at pace v needs H = ceil(v (L + delta)) decoded frames behind (T); delta the wait for a free decoder: 0, L with
  the queue following the want (SCROLL-BACKLOG), 2L today (perDecoder 2). It does depend on speed, device and series.
* Under O1 (d) the reader is held at the decode rate R = N/L, so H <= N (1 + k): 3 / 6 / 9 with three decoders (D).
* dbts_b1 G 1: 0.3W = 5 leaves at most 45 ms at R on the phone; today's 7 and the recommended 6 none. dbts_b_max: 0.3W = 3
  leaves 110 ms at 9.4 slices/s on the phone (D on A). G 8 past W: a turn needs ~8.5 L behind (11 frames at 9.4, phone):
  no share of a two-group window covers it.
* Each frame moved from ahead to behind costs 1/(v - mu) of burst after a rest on a slow link (0.29 s at 9.4, LTE 22), D.
* Recommended: H = min(2N, floor((W-1)/2)) (6 on dbts_b1, 4 on dbts_b_max), not a share, not by pace. Other side: by pace
  gives ~0.9 s more burst after a rest on LTE 22 at 9.4, at the cost of pace and latency state; revisit if O1 (e) is taken.
* Refuting cell: R2's turn legs at the display's pace, dbts_b1 G 1, slowed decoder 134 ms x3 or the phone, H 3/6/7 + A/A.
Owner: none asked; O1 stays the owner's, and (e) would reopen the speed question (answer.md §5).
