state: done
started: 2026-12-04 18:08 UTC
heartbeat: 2026-12-05 17:09 UTC
by: 4pFFyFcc (resumed 2026-12-05 15:46 UTC; first by SzJmyAt8)
outputs: claude/full-screen-check-fix 40234a95c (fixes 091b67a29 and fc0fc199b on claude/release-2026-12-04 c299b0c32, then the client line); no PR, not merged (the brief); rows in docs/queue/FULL-SCREEN-CHECK-FIX/
## Result (2026-12-05 17:09 UTC)

Fixtures: the gate's 3-frame grey HTJ2K series (`repeat.sh`, as `run_check.sh` makes it), headless Chromium (SwiftShader) on a
4-core cloud container, loopback, `check.mjs --phones` (7 sizes × strip off and on); "loaded" is three `yes` loops beside it.
Nothing past this host is claimed; no phone was used.

1. *Measured*, on `c299b0c32` (after PHONE-SCREEN-BUILD-REVIEW): idle 30 of 30, loaded 27 of 30 (`idle.log`, `load.log`). The brief's
   failure (the picture 78 px against 82 with the control) appeared in none of these runs nor any later one; every failure was the check's own.
2. Flake 1, the full-screen step: the check tapped the picture twice blind (hide, show), but the panel goes 5 s after its last touch;
   on a loaded host the 5 s had run out, so the taps showed then hid it and `#full` was never tappable. Forced with a 5.2 s wait: parent
   fails, fix passes (`forced.log`). Fix `091b67a29`: read whether the panel is shown, tap only if not. On it: idle 30 of 30, loaded 28 of 30.
3. Flake 2, the first tap (caught with the page instrumented, `probe`: the tap reached `#view` at 384 ms, the panel never changed): the
   status line reads "frame 1 of 3" during the connect, while `viewer.js` wires the touch screen only after `await view.connect` and
   `await pairing` (viewer.js:227, 235 → 357); the check waited for the status line alone. Forced by holding the page 1.5 s after the
   connect: parent fails, fix passes (`forced-wiring.log`). Fix `fc0fc199b`: wait for `#slice` shown as well, unhidden in the same task
   as the wiring (the check's other arms already wait for it).
4. On `fc0fc199b`: **idle 30 of 30, loaded 30 of 30** (`fix2-idle.log`, `fix2-load.log`); the three mutants (the control's press removed,
   a tap never showing the panel, the control never shown) still killed (`mutants.log`). FULL-SCREEN-REVIEW's seven mutants were killed by
   `fullscreen.test.mjs`, which this row did not touch. `scripts/gate.sh --quick` exit 0 on `fc0fc199b` (`gate-quick.log`; its skips listed there).
5. Not measured: whether a hand on a phone meets flake 2's window. A tap made after the first picture and before the connect has settled
   does nothing; on loopback that is a few hundred ms at most, on a phone's Wi-Fi it is not known.

**For the owner, in plain words.** The phone check that sometimes failed was right about the page and wrong about itself, twice. It
tapped the picture twice without looking, but the controls hide themselves after 5 seconds, so on a busy machine the second tap hid
what it meant to press. And it tapped as soon as the first picture's text appeared, but the page sets up touch a moment later, once
its connection is settled, so an early tap was lost. Both are now fixed in the check (it looks before it taps, and waits until touch
is set up), and it passed 60 runs out of 60, half of them with the machine kept busy. The page's layout never moved. One thing to know:
a real tap in the first instant after the picture appears is also ignored by the page; it is likely too short to notice, but nobody has
tried it on a phone. The fix is on its branch, not merged, waiting for its blind review.

## Resume
2026-12-05 17:09 UTC: done. Next is FULL-SCREEN-CHECK-FIX-REVIEW, blind, on 40234a95c.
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
