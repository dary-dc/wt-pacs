state: started
started: 2026-12-04 18:08 UTC
heartbeat: 2026-12-05 16:51 UTC
by: 4pFFyFcc (resumed 2026-12-05 15:46 UTC; first by SzJmyAt8)
outputs: claude/full-screen-check-fix fc0fc199b (091b67a29, then fc0fc199b, on claude/release-2026-12-04 c299b0c32); runs in docs/queue/FULL-SCREEN-CHECK-FIX/
## Resume
2026-12-05 16:51 UTC: fc0fc199b 60 of 60, mutants 3 of 3 killed (pushed). Now: gate --quick on fc0fc199b (it needed the WASM client built here: wasm-pack, client/transport/wasm/build.sh). Next: docs/lines/client.md on the branch, the result, done.
2026-12-05 16:21 UTC: the first tap's cause, caught (probe at 915 × 412, strip): the tap reached #view at 384 ms and the panel's class never
changed. The status line reads "frame 1 of 3" during the connect, before viewer.js wires the touch screen (after `await view.connect` and
`await pairing`, viewer.js:227, 235 → 357); --phones waited for the status line alone. Fix fc0fc199b: wait for #slice shown too (unhidden
in the same task as the wiring, as the check's other arms already wait). Forced (forced-wiring.sh, the page held 1.5 s after the connect):
parent FAIL, fix pass. Running now: repeat.sh 30 0 fix2-idle.log, 30 3 fix2-load.log, then mutants.sh mutants.log, on fc0fc199b.
Next: the result, docs/lines/client.md on the branch, done.
2026-12-05 16:16 UTC, 4pFFyFcc: on 091b67a29, fix-idle.log 30 of 30, fix-load.log 28 of 30. The full-screen tap passed every run; runs 7 and 13
(412 × 915, strip and not) failed earlier, on the first tap ("a tap on the picture did not show the panel"), the rest of that size following
from it. Not the tap's length: Playwright's tap gives the page one time stamp for down and up even with a 600 ms handler (probe). Now: the page
instrumented (pointer events and the bar's class, times), --phones looped under 3 busy cores until it fails (scratchpad probe/hunt.sh: the
addInitScript log printed at the first tap's failure). Next: the cause, forced both ways, a fix, 60 runs again, mutants, result.
Resumed 2026-12-05 15:46 UTC as a stalled row (last heartbeat 12-04 18:50): the two fix runs next, as below.
Done so far: on c299b0c32, idle 30 of 30 pass, loaded 27 of 30 (runs 4, 19, 25 fail: page.tap #full times out, check.mjs:292,
the panel hidden). Cause: the panel goes 5 s after its last touch (screen.js panelOn); check.mjs taps the picture twice blind
(hide, show); past 5 s the first tap shows and the second hides. Forced with a 5.2 s wait: parent fails, fix passes (forced.log).
Fix 091b67a29: read shown() before the one tap. Mutants (mutants.log) 3 of 3 killed.
Next: on 091b67a29, repeat.sh 30 0 fix-idle.log, then 30 3 fix-load.log; then the result, the client line, done.
