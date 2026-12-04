state: done
started: 2026-12-03 23:58 UTC
heartbeat: 2026-12-04 00:33 UTC
by: cSSqcZwu
outputs: draft PR 488 from claude/release-next-fix b56b41ed1 into claude/release-2026-12-03 (body RELEASE-NEXT-FIX/pr-body.md); screenshots, boxes.txt, shots.mjs and gate-b56b41ed1.txt in RELEASE-NEXT-FIX/. Not merged: RELEASE-NEXT-FIX-REVIEW merges.
## Resume
Done. Claimed at 23:58:54 UTC, 66 s before the row's not-before (12-04 00:00). Next: RELEASE-NEXT-FIX-REVIEW (a session that wrote neither), then the owner's word on PR 487.
## Result
B1 fixed on `claude/release-next-fix` (draft PR 488 into `claude/release-2026-12-03`), from 815b6b9f7.
1. The fix, a second row: at 600 CSS px or less the folded bar wraps; the status line a row of its own on top, the controls below as they fit; the picture, strip line, slider and report question end at `--bar`, the folded bar's height, set by a ResizeObserver in viewer.js (which resizes the view when the canvas changed). All rules inside the media query; labels unchanged (the six controls alone take 460 px with gaps, measured, so shorter labels alone could not fit 320 px).
2. The check: `check.mjs --phones` in run_check.sh, 320 and 412 px, strip off and on, every control forced shown by style: fails a control off screen, a status narrower than `frame N of M`, or picture/slider/strip under the bar, still so after 5 s. Green 6 of 6.
3. Mutated: the tip's page, 8 failures; the observer removed, 4; the status row rule removed, survives (wrapping alone gives the status a row; the rule puts it on top).
4. Desktop 1366x768, strip off and on: every box identical to the tip to 0.01 px, the bar's pixels identical. Measured.
5. Measured boxes: status 8-312 px at 320 (0 before), 8-404 at 412 (6 before); the bar takes 54 px at 412 with the strip off (28.6 before), so the picture is 25 px shorter.
6. Full gate on b56b41ed1: GATE OK in 471 s, 13 skips by name, all this container's missing tools (ingest build, numpy, pydicom, lavapipe, nginx, fetched stacks); decoders rebuilt to the committed bytes, Docker Hub through mirror.gcr.io after a 429.
Fixtures and limits: the gate's three-frame grey HTJ2K series; emulated phones in headless Chromium (SwiftShader), no real phone, no WebKit; layout only, not timed (the brief).

**For the owner.** On a phone the new finger and report buttons had pushed out the line that says which slice you are on, and on a small phone the report button fell off the screen. Now, on a narrow screen, that line gets a row of its own just under the picture and the buttons sit below it, wrapping onto a second row on a very small phone; the picture gives up that row's height instead of hiding behind the buttons. On a laptop nothing changes, to the pixel. No decision is asked of you here; once the review merges this, PR 487 is ready for your word.
