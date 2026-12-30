state: done
started: 2026-12-30 19:54 UTC
heartbeat: 2026-12-30 20:00 UTC
by: fBqE8VT3
outputs: claude/list-two-gains, 6b5bc3e41, PR 1100

## Resume

2026-12-30 19:59 UTC: B1-m4 pushed on claude/list-two-gains 10620bc2e1; next: line doc, gate by hand, ledger page copy, PR 1100 body, done
2026-12-30 19:58 UTC: B1, m2, m4 pushed on claude/list-two-gains fa5da6033b; next m1 (old pages corrected, tip rows committed), m3, ledger page copy, PR 1100, gate by hand
2026-12-30 19:54 UTC: claimed. Next: the brief.

## Result

Done: B1 and m1–m4 closed on `claude/list-two-gains` `6b5bc3e41` (PR 1100 updated; ledger page copied again at that tip). Words and two old pages only; no run redone but to commit rows.
* B1 (read, `two-gains.jsonl`): the list alone is slower than today on one cell, r150 OPEN-SCROLL, 4 022 against 3 524 ms (+498, 0.58 frame): first written first sent finishes the opening's 0–2 and a write chose 7 before 8's list arrived; today's asks outrank its fill. Corrected in §4, §7, the owner's prose and the proposed §5 line; "together" stands (S 1 479 ms there).
* m1: `list-losses-traced.md` §2 and §5 corrected in place (T sends 115 and 110 small frames twice at r40, r150); §3's "none moves a figure" corrected; rerun rows `arms-rerun.jsonl`, `finish-rerun.jsonl` committed with their commands (the latter reproduced byte for byte).
* m2: the 2 MB window named as under one `dbts_b1` frame and what that does in the model; BURST 217 against c725q's 160.
* m3: "79 to 444" and "19 to 119" labelled as unrowed intermediate runs; §5's table (10 to 105) named as the rowed judgment.
* m4: frame 0 lands at 16.4–17.1 s under T+shallow (both links) and T at r150; today's server does the same (read: `planner.rs` `next` asks before fill, `link.rs` `take_ask_priority` above every fill), so a cost of today and of T+shallow, not the model.
Fixtures and limits: the model only, one visit a cell, `dbts_b1` padded 2.08–2.20 MB and 600 50 kB frames, r40/r150/c725/c725q stand-ins; no reader's time. Gate stopped at its prerequisites (no WASM build); repo steps by hand pass (`docs/queue/LIST-TWO-GAINS-FIX/gate.log`).
For the owner: the earlier page said sending the ordered list alone was never slower than today; it is once, by half a second, when a reader scrolls while the first images of a series are still arriving on the slower link. That does not change the advice to ship the list and the small buffer together. Two older pages are corrected the same way, and the first image of a series can wait about 16 s behind later requests, which today's server already does too.
