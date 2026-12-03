state: done
started: 2026-12-03 00:47 UTC
heartbeat: 2026-12-03 01:04 UTC
by: eVF66di4
outputs: claude/eval-release 9a55bca81 (merge of PR 474, --no-ff, plus the line doc); PR 474 body §Re-review 2;
docs/queue/FIT-SWITCH-FIX-2-REVIEW/ (findings.md, mutants.py, gate.log); PREVIEW-RUN's status set back to due
## Resume
Done. Nothing more is owed by this row.
## Result
1. B1 closed: FIX-REVIEW's three race cases pass at 761565c8a (they failed at 18b9189f2); controller tests 58/58.
2. Six mutants of the fix, each caught (*measured*; `mutants.py`).
3. Nothing else changed: the diff is controller.js, its tests, three README lines and the line doc; the default
   delivery's path is untouched (*derived* from the diff: with no level, both new branches are false).
4. Full gate on the merged tree (eval-release 8233112a7 is the branch's ancestor): GATE OK in 698 s, EXIT 0; skips
   by name in gate.log.
5. Merged `--no-ff` into `claude/eval-release` (PR 474 shows merged); `view` stays the default. PREVIEW-RUN's status
   set back to due; its table mark **held** is the coordinator's to lift.
6. Fixtures and limits: unit rigs of 4 and 10 frames at budget 2; the gate's 24-frame level check, headless Chromium,
   SwiftShader, one 4-core container. No `dbts_b1` browser run of the race, no phone, no real link.

For the owner: the resolution preview (`?delivery=level`) shows a small version of each slice, then the full slice.
The earlier fix made sure a small version arriving after its full slice is thrown away instead of stored, so it can
no longer push another full slice out of memory. This review re-ran the three failing cases (now passing), broke the
fix six ways on purpose (each break caught by a test), confirmed nothing outside that fix changed and that the
default view delivery's code path is untouched, and ran the full gate green. The switch is now in the release; the
AV1 view stays what a visitor gets unless the URL asks for `exact` or `level`.

Owner decisions: none.
