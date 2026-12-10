state: done
started: 2026-12-10 18:59 UTC
heartbeat: 2026-12-10 19:01 UTC
by: 7bg774aK
outputs: claude/ranked-deep-cause eba62b178 (docs/adr/stream-shape.md §Why ranked streams cost behind a deep queue, docs/lines/release.md); no PR (none asked); nothing re-run, rows unchanged
## Resume
2026-12-10 19:01 UTC: done. Nothing to resume.
19:05 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; HOST-OUTAGE running (heartbeat 18:58); the rows above have needs unmet; this row is the first due).

## Result
1. **B1 closed**, in place with dated corrections, the old text kept: the ADR's "every frame written ahead crosses" now
   says it holds under Cubic (P, AA, A, AW: delivered / written 1.019 in all 80 visits, *measured*) and not under
   `bbr`; a new table §AB, what crossed: delivered / written **0.686 [0.649-0.964] J1, 0.797 [0.716-0.943] J3**;
   written but not delivered 3.75 MB J1, 3.04 MB J3 (median); of the 16 frames begun about 8 (J1) and 9 (J3) frames'
   bytes crossed (*derived*: re-computed here from `rows-1210.jsonl` with my own script, equal to the review's ratios).
   AB's lever line corrected: the stale frames mostly stay out of the fill, not "cost their own link time". The
   controller dependence labelled *theory*; a sentence that nothing shows a stream reset would remove A's cost.
   The verdict on A against P (98 %) kept, with a note that it is read where every written byte crossed.
2. **m1**: "written ahead" defined as writes begun (logged before `write_all_chunks`), the bound column labelled
   *theory*, with P's 14 frames (6.45 MB) above a 6 MiB credit.
3. **m2**: (d) said to be read against its rule's spirit, AW falling below P because it begins 5 frames fewer.
4. **m3**: (e) "not read" rather than "not needed"; the void handling said to be decided after round 0 (7 of 10 void),
   timings only.
5. `docs/lines/release.md`: the RANKED-DEEP-CAUSE entry's "all sent, wanted or not" corrected the same way; its
   Last-verified line names this row. `scripts/check_links.py`: 0 unresolved. Docs only, no code; gate not run.
6. Fixtures and limits, unchanged: one DBT volume (`dbts_b1-q8-g8`, `dbts_b1`), DEEP18 only on the userspace relay,
   one 4-vCPU container, headless Chromium, 42 of 100 visits voided for timing (bytes from all 100); nothing re-run.
7. **For the owner, in plain prose.** The finding about one stream per frame stands: after a jump, two extra frames
   that the old position wanted are already started and, with the default congestion control, they really cross the
   link, which is almost all of the extra bytes. What changes is the general rule the first write-up drew from it.
   With `bbr`, the server starts the same frames but only about half of their bytes leave before the visit ends,
   because the frames the jump asked for overtake them. So a frame "started" is not a frame "sent": how much of it
   crosses depends on how far the sender had already pushed it into the network, which is our theory and was not
   counted. Nothing to decide.
