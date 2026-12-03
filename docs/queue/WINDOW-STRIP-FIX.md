state: done
started: 2026-12-03 18:06 UTC
heartbeat: 2026-12-03 18:25 UTC
by: SYLaDaLk
outputs: claude/window-strip 40c7d93fb, 3094804db, 04b15df1b, 2a2e071cf (PR 481, body section appended; source pr-section.md here); pictures and shots.mjs in docs/queue/WINDOW-STRIP-FIX/
## Resume
Done. WINDOW-STRIP-FIX-REVIEW is now due (PR 481 tip 2a2e071cf; not to merge without the owner's word).
## Result
Fixtures and limits: the contract's 16-bit grey frame copied 3 times (the check) and 200 times (the pictures); a tiny HTJ2K frame; series-server
over loopback; headless Chromium on SwiftShader, an emulated Pixel 7 (412 CSS px) and 1280x720; a 4-core cloud host. No real phone, no screen share.
* B1 fixed: unfolded, the counts take the bar's whole row and wrap between counts, each count whole. On the phone they end at 404 of 412 px (*measured*).
* M1 fixed: a ResizeObserver on the bar moves the line above the unfolded bar and spells the counts out however the bar unfolds.
* The check: check.mjs --strip taps the line on a Pixel 7 and holds the counts within the screen and the line above the bar, unfolded and
  folded again. Mutants: without the wrap rule, 474 of 412 px, FAIL; without moving the line, the line at 810 px under a bar from 656 px, FAIL.
  Three arms x2 runs green.
* N2: the level case now asks for a whole, and the `% n` mutant fails it. N1: cache.kept() is the listed frames alone. M2 is not fixed in code;
  the README states it as a limit.
* Not re-timed (nothing on the drawing's path changed). Gate --quick OK in 555 s on 04b15df1b (skips named in the PR body).
* Still true: folded, the short counts end 3 px past a phone's screen; unfolded, the bar covers 146 px of picture.

For the owner, in plain words: on a phone, tapping the strip opens the bar to show the full counts. Those words used to run off the
right edge of the screen. Now they wrap onto two lines inside the screen, and the strip moves up so the opened bar no longer hides it.
A browser check taps it on an emulated phone and fails if either problem comes back. Owner decision: whether PR 481 merges once
WINDOW-STRIP-FIX-REVIEW finds no blocker.
