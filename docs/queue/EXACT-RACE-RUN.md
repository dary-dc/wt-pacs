state: started
started: 2026-12-06 03:11 UTC
heartbeat: 2026-12-06 03:13 UTC
by: YpsAfDFB
outputs: claude/exact-race-run 78f36efff (pre-registration: arms, floors, cells, rule, predictions)
## Resume

Pre-registered at 78f36efff (lab/exact-race/README.md §The race; race_floors.py; arm pauseIw in lab/exact-levers/run.mjs).
Next: build the container (EXACT-RACE-C's Resume lists it), then the cells in the README's order, 10 rounds each, arms
base,pauseIw,Cpause, --after 6000, rows to lab/exact-race/rows/race-<cell>-1206.jsonl, pushed per cell.
Command: node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,pauseIw,Cpause --rounds 10 --after 6000 \
  --link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20" --out lab/exact-race/rows/race-18m-46-20-1206.jsonl
