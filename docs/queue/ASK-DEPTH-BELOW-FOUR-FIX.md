state: done
started: 2026-12-25 08:02 UTC
heartbeat: 2026-12-25 08:47 UTC
by: QLADxXVS
outputs: claude/ask-depth-below-four 72c082e7f (PR 874, closed by the rule), rig claude/ask-depth-below-four-metrics 5cd51786c

## Resume

2026-12-25 08:39 UTC: rows in part pushed (rig); run continues
2026-12-25 08:29 UTC: rows in part pushed (rig); run continues
2026-12-25 08:19 UTC: rows in part pushed to the rig; m1 m2 at claude/ask-depth-below-four 65d60f13e; run continues (same command, FIRST= next missing round)
2026-12-25 08:05 UTC: pre-registered at claude/ask-depth-below-four f29899896 (rig 8b82f3c20); running rounds 4-11: cd repo on claude/ask-depth-below-four-metrics; BASE=$PWD DIR=/tmp/claude-0/wm RUNS=8 FIRST=4 ARMS=F4,F2 LINKS=r150 CELLS=SCROLL-JUMP,SCROLL OUT=lab/want-message/rows/ask-floor-rerun.jsonl node lab/want-message/run.mjs; resume with FIRST= the next round missing; then interval.py on ask-floor.jsonl + ask-floor-rerun.jsonl; then m1 test, m2 page line
2026-12-25 08:02 UTC: claimed. Next: the brief.

## Result

Not settled: the floor stays 4. Pre-registered at `f29899896` (rig `8b82f3c20`, `interval.py`) before the first new row (08:05:09Z); 32 new r150 visits, rounds 4–11, F4 and F2 interleaved, none failed or VOID, rows `ask-floor-rerun.jsonl` at `5cd51786c`, pooled with the 4 counted rounds.
Measured, 12 rounds, F2/F4 with its resampled 95 % interval (20 000 draws, seed 1): SCROLL-JUMP 0.861 (0.742–0.936, bar 0.90), SCROLL 1.079 (1.075–1.102, bound 1.10): neither settled, so by the rule `ASK_FLOOR` removed (downloader and tests PR 839's again) and PR 874 closed, the reason on the page (`72c082e7f`).
The earlier "floor is 2" corrected in place on the page; ARCHITECTURE's and the ADR's lines say a floor of 2 is not settled; WANTED-LIST-IN-PRODUCT's Result corrected again on the ledger (`3b7b342a4`).
m1: a 15 ms trip / 400 ms frames test held the floor at 2; floors 1 and 4 each failed it (`65d60f13e`), removed with the floor. m2: the page says the floor applied after 4 gaps, not 8, and why.
Fixtures and limits: 16×16 stand-in frames at 2.08–2.20 MB, r150 at 20 Mbit/s, 170-packet queue, no loss, the relay overrunning on r150 for every arm; headless Chromium, two 4-core containers; times between arms only. The m1 test ran on the same cores during round 4's SCROLL pair: without round 4 the verdict is the same.
Gate: stops at its prerequisites here (no transport WASM build; not installed, by the procedure); comment budget ok, line docs within size, `downloader.test.mjs` green. CI did not run (PR 874 closed, draft into `claude/ask-depth-by-link`).
For the owner: we tested once more whether asking the server for two large images at a time, instead of four, makes a jump after scrolling faster on a slow link. With three times the runs, the gain was too uneven to trust (some runs it helped by a third, some not at all), while scrolling through the whole series got about 8 % slower. So the product keeps asking four at a time on large images; nothing changes, and the trial that suggested a halved wait is not carried into the product.
