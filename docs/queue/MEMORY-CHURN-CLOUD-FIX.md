state: started
started: 2026-12-03 15:46 UTC
heartbeat: 2026-12-03 15:51 UTC
by: KyRLcxuQ
outputs: claude/memory-churn c43a0a871 (B2), 60a6cd1b3 (m6), and the rig commit after it (B1 probe, m3, m4, m5); rows pending
## Resume
Pushed: B2 (ARCHITECTURE.md 89/112-113/453/970-975, client/README.md, docs/client/design.md, consumer.js refusal and its test),
m6 (sab -> pixels across the codec modules, decoder.js, tests and every lab/script caller; lab/av1/audit/c_arm.js reads
r.pixels ?? r.sab since it imports older tips), m4 (levers refuse pixels "transfer"; test, mutant killed), m5 (dated note), the rig:
memory-churn.mjs records firstPictureMs (the view worker's first `shown` on the page, from navigation; a load without it throws)
and balances the order (a series' arms together, rotated each round). Next: fixtures in /home/user/series by
`scripts/demo-series.sh /home/user/series dbts_b1 dbts_a1` (needs meson, the av1 venv, cargo build -p series-server -p pack-series),
the mutant of the probe, then
`NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /home/user/series 8 s=dbts_b1-q8-g1:10:shared t=dbts_b1-q8-g1:10 as=dbts_a1-q8-g1-cut:10:shared at=dbts_a1-q8-g1-cut:10 >> lab/viewer/rows/memory-churn-fix-timing.jsonl`,
then section 7.2 rewritten, m1, m2, docs/lines/client.md.
