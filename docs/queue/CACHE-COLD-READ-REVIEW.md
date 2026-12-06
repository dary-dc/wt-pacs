state: started
started: 2026-12-06 22:17 UTC
heartbeat: 2026-12-06 22:24 UTC
by: hoqg9YVQ
outputs: findings here
## Resume
Claimed. Reviewing claude/cache-cold-read at f8ae09797 (CACHE-COLD-READ, by y7wwtahF) whole: the sources, the levers, the cell's rows and verdict, the mutant, the phone's protocol.
Sources checked so far: groups.md 97.1/135.0 (O|G1|Q8), device-model R 57.1, design/client.md 127 MB/s, the arithmetic of 7.4. Next: an independent rerun on this host,
`git checkout origin/claude/cache-cold-read && node lab/opfs-cache/cold-read/run.mjs --rounds 8 --frames 48 --out /tmp/rerun && python3 lab/opfs-cache/cold-read/summary.py /tmp/rerun/rows.jsonl`,
then a lever-off mutant (direct.py's copy skipped: D must fall to P), then the quotes, then findings.
## Result
