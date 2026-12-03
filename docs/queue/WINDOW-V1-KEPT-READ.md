state: started
started: 2026-12-03 00:06 UTC
heartbeat: 2026-12-03 00:48 UTC
by: Qhb6Aw6J
outputs: (pending) docs/queue/WINDOW-V1-KEPT-READ.md and docs/queue/WINDOW-V1-KEPT-READ/ on claude/work-ledger
## Resume
Done (pushed): claim; `stamps.patch` (lab-only, on claude/eval-release 8233112a7; adds `?cachemem=1` and `?headfirst=1`);
`kept-read.mjs` (arms P, AA, V, M, H; J2); `stages.py`. Built in /home/user/er (tools, cargo, both clients, dev cert),
fixtures in /home/user/series (dbts_c1 70.7 MB exact, -q8-g8-cut 6.24 MB; dbts_b1 107.4 MB, -q8-g8 23.2 MB).
Smoke (1 round, c1 LTE): P 268, V 395, M 335 ms; the OPFS read ~9 ms; the jumped group's decodes 60 ms a frame in P,
135 in V, with two other groups decoding beside it (all window frames ready at once).
Running: /tmp/claude-0/kr/run.sh -> /home/user/rows-c1-lte.jsonl then rows-b1-lte.jsonl (9 rounds, 5 arms each).
If lost: rerun that script after the setup above; then `python3 stages.py rows.jsonl`, write answer.md.
