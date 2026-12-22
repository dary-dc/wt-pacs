state: done
started: 2026-12-22 19:59 UTC
heartbeat: 2026-12-22 20:49 UTC
by: mRwDBWQH
outputs: claude/keep-ahead-depth eb3780dff, PR 656

## Resume

2026-12-22 20:49 UTC: Results pushed eb3780dff: K2O passes (SCROLL −800, JUMP −0, JUMPMOVE −2, no slow mode), outcome K proposed scoped to cubic-restart. Next: gate checks, PR 656 body, done.
2026-12-22 20:36 UTC: Counted run in progress, 83 of 128 rows pushed at 0f6460418. Next: summary.py, §9.2 results, verdict
2026-12-22 20:26 UTC: Counted run in progress, 39 of 128 rows pushed at c824a8386. Next: summary.py, §9.2 results, verdict
2026-12-22 20:16 UTC: Smoke pushed 55bbf9c96 (16 visits, no void). Counted rounds 31-38 started 20:16 (~35 min), rows lab/keep-ahead-depth/rows/one-way-rerun.jsonl pushed as they land; if lost, rerun from FIRST=<next round> per README §9.2, rows appended. Next: summary.py, §9.2 results, verdict, PR 656 body.
2026-12-22 20:12 UTC: §9.2 pushed 42e39aa23 (STOP-KEEP-REACH: DROP → K arms carry no stop, no-stop-arm.patch; cubic-restart everywhere); corrections 80502239c. Running smoke round 30 then counted 31-38 per lab/keep-ahead-depth/README.md §9.2 (rows/one-way-rerun.jsonl; if lost, rerun FIRST=<next round>, rows appended). Trees /tmp/kad/{stop,cap,oneway} = README + no-stop-arm.patch on cap, oneway.
2026-12-22 20:02 UTC: 2026-12-22 20:02 UTC: rig takes CONGESTION= (pushed 9ad1fe0a3); building series-server + demo-series dbts_b1, trees /tmp/kad/{stop,cap,oneway}; JUMP-SLOW-MODE's fix = --congestion cubic-restart under every arm. Waiting on STOP-KEEP-REACH's verdict for which stop K2C/K2O carry. Next: §9.2 page + corrections, smoke round 0, counted rounds 31-38.
2026-12-22 19:59 UTC: claimed. Next: the brief.

## Result

Done 12-22. `claude/keep-ahead-depth` `eb3780dff`, draft PR 656 (body updated, not merged). §9.2 pushed at `42e39aa23` (20:12:07) before the first counted visit (20:16:18); corrections for the fix review's m1, n1, n2 in §7.1, §9.1 at `80502239c`.
Run as §9 with two changes the brief named: every server `--congestion cubic-restart` (JUMP-SLOW-MODE's fix, as its review left it) and no stop in K2C, K2O (`no-stop-arm.patch`; STOP-KEEP-REACH ended in DROP by its rule).
Rows (M): 128 visits, rounds 31-38, all kept, `lab/keep-ahead-depth/rows/one-way-rerun.jsonl`. Slow mode gone: 0 of 64 jumps at 900 ms or more; no session overflowed the relay by 1 000 datagrams.
Medians vs N: K2O SCROLL −800 ms, SIL17 −75, JUMP −0, JUMPMOVE −2 (floor 30); K2C SCROLL −1 026, JUMP +78, JUMPMOVE +80.
By §1's rule: outcome K for K2O, proposed with its MB (0 where the series is seen, 0 on the still jump, +3.7 MB on a jump mid-move); K2C fails on its standing queue. `design.md`'s line moved, scoped to cubic-restart.
Predictions: JUMPMOVE (K2O as late as K2C) and SIL17 (100 ms gain) refuted; why K2O's mid-move jump meets no queue is theory only.
Fixtures: `dbts_b1-q8-g8`, 20 Mbit/s, 40 ms, 170-packet queue, no loss; 4-vCPU container, headless Chromium, software decode; no phone.
Gate --quick stops at the WASM prerequisite (log in docs/queue/KEEP-AHEAD-ONE-WAY-RERUN/gate.log); budget, links (base's 3), personal paths ok by hand; no product code changed.
In plain words: once the server uses its earlier sending pace, the "download ahead only while the reader scrolls one way" setting saves 0.8 s on a scroll and makes no far jump slower, so it now meets the rule written before the test.
Owner: T1 (switch the server to cubic-restart) and, if so, whether the one-way 2 s keep becomes the default preset.
