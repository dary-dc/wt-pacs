state: done
started: 2026-12-23 06:33 UTC
heartbeat: 2026-12-23 07:17 UTC
by: qT4cxsDp
outputs: claude/viewer-in-app-shell 1572ef1c6, PR 716, run 51267646542

## Resume

2026-12-23 07:16 UTC: 1572ef1c6 pushed: rerun rows+results, harness stale-file fix, sessions.py; run 51274196673 (accidental, from the lab push) cancelled. Next: checks, line doc, result, ledger done
2026-12-23 07:08 UTC: waiting on run 51267646542 ios job (started 06:42); then artifact viewer-shell-ios -> docs/native/evidence/viewer-in-app-shell/run-51267646542-8c013addc/, verdict.py, §Rerun results
2026-12-23 06:49 UTC: 78fbf7596 pushed; scratch merge onto release-v0 clean, line docs under; gate cannot run here (no wasm-pack). Waiting on run 51267646542 ios job; then artifact viewer-shell-ios -> docs/native/evidence/viewer-in-app-shell/run-51267646542-8c013addc/
2026-12-23 06:39 UTC: 78fbf7596 pushed: M1, M2 (scoped), m1, line doc. Waiting on run 51267646542 ios job; then fetch artifact viewer-shell-ios into docs/native/evidence/viewer-in-app-shell/run-51267646542-8c013addc/, verdict.py, write §Rerun results
2026-12-23 06:38 UTC: 8c013addc pushed: B1 in place, relay log, iOS rerun named counted = run 51267646542 (ios job). Next: while it runs, M1/M2/m1 text (docs only, no trigger); then fetch artifact viewer-shell-ios, commit rows to run-51267646542-8c013addc/, write §Rerun results
2026-12-23 06:35 UTC: Claimed 06:35; working on claude/viewer-in-app-shell from 1451d22d2: relay per-session timestamped log, server log kept, iOS-only rerun named counted in a dated section; then B1/M1/M2 text
2026-12-23 06:33 UTC: claimed. Next: the brief.

## Result

Done on `claude/viewer-in-app-shell` (PR 716) at 1572ef1c6, from 1451d22d2; page `docs/native/evidence/viewer-in-app-shell.md` corrected in place.
B1: the stalled fill is stated (iOS 18.6 round 3 *again*: 51 of 56, `fillMs null`, frame 55 never arrived) next to the 48 s first fill. The lab relay now logs every event, stamped and numbered by session. The server's log is kept, and each row carries its visit's start and end. The iOS rerun was named counted at 8c013addc before it ran: run 51267646542, rows and logs in `run-51267646542-8c013addc/`.
Rerun (measured, behaviour only; iPhone 16 simulator, iOS 18.6 and 26.2, macos-15, one HTJ2K series): the stall did not recur. Each of the 12 fill sessions carried 56 frames from the server and all 56 to the page, exact, read-backs worst 0. Across four runs, 1 of 24 fills on iOS 18.6 stalled and 0 of 23 on 26.2; cause not found. This logging places the stop by frame if it happens again.
One visit was missed by the harness: iOS 26.2 round 1 *again* is a byte copy of the *first* visit's file, a stale-file race. Both run.sh were fixed in the lab, and no earlier row is a copy.
The relay's "timed out" lines are round-1 return sessions that went idle in the background, then redialled as the prediction says.
M1: the Android Δ 1 falls inside client/paint/README.md's measured fractional bound at DPR 2.63. It is not a cost of the route. The line doc item was corrected.
M2: the interception claim is now scoped to this shell at WebViews 133 and 162, and the smallest check is named but not run.
Minors: m1 said on the page; m3's fmt fixed (clippy not); m4 the APK digest now kept with future rows. m2 is not done.
Not run here: the gate (no wasm-pack in this container). The comment budget and links checks pass, and the scratch merge onto release-v0 is clean with line docs under size.
A push of lab files started run 51274196673 by accident; I cancelled it.
Nothing appended: the stall's cause was not found, and the harness race is fixed.
In plain words: the iPhone download that stopped short once did not happen again in a fresh run. The relay now records each picture so the next time can be traced. The Android brightness step is the drawing code's known rounding, not the app.
