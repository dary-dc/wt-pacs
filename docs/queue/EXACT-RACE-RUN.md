state: started
started: 2026-12-06 03:11 UTC
heartbeat: 2026-12-06 03:46 UTC
by: YpsAfDFB
outputs: claude/exact-race-run: pre-registration 78f36efff, race.py e055cbf05, rows race-*-1206 landing
## Resume

Pre-registered at 78f36efff; race.py (the rule applied) at e055cbf05 before the rows. Cell 1 (18 Mbit/s 46 ms 20 ms) done
03:46, 120 rows, 0 failed: C at its best -50 % on both presses during, -5 % first at rest, equal second at rest.
Running: cell 2 onward (/tmp script, the README §The race order). A resume reruns only the cells with no summary on the
branch: node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,pauseIw,Cpause --rounds 10 --after 6000 --link "<cell>"
--out lab/exact-race/rows/race-<cell>-1206.jsonl; then summary.mjs and race.py per cell, the README's results and verdict.
