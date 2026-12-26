state: done
started: 2026-12-26 11:20 UTC
heartbeat: 2026-12-26 11:43 UTC
by: VdwG9NBM
outputs: claude/under-page-phone-kit abc82e0b8, PR 961

## Resume

2026-12-26 11:24 UTC: 2026-12-26 12:00 UTC: §The phone amended at 840acb4ea (pushed before any counted row); CI run 51940657295 at 4201d0ad8 running. Next: read its rehearsal artifact (presents a page step), then B2 (b) or (a).
2026-12-26 11:23 UTC: 2026-12-26 11:55 UTC: pushed 4201d0ad8 on claude/under-page-phone-kit (B1-B3, M1, m1, m2 in code, phone_test.py, 8 mutants killed); CI paint-under-page-android running. Next: §The phone amended; read the rehearsal: if the page presents once a step, the one-present rule (B2 b), else (a) stands.
2026-12-26 11:20 UTC: 2026-12-26 11:25 UTC: claimed; working on claude/under-page-phone-kit cbda7ffd8 (PR 961) from the review's findings. Next: B1 kit.sh, B2 under.js timed visit writes nothing hidden, B3 period in the swipe, M1 part rule; then CI rehearsal from an empty folder.
2026-12-26 11:20 UTC: claimed. Next: the brief.

## Result

Done, on `claude/under-page-phone-kit` `abc82e0b8` (draft PR 961 into `claude/paint-under-page-android`, body updated); §The phone amended at `840acb4ea`, before any counted row.
* B1 closed: `phone.py` in the kit, every file checked against `SHA256SUMS`; `python3 -I kit/phone.py kit out <part>` rehearsed from an empty folder holding only the kit (CI 51940657295, `ls -A` listed `kit` alone).
* B2: a timed visit writes neither the hidden slider nor the number; the page's window still presented twice in 7 of 94 steps (*measured*, emulator), so (b) does not hold: the step is read to its first and its last present, P or Q only where both agree; the two-present rule stays.
* B3 closed: the period read in the swipe (16.67 ms in every visit) and used for the verdict; the phone's refresh settings in the first row; the S23's setting named in the commands.
* M1 closed (`table()` by part, parts left out named); m1 (15 min: no visit started past it, waits cut there), m2 (nearest-rank p90). `phone_test.py`, 7 claims, 8 mutants each killed; trial's `opaque`, `drop` still killed.
* Rehearsal (emulator, x86_64, fixed 60 Hz, `dbts_a1`, one part, not counted, no phone time): app 95, page 94 of 96 steps; 3 void steps, each a visit's first counted move after the slop move gave 6 slices (the void rule takes it; it moves no step's time).
* Not run here: `scripts/gate.sh` stopped at its prerequisites (no WASM client in the container; log `docs/queue/UNDER-PAGE-PHONE-KIT-FIX/gate.log`); comment budget, links (5 unresolved, all predating this) and line-doc size run by hand. Merged in a scratch tree onto the target: `docs/lines/release.md` 12 676 bytes is over 12 288 on the target already (minor, not this row's doc).
For the owner, in plain words: the phone kit is fixed and rehearsed again. The download now carries the script, so an empty folder, adb and Python are all you need. The page's drawing still sometimes reaches the screen in two updates, and we could not tell which one carries the picture, so the result is now computed both ways and only called when both agree. The screen's refresh rate is now read while the finger is moving, not after it lifts. Next is the blind review of this fix; then your three 15-minute parts on the S23.
