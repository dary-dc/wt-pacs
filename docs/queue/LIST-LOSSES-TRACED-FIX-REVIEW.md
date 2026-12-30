state: done
started: 2026-12-30 18:08 UTC
heartbeat: 2026-12-30 18:10 UTC
by: XrA5uJ8B
outputs: docs/queue/LIST-LOSSES-TRACED-FIX-REVIEW/findings.md; reviewed claude/list-losses-traced b2dc42c54, PR 1098 (not merged)

## Resume

2026-12-30 18:08 UTC: 18:15 read findings and the fix diff bf0ae817b..b2dc42c54. Next: recompute SMALL numbers from arms.txt and fixed-tip-small.jsonl (under_cubic.py), losses.py for m1/m2, check ledger copy; write docs/queue/LIST-LOSSES-TRACED-FIX-REVIEW/findings.md
2026-12-30 18:08 UTC: claimed. Next: the brief.

## Result

Holds. Blind review of claude/list-losses-traced b2dc42c54 (PR 1098, draft into claude/list-under-cubic, not merged) against bf0ae817b: docs/queue/LIST-LOSSES-TRACED-FIX-REVIEW/findings.md.
B1 closed: SMALL's model rows equal arms.txt (r40 139/136/262/147/136/136/162, r150 236/232/444/233/232/232/264, c725 625 all; bytes 1.000 in all 21 SMALL arms); the rows' medians recomputed by under_cubic.py (r40 T 1 160, L 126; r150 588, 587; c725 240, 240; bytes r40 1.078/1.001, r150 1.074/1.000, c725 1.000/1.072); "never slower" scoped to the six gesture cells in §5, §6, the owner's prose and the Result; the second change after the predictions is 9ed444c56's run.mjs line, as named.
m1–m4 closed: BURST c725 stop 30 L 867 (5 visits) vs T 640.5, 31 past the stop (losses.py); r40 SMALL L 601 frames in 6 of 12 visits; the model's 64 kB named; "at a fitted 8 MB" leads the c725 clause. Nothing else changed (the evidence file and the line doc only).
Minors for the gathering row: docs/lines/transport.md 12 332 bytes, over the gate's 12 288 (was 12 224), and its Owed line now "the owner"; the owner's prose "every gesture test" against §2's 17 of 18.
Gate not run (docs only; the WASM build missing here); comment budget ok; no CI run on b2dc42c54. The branch was not edited; its line doc is the author's.
Fixtures: as the page's §6 (dbts_b1 padded and 600 small frames, three simulated links, cubic-restart, no loss, no phone; the model one visit a cell, send window fitted).
For the owner: the fix does what the review asked and no more; every added number matches the saved data. The design's "never slower than today" now covers only the six gesture tests; on the many-small-images test the simulation does not match today, so that win is not yet shown to survive the design. Two small leftovers (a notes file 44 bytes over its limit, one "every" that should be "17 of 18") change no conclusion.
