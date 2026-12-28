state: done
started: 2026-12-28 03:32 UTC
heartbeat: 2026-12-28 03:38 UTC
by: 8nBEeDM7
outputs: docs/queue/ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-REVIEW/findings.md on claude/work-ledger (52e468df4); fix rows appended; PR 1083 not merged

## Resume

2026-12-28 03:36 UTC: traces of run 52210837512 re-read (artifact 18018726616): frames.py reproduces all 12 frames.json; mutant (SurfaceView out) gives browser 0/0; finding: the timeline's per-layer end is the app's acquire fence, not the display's present (median 17-21 ms early). Next: branch tests + mutant, findings.md.
2026-12-28 03:32 UTC: claimed; reading a3b295fe9..fa8b98519 on claude/route-a-phone-kit-2 (frames.py, read.py, tests, evidence §What is read). Next: rerun tests and mutants, recompute shown from visits.tar.gz.
2026-12-28 03:32 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker, B1. Fix row ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-FIX and its review appended. Findings: `docs/queue/ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-REVIEW/findings.md`. Reviewed `claude/route-a-phone-kit-2` at `fa8b98519`, PR 1083. Nothing pushed to it.
* Reproduced (measured, run 52210837512's traces from its artifact): `frames.py` gives the run's own count in 12 of 12 visits. Each arm has one layer inside the scroll and cine windows, so no frame is counted twice. The mutant (the browser's SurfaceView rows dropped) gives browser scroll 0 and 0, cine 0 and 0. `read_test.py`: 13 pass, and 5 mutants of `frames.py` are all killed.
* B1: "shown" is the display's present only for the browser arm. Its SurfaceView presents fall within 1 ms of a display frame's present in 161 of 161 and 180 of 180. For the web view arms, the frame timeline's per-layer end is "max(gpu time, post time)" (perfetto.dev, verbatim). Measured, it equals the buffer's acquire fence, and the display frame's present comes 1.9 to 237 ms later (median 17 to 21 ms). The joined display frame matches the tracer's present within 1 ms for 1043 of 1069 frames. The counts move by at most one frame a window, but the label is false and the windows are cut on different instants. The fix is to take the joined display frame's end.
* m1 (from before this change): a "Dropped Frame" is counted as shown. None was dropped on this run. n1: when frames.py fails, the visit loses its shown fields without saying so.
* Fixtures: an API 36 emulator with SwiftShader, the Chromium snapshot's browser, one round each. Behaviour only; no figure is a phone's.
* The line doc on the reviewed branch is left to the fix row.
* For the owner: the browser's frames are now counted, and counted from the screen. The app's frames are counted too, but each one carries the time the app finished drawing it, about one refresh before the screen showed it. The fix is one query.
