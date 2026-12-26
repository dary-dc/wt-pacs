state: done
started: 2026-12-26 16:24 UTC
heartbeat: 2026-12-26 16:28 UTC
by: Mj7ueJ7o
outputs: docs/queue/MOVE-AT-WIFI-BACK-NEW-ADDRESS-REVIEW/findings.md; ready to merge: claude/reconnect-move-by-case, 046bc96df (PR 968)

## Resume

2026-12-26 16:25 UTC: 16:35 UTC: read 046bc96df; protocol b276fa45c before run 51972160170 (7ece10d9b, 16:01:51); control recomputed (-214.6, 7/8 shorter), new address recomputed (-158.6/-109.2, 4 shorter 4 within); server log 10.1.0.2 x8, 10.9.1.1 x8; next: quinn branch check, trace table, tests mutated, findings
2026-12-26 16:24 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/reconnect-move-by-case, 046bc96df (PR 968, into claude/reconnect-keeps-dead-wifi; not merged).
Blind review of move-after-an-outage.md §4/§4.1: protocol pushed at b276fa45c (16:01:25) before run 51972160170 on 7ece10d9b (16:01:51); §4 unchanged after.
Server log: 8 moves from 10.1.0.2 (new address, PathData::new) and 8 from 10.9.1.1 (masqueraded, from_previous), checked against the patched quinn-proto rebuilt here.
Control read first: 7 of 8 pairs at -0.1 s or less, lower median -0.215 s: shorter, the rig stands. New address: 4 shorter, 4 within, lower median -0.159 (midpoint -0.109): not decided; every number recomputed from the rows.
The rule is applied as written: neither registered outcome holds, and the page says so. Tests pass; two mutants of after_move each fail.
Minors (no fix row): m1 the switch's phase drawn per try, not per round, and the three pairs against the move are the three where the reconnect switched earliest (2-19 ms); m2 the medians of the two cells are not interleaved; m3 848 should be 847 kB; m4 emulated.py's new knobs untested; m5 a pre-existing queue row name in reconnect-after-a-loss.md §9.
Fixtures as the page: one GitHub ubuntu-24.04 runner, namespaces at 20 Mbit/s, 8 rounds an address; no phone's time.
For the owner, in plain words: the measurement was done as promised, its numbers add up, and the server really saw a new address. Moving is still a little ahead (about 0.1 to 0.16 s) but not clearly; part of the unevenness is how the test picked its switch moments, so if you want a rerun, it should give both arms the same moment in each round. Reconnect first stands.
Owner decision (optional): a rerun with the switch moment drawn once per round.
