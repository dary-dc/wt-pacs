state: done
started: 2026-12-01 13:05 UTC
heartbeat: 2026-12-01 13:12 UTC
by: KyGMfwYG
outputs: claude/cache-design-1130 at c1d5a876 (cache-plan.md §11.14 Re-review; §11 header; docs/lines/client.md); no
  PR; no fix rows appended (no blocker)
## Resume
Done. Next: CACHE-BUILD-MINIMAL (not before 12-01 12:00; its need "no blocker open" is met) builds §11.6 with §11.14's
C1-C4. Open for the next coordinator: M1 (docs/queue/CACHE-DESIGN-1130.md heartbeat 18:25 -> 17:37, values in
§11.13 *How each closed*); the owner's answers to §11.11 questions 3-5 (none by 2026-12-01 13:12 UTC).
## Result
No blocker (cache-plan.md §11.14), read from code at claude/eval-release 1fdb51eb (still its tip); nothing run.
B1 closed (view frames kept on true or unchecked, stored bytes' XXH3; provisional). B3 closed. B2 closed in the
mechanism: every wire record is made in addToFill, serveWant, askFor or again(), all four routed through the cache.
M2, M3 closed. M1 open: neither the fix nor this row may push that status file.
Majors, taken by the build as part of §11.6: C1 tests 12 and 2 name mutants they cannot kill (two tests added, 15);
C2 a kept head read at fill priority waits behind a decode-bound fill (N3): reads take the wire's priority;
C3 the two-PR fallback collides on the option name cache (decoder.js opens the old writer): one PR removes all
three writers, CACHE-WRITE-CELLS measures on its own rig; C4 provisional marks missing at tests 4, 10, 13, item 5,
cache.js and §11.10. Eight minors (R7 does not hold with no link; the copy's map; stale ~250; others).
Fixtures: none run; §9's cloud rows, one phone, CDD floors.
The design is ready to build, with §11.14's C1-C4 applied; the owner's three answers change only the provisional places.
For the owner: the fix does what the review asked: the demo's AV1 slices are now kept, and every road to the server
asks the cache first. What remains is small: two tests that would not catch their bug, a revisited slice that must
jump the decode queue as today, and removing the old cache in the same change so the two never meet.
