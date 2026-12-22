state: done
started: 2026-12-22 18:46 UTC
heartbeat: 2026-12-22 19:38 UTC
by: BLyPY8qU
outputs: claude/keep-ahead-depth aff8798f5, PR 656; claude/work-ledger 6a36af58a (rows appended)

## Resume

2026-12-22 19:36 UTC: §9.1 results pushed at aff8798f5: K2O fails by median on JUMP (+97, floor 76), fast mode +17; Z stands. Next: gate, PR 656 body, re-run row, done
2026-12-22 19:22 UTC: run at 75/128 visits 19:22 UTC, 14 void; rows pushed as they land. Next: summary, §9 results, verdict
2026-12-22 19:12 UTC: run at 37/128 visits 19:12 UTC, 7 void by the relay's self-timing; ends about 19:40. Next: summary, §9 results, verdict
2026-12-22 19:02 UTC: counted run started 19:02 UTC (rounds 21-28, 128 visits, rows/one-way.jsonl, local job in this session); smoke 4/16 void. Next: summary, §9 results, verdict
2026-12-22 18:51 UTC: §9 pre-registered at 9a7fffc2a (pushed 18:51); next: series built, smoke round 0, then rounds 21-28 into rows/one-way.jsonl
2026-12-22 18:49 UTC: page corrected (B1 §3, m1, m2, m3, n1) at a64c7dd95; building demo-series dbts_b1 and the one-way arm. Next: §9 pre-registered, then the run
2026-12-22 18:46 UTC: claimed. Next: the brief.

## Result

Done 12-22 on `claude/keep-ahead-depth` `aff8798f5` (PR 656 updated, draft, not merged). (1) The page corrected in place: B1 (§3's one-way cull: on JUMP the reader is still), m1 (the jump's fast-mode cost is the relay's standing queue, 170 packets, 102 ms at 20 Mbit/s, scoped as the link's, not K's), m2 (§7.1's fast-mode medians as medians, 900 ms split named), m3 (pooled Fisher p 0.045 with K2C, 0.027 without), n1 (§4's amendment "pushed as round 1 began").
(2) The one-way K (K2O, `one-way-arm.patch` on the cap tree), §9 pushed at `9a7fffc2a` before its first counted visit; arms N, N2, K2C, K2O; cells SCROLL, SIL17, JUMP, new JUMPMOVE; Williams order, rounds 21-28, 128 visits, 114 kept (14 void by the relay's self-timing).
Measured: K2O removes 723 ms (SCROLL) and 966 ms (SIL17); in the jump's fast mode it is N's (+17 ms JUMP, +23 ms JUMPMOVE, 2 visits each); by §1's median it fails JUMP, +97 ms over a 76 ms floor, by one more slow jump than N (5 of 7 against 4 of 7). Outcome Z stands, provisional; design.md's line unchanged. Every slow jump of the run (and of §7.1) came with the relay's queue overflowing: a lead for JUMP-SLOW-MODE.
Action: KEEP-AHEAD-ONE-WAY-RERUN and its review appended (§9 again on the slow mode's fix).
Fixtures: `dbts_b1-q8-g8` rebuilt here (total within 0.01 % of §6's), 20 Mbit/s, 40 ms, 170-packet queue, 4-vCPU container, headless Chromium, software decode; no phone. Gate: `--quick` stops at the WASM client prerequisite (not built here); comment budget ok; no CI run on this branch.
In plain words: a setting that downloads ahead only once the reader moves two frames the same way smooths scrolling and drops as much as the others and is as quick as today's on a quick far jump, but lost the pre-written rule by one slow jump in seven; it gets one more try once the slow jump is fixed.
