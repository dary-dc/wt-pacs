state: done
started: 2026-12-23 20:26 UTC
heartbeat: 2026-12-23 20:34 UTC
by: 5ZMXDH5x
outputs: findings: claude/work-ledger docs/queue/EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW/findings.md; reviewed claude/one-downloader-trial 914ea66f1 (PR 771), not merged

## Plan

Decides: whether J1-TRACE's cause, fix and rerun stand (`claude/one-downloader-trial` 914ea66f1, PR 771); not merged.
1. Order: §J1 traced (7a31593f0) pushed before the first counted row of `j1-1223.jsonl` (commit and row times).
2. Trace: from `trace-1223.jsonl`, recompute J1's first byte against the exact frame's last byte, E and PR, 6 visits each.
3. Cause: read wtransport's stream opening and quinn-proto's priority handling at the pinned versions.
4. Fix e13999f2f: the diff within the lab key and the brief; its tests run; the mutants redone, plus one of my own.
5. Rerun: recompute J1 E-PR, DEEP18 and LTE, by U:§5's rule from the rows; arms interleaved and seeded.
6. The page's claims inside its fixtures; nothing outside the brief changed; the simpler form looked for.
Ends with "ready to merge" wording withheld (not merged by the brief) or the fix rows appended.

## Resume

2026-12-23 20:34 UTC: findings pushed (docs/queue/EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW/findings.md): no blocker; M1, m1-m3. Next: done.
2026-12-23 20:29 UTC: rows recomputed (J1 DEEP18 -133 [-189,-85], LTE -67 [-106,-29] match; trace: 48's head 1.1-1.4 ms BEFORE the exact's last byte, opened +24..+27); cause read in patched quinn-proto/wtransport: holds; tests pass at 914ea66f1. Next: mutants in a scratch copy, then findings.
2026-12-23 20:26 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: `claude/one-downloader-trial`, `914ea66f1` (draft PR 771 into `claude/one-connection-trial`); not merged, by the brief.
* Order (read): §J1 traced pushed 20:15:26 UTC, first counted row 20:17:05.
* Rerun recomputed by `rule.py` from `j1-1223.jsonl` (derived): DEEP18 J1 E−PR −133 [−189, −85] n 11, LTE −67 [−106, −29] n 24, both pass, as the page says; 1 void, no error; the stop rule applied as written.
* Trace recomputed (derived, 12 rows): frame 48's first byte lands with the exact frame's last under E (+988 to +1 126 ms), at +126 to +178 ms under PR: the server's send order.
* Cause (read in the build's patched wtransport 0.7.2 and quinn-proto 0.11.19): the header is queued at priority 0 before `set_priority`; quinn re-reads a rank only on requeue. Right.
* Fix tests (measured here): server suites green both feature sets; the three stated mutants and one of mine killed; the timing test passed 1 in 8 on the trial's build (m2), the unit test catches it always.
* M1 (theory): each fill stream opened during the exact frame now sends its first packet ahead of it, not "a few bytes": the press could lengthen slightly; large room on the margins, no fix row (the owner's rerun option covers it).
* m1 trace wording, m3 the line-doc merge and design.md's dropped owed item: `docs/queue/EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW/findings.md`.
* Fixtures: one 4-vCPU container; rows read, nothing re-measured.
For the owner: the explanation holds up. The single-connection design's slow jump was a flaw in how the trial was built, and the fixed build's numbers recompute exactly from its raw data. One side effect is understated on the page: the fix lets each background image's first packet go ahead of the lossless one, so the lossless image could arrive slightly later than measured before the fix; the trial's margins leave plenty of room, but rerunning that reading on the fixed build, which the page already offers you, would settle it.
