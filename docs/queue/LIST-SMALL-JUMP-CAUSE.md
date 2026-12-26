state: started
started: 2026-12-26 18:32 UTC
heartbeat: 2026-12-26 19:36 UTC
by: sfuDRVx3
outputs: claude/list-small-jump f256c7a9d

## Resume

2026-12-26 19:36 UTC: 5e6646a08: r40 done (LR/LR-before 0.54, LR/B 0.92); r150 rounds 6-11 running in background into rows/small-jump-repair.jsonl. Next: §3 results, line doc, gate, draft PR into claude/list-bounded.
2026-12-26 19:28 UTC: 03eded9a5: §3 run r150 6 rounds in (LR/LR-before 0.85, interval straddles), r40 running, then r150 FIRST=6 RUNS=6 queued in background (rows/small-jump-repair.jsonl). Next: §3 results, doc corrections, gate, PR.
2026-12-26 19:13 UTC: §3 run in progress (rows/small-jump-repair.jsonl, background, r150 then r40). First visit: repaired LR's head sent 16 ms after begin, top rank, wait 821 vs LR-before 1394. Next: finish run, §3 results, correct list-with-a-bound §9 + protocol-metrics line + transport line, PR into claude/list-bounded.
2026-12-26 19:07 UTC: f256c7a9d: §2 results pushed (rank + loss recovery); place-rank repair committed. Next: build, then §3 run: BEFORE_BIN=<pre-fix binary at 76acc8122> ARMS=LR-before,LR,A4 r150 and LR-before,LR,B r40, 6 rounds, taskset -c 0-2, into rows/small-jump-repair.jsonl.
2026-12-26 18:47 UTC: 76acc8122 stamps; counted r150 run 6/24 visits in: A4's frame leaves quinn in 10 ms then waits ~630 ms in loss recovery (relay tail-drop bursts under bbr-bound); LR's waits ~800 ms in quinn (raise-order rank). Uncommitted: place-rank repair in lab_levers.rs + LR-before arm in run.mjs. Next: after run ends, build, test, mutate, run LR-before/LR/A4 r150 + LR-before/LR/B r40.
2026-12-26 18:40 UTC: 76acc8122: stamps built; counted run r150 SMALL A4,B,LR 8 rounds running into lab/want-message/rows/small-jump-stamps.jsonl (cmd: BASE=$PWD DIR=<sm fixture> RUNS=8 ARMS=A4,B,LR CELLS=SMALL LINKS=r150 QUEUED=1 taskset -c 0-2 node lab/want-message/run.mjs). Next: lab/want-message/jump_line.py, §3 results.
2026-12-26 18:37 UTC: 15b75448a: §1 theory line + §2 protocol pushed. Next: server stamps (link.rs: opened/written/sent once/acked, lab-levers debug), run.mjs parse, then RUNS=8 ARMS=A4,B,LR CELLS=SMALL LINKS=r150 QUEUED=1 under taskset -c 0-2.
2026-12-26 18:32 UTC: Branch claude/list-small-jump at aedff3378 pushed. Next: step 1, the time line for the jumped frame (theory) in docs/design/evidence/list-small-jump.md.
2026-12-26 18:32 UTC: claimed. Next: the brief.

## Result
