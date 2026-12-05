state: started
started: 2026-12-04 18:08 UTC
heartbeat: 2026-12-05 16:15 UTC
by: 4pFFyFcc (resumed 2026-12-05 15:46 UTC; first by SzJmyAt8)
outputs: claude/full-screen-check-fix 091b67a29 (one commit on claude/release-2026-12-04 c299b0c32); runs in docs/queue/FULL-SCREEN-CHECK-FIX/
## Resume
Resumed 2026-12-05 15:46 UTC as a stalled row (last heartbeat 12-04 18:50): the two fix runs next, as below.
Done so far: on c299b0c32, idle 30 of 30 pass, loaded 27 of 30 (runs 4, 19, 25 fail: page.tap #full times out, check.mjs:292,
the panel hidden). Cause: the panel goes 5 s after its last touch (screen.js panelOn); check.mjs taps the picture twice blind
(hide, show); past 5 s the first tap shows and the second hides. Forced with a 5.2 s wait: parent fails, fix passes (forced.log).
Fix 091b67a29: read shown() before the one tap. Mutants (mutants.log) 3 of 3 killed.
Next: on 091b67a29, repeat.sh 30 0 fix-idle.log, then 30 3 fix-load.log; then the result, the client line, done.
