state: started
started: 2026-12-06 07:41 UTC
heartbeat: 2026-12-06 07:42 UTC
by: CVw9T4UN
outputs: claude/exact-race-run 4f4c06f06 (the loss cells pre-registered, README §The loss cells)
## Resume

2026-12-06 07:42 UTC: pre-registration pushed (4f4c06f06). Building the rig (session-local, not pushed): venv, scripts/demo-series.sh OUT dbts_b1,
warm.py, cargo build series-server, lab/exact-race/build.sh. Next, cell 3 then cell 5:
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,pauseIw,Cpause --rounds 10 --after 6000 \
  --link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1" --out lab/exact-race/rows/race-18m-46-20-loss1-1206.jsonl
(the same with 103000 to race-103m-46-20-loss1-1206.jsonl); summary.mjs and race.py over them; push rows as they land.
