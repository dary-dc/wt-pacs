state: done
started: 2026-12-06T00:07Z
heartbeat: 2026-12-06 00:08 UTC
by: 4rMweecf
outputs: claude/revisit-cost c501435a0 (summary.mjs, the review's re-run rows copied beside the run's), 363543985 (revisit-cost.md, docs/design/client.md section 4, docs/lines/client.md); not merged
## Resume

Done 2026-12-06 00:08 UTC. Nothing to resume. REVISIT-COST-FIX-REVIEW is next.

## Result

1. B1: `lab/revisit-cost/summary.mjs` reports cell S by its **stalls**, the steps whose frame was not decoded before the step (the rows' `decodedBefore`, recorded from the first row): count, p50 and p90, time stalled a pass, per G and arm. The 50 ms count stays, labelled as paint on that host (`SLOW_MS`). Summaries regenerated: `rows/summary-2026-12-05.txt`, `rows/review-rerun-summary-2026-12-05.txt` (the review's 9 rows copied to `rows/review-rerun-g8-S-2026-12-05.jsonl`).
2. The figures (*measured*, re-derived from the rows by the new summary, matching the review's): G = 1 cache 0 stalls a pass, wire 26 (p50 320, p90 447 ms; 8.4 s a pass); G = 8 cache 3 (85, 141 ms; 0.3 s), AA 4 (94, 132; 0.3 s), wire 4 (2686, 3179; 10.3 s). Re-run, second host: cache 0.1-0.3 s, AA 0.1-0.2 s, wire 8.4-10.1 s a pass.
3. `revisit-cost.md` §2: the scroll's table rewritten by stalls, the re-run beside it, the 50 ms count explained as paint (166 of 227 cache and 74 of 158 wire slow steps at G = 8 on frames already decoded; 86 of 86 at G = 1 cache). T5 now **refuted for a fast scroll back**: the read is not the lever, keeping the frames is. The premise rewritten (frames kept first, then group length, refill burst, window). Deviation (5) records the measure changed after the review, no row changed.
4. M1: 852 MB is 3.2 times 256 MiB (268.4 MB). M2: the six excluded G = 1 pilot rows' counts (4, 4, 4, 3, 13, 4) in deviation (2). M3: §1's table says `memory` runs in M only. M4: `docs/design/client.md` §4 is the line moved (the cache's home); `docs/client/design.md` left as it is. The row name removed from the moved line and the evidence's opening (CLAUDE.md §Names).
5. Gate: not run whole. `scripts/gate.sh --quick --no-browser` stops at its prerequisites on this container (the WASM client is not built: `client/transport/wasm/pkg/transport_wasm_bg.wasm` missing); the change is a lab summary script and docs, no product file; `scripts/comment_budget.sh` ok. No new run (the brief: none needed).
6. Fixtures and limits, unchanged: two 4-vCPU cloud hosts, headless Chromium, software AV1 decode and GPU, CPU-bound during a refill; `dbts_b1` at Q 8, G = 1 and 8, 50 frames; one relay form (`LTE`), no radio. Nothing claimed for a phone.
7. No owner decision.

**For the owner, in plain words.** The first write-up of the scroll test counted every step that took more than 50 ms, and on a busy cloud machine most of those were frames already decoded that just took a moment to draw. Counting instead only the steps where the viewer had no decoded frame yet and had to wait for one gives the true picture. When you scroll back fast over frames kept on the device, you almost never wait: nothing at all with single-frame groups, and three short pauses of under a tenth of a second each with groups of eight. When the same frames must come from the server again over a mobile-like link, the scroll freezes: with single frames, more than half the steps arrive late, about eight seconds of waiting in all; with groups of eight, four freezes of nearly three seconds each, about ten seconds in all. A second machine gave the same. So the device's storage speed does not matter (reading a frame is a few milliseconds), but keeping the frames on the device matters a lot for scrolling back. These are cloud numbers; a phone has not been measured.
