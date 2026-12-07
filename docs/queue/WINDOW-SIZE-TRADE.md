state: done
started: 2026-12-07 01:46 UTC
heartbeat: 2026-12-07 02:30 UTC
by: 5BsF2dcz
outputs: claude/window-size-trade fce672693 (from main ab2cc0fb0): docs/client/evidence/window-size.md (theory, protocol pre-registered at 944612ae9, results, phone cell, verdict); lab/window-size/run.mjs, summary.mjs, rows/cloud-2026-12-07.jsonl; docs/client/design.md §Open one line; docs/lines/client.md. No PR (none asked), nothing built, not merged.
## Result
1. The window's design page (docs/design/window.md) is on claude/window-v1, not main: the section is docs/client/evidence/window-size.md, to be linked when that page merges.
2. Sources (verbatim there): W3C Device Memory rounding; Chrome's 2026 limits, Android 2/4/8 (6 GB reads 4, 12 GB reads 8, derived), desktop up to 32; Firefox and Safari none; lmkd kills by the phone's pressure, no per-tab limit documented; round 2's two renderer kills on the S23 at 6.2-7.6 GB renderer RSS+swap (shared-buffer churn, not the store's frames).
3. Measured, one 4-vCPU cloud host, dbts_b1 q8 G 1/8/16, W 8/15/30/50 + A/A, 6 rounds, 90 rows, none void: a step back 10 is a paint (22-29 ms) when held, else 301-336 ms (G 1, one decode) and 451-503 ms (G 8, two). Held from W 30 at G 1 and 8; W 8 = W 15 within the A/A (0.098, 0.115). Scroll back at 10/s: no stall at G 1; G 8 0-3 stalls a pass (<=0.34 s) at W <= 15, none at W >= 30.
4. G 16 prediction refuted: held at every W, because at slice 35 the want is 18 frames (a short last group) under the store's 2G = 32; the middle of a long series is not measured.
5. Rule (theory, provisional): deviceMemory x 128 MiB, 256 MiB to 1 GiB, 256 MiB where unread. dbts_b1: 31 frames on 4/6 GB phones, the whole 50 at 1 GiB; a 145-plane volume holds 78 at 1 GiB.
6. Phone cell written (section 4), owed: run.mjs needs revisit-cost's CDP path.
Gate: not run (docs and lab only); comment budget ok. Fixtures and limits: one cloud host, software decode, no GPU, no link, one 50-slice volume, decode times not a phone's.
For the owner: the memory window buys one thing, the stretch behind you where going back is instant (about 25 ms); past it a slice is read from storage and decoded again, about 0.3 s per step on the test machine (0.5 s in groups of 8). Doubling today's 256 MB removed every wait we measured on the test volume; halving it changed nothing. Chrome reports a phone's memory roughly (2, 4 or 8 GB), so the proposal is 128 MB per reported GB, between 256 MB and 1 GB. Nothing is built; the phone's run decides it. Owner decision: none yet (the rule waits for its phone cell).
## Resume
Done. Next: WINDOW-SIZE-TRADE-REVIEW (another session).
