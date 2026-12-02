state: done
started: 2026-12-02 23:26 UTC
heartbeat: 2026-12-02 23:55 UTC
by: YDKAZ6hH
outputs: claude/fit-switch 0daa8d802, 1aac83a1f, c50a881d0, 761565c8a (PR 474, body §Fix 2); docs/queue/FIT-SWITCH-FIX-2/gate.log
## Resume

Done. Nothing more is owed by this row. FIT-SWITCH-FIX-2-REVIEW is due (latest 12-03 04:00); it diffs from 18b9189f2.

## Result

1. B1 fixed on `claude/fit-switch` as proposed: `Controller.take` decides before `store.put`. A level picture whose
   whole is held is counted, acked and not stored. A whole lets its own level picture go before it is stored.
   `#arrived`'s drops are gone. A step under a level series settles on whichever part lands first.
2. Tests: the review's three race cases, one for the step, and one assertion that a skipped picture is counted.
   Five mutants, each caught (*measured*).
3. The first full gate caught what the unit tests missed: the page's level check, because skipped late pictures went
   uncounted. Fixed (`#count`) and green.
4. m2 and m3 are a line each in client/README.md §Deliveries; m1 is unchanged (already a limit).
5. Default delivery: the diff does not reach it (`#level` 0 makes both new branches false; *derived*), so it was not timed.
6. Full gate on 761565c8a: EXIT 0, the decoders rebuilt to the committed bytes. Skips by name are in gate.log (ingest
   venv, stacks end to end, Firefox, nginx).
7. Fixtures and limits: unit tests plus the gate's 24-frame level check, in headless Chromium with SwiftShader on a
   4-core container. No `dbts_b1` browser run of the race, no phone, no real link.

For the owner: the resolution preview shows a small version of each slice first, then the full slice. Two decoders
can finish out of order, so a small version sometimes arrived after its full slice. Storing it then pushed a
different full slice out of the phone's memory, and that slice stayed missing until you scrolled. The fix decides
before storing: a small version that comes too late is counted and thrown away, and is never stored. The default
`view` delivery never takes this path, so its speed is unchanged. The re-review (by 04:00 UTC) decides whether
`level` makes Thursday's release.

Owner decisions: none.
