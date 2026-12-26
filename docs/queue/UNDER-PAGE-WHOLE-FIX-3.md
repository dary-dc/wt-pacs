state: done
started: 2026-12-26 09:51 UTC
heartbeat: 2026-12-26 10:47 UTC
by: JT5kVBEz
outputs: claude/under-page-whole-fix-3 797112c8f, draft PR 981, CI 51931034432

## Resume

2026-12-26 10:35 UTC: 2026-12-26 10:35 UTC: CI 51931034432 android job still in progress (fix 9049a1025, workflow 1ef30245d, PR 981). Next: rows into docs/native/evidence/under-page-whole/android-fix3-run-51931034432-1ef30245d/, results, line doc, done.
2026-12-26 10:05 UTC: 2026-12-26 10:05 UTC: waiting on CI 51931034432 (fix 9049a1025, workflow 1ef30245d, PR 981). Gate here stops at its prerequisites (no WASM build; nothing installed). Next: rows into docs/native/evidence/under-page-whole/android-fix3-run-51931034432-1ef30245d/, results, line doc, done.
2026-12-26 09:55 UTC: 2026-12-26 10:20 UTC: fix 9049a1025 (code+protocol), workflow 1ef30245d, draft PR 981 into claude/under-page-whole-dial-aside; CI 51931034432 running (gh api repos/dary-dc/wt-pacs/actions/runs/51931034432). Next: gate, then the run's rows into docs/native/evidence/under-page-whole/android-fix3-run-51931034432-1ef30245d/, results, line doc, done.
2026-12-26 09:51 UTC: claimed. Next: the brief.

## Result

Done. UNDER-PAGE-WHOLE-FIX-2-REVIEW's B1 closed on `claude/under-page-whole-fix-3` 797112c8f (draft PR 981 into `claude/under-page-whole-dial-aside`; code 9049a1025). At the dial-aside tip the stall was already gone (the loop's head dialled again), but at once, with no pause, and the exact series kept the frames a failed first ask could not send. Simplest form (option 1): each dial branch opens its session in one step, the dial and its first asks, and its one `Err` arm is the failed dial's: the view's next dial waits 1 s (`dial_aside` waits before dialling, not after failing; a network change dials at once), the exact series fails the frames asked. Removes the second `match` of both branches. m1 corrected in place (the doc comment, *The way* in docs/native/evidence/under-page-whole.md).
Checked by reading, not a test: `lab/app-painter` cannot stage a session closed before its first write (the native core's test servers are `cfg(test)` there, and a write after the peer's close is buffered until the close arrives). No mutant for that reason.
Rerun as written (*measured*, behaviour only; one Android 36 emulator on a standard Linux runner, loopback servers, 56-frame series, 3 rounds), CI 51931034432 at 1ef30245d, protocol pushed at 9049a1025: whole, on-demand, exact-down 3 of 3; opaque, drop, dial-awaited, unwired killed; ended and dead-ask not exercising their path as at bacb00c37; change 2 of 3, round 2's fill ended before Wi-Fi went off (not exercised). No regression.
Gate: this container stops at its prerequisites (no WASM client build; nothing installed), log in docs/queue/UNDER-PAGE-WHOLE-FIX-3/gate.log; `cargo check` of lab/app-painter passes; comment budget ok; CI's gate did not run (PR not into claude/release-v0).
Sibling `claude/under-page-whole-restart-unheard` (PR 956) conflicts with this branch in whole.sh, verdict.py and the line doc (not whole.rs): for whoever gathers them.
In plain words: if the app's first request on a fresh connection failed, it used to drop that connection and wait; now it treats that as a failed connection, waits a second and connects again. Checked by reading; the full emulator run repeated shows nothing else changed.
