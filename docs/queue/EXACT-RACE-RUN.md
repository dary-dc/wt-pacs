state: started
started: 2026-12-06 03:11 UTC
heartbeat: 2026-12-06 03:21 UTC
by: YpsAfDFB
outputs: claude/exact-race-run 78f36efff (pre-registration); rows landing in lab/exact-race/rows/race-*-1206.*
## Resume

Pre-registered at 78f36efff. Running since 03:25 UTC: the cells in the README's order (§The race), 10 rounds, arms
base,pauseIw,Cpause, --after 6000; each cell's rows and summary committed and pushed as it ends
(lab/exact-race/rows/race-<cell>-1206.{jsonl,summary.md}); a 1-round base check at 103 Mbit/s before cell 4.
A resume: build the container as EXACT-RACE-C's Resume lists (plus scripts/demo-series.sh OUT dbts_b1 and
lab/exact-race/build.sh), then rerun only the cells with no summary on the branch, the same command per cell:
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,pauseIw,Cpause --rounds 10 --after 6000 --link "<cell>" --out <rows>
Then: each stage against race_floors.py's floors, the rule, the verdict (reading B, provisional), plain words, docs/lines/client.md.
