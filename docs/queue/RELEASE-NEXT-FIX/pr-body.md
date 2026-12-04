## RELEASE-NEXT-FIX: B1, the bar on a phone

Fixes blocker B1 of PR 487 (RELEASE-NEXT-REVIEW): on a phone the default bar squeezed the status line to 6 px at 412 CSS px (`frame 1 of 50 …` read `f.`) and to 0 px at 320 px, where the report button ended off screen, since FINGER-SCROLL's `finger: slices` and the visit report's `report ⤓` joined the bar.

**The fix (a second row, the simplest that holds).** On a screen 600 CSS px wide or less the folded bar wraps: the status line is a row of its own, on top, next to the picture; the controls wrap below as they fit. The picture, the strip's line, the slider and the report's question end where the bar starts: `viewer.js` sets `--bar` to the folded bar's height (a `ResizeObserver`; unfolded, the bar lies over the picture as before) and resizes the view when the canvas changed. Every rule is inside the media query: the desktop bar is unchanged. Labels are unchanged (shorter labels or icons alone could not fit six controls and the status at 320 px: the controls alone take 460 px with their gaps, *measured*).

**The check.** `client/viewer/check.mjs --phones`, in `run_check.sh`: at 320 px (iPhone SE's width) and 412 px (Pixel 7), the strip off and on, with the series link, the lossless and finger buttons and the send box forced shown by style (every control the bar can hold), it fails a control off the screen, a status line narrower than its `frame N of M`, or the picture, slider or strip's line under the bar, each still so after 5 s.

| run | result |
| --- | --- |
| the check on this branch | 6 of 6 runs green |
| mutated: the tip's `index.html` and `viewer.js` | 8 failures (report and send off screen; status 0 px) |
| mutated: the observer removed | 4 failures (the picture and slider under the bar) |
| mutated: the status row rule removed | survives: wrapping alone gives the status a row; the rule only puts it on top |
| `scripts/gate.sh` (full) on `b56b41ed1` | **GATE OK in 471 s**; 13 skips by name, each for this container's missing ingest build, numpy, pydicom, Mesa lavapipe, nginx or fetched stacks (`gate-b56b41ed1.txt` beside the screenshots); the decoders rebuilt to the committed bytes through Docker Hub's mirror after a 429 |
| desktop 1366 × 768, strip off and on, against the tip | every box identical to 0.01 px; the bar's pixels identical |

Boxes, *measured* (grey three-frame series, every control shown): at 320 px the status 8–312 px wide on its own row, the controls in two rows below, the picture ending at the bar's top; at 412 px status 8–404, the controls in one row (two with the send box). Screenshots: `claude/work-ledger:docs/queue/RELEASE-NEXT-FIX/` (`shots.mjs`, `boxes.txt`).

**Fixtures and limits.** The gate's three-frame grey HTJ2K series, on which the page hides the lossless button (shown by style in the check); emulated phones in headless Chromium on SwiftShader, no real phone, no WebKit; layout only, not timed (the brief). The picture loses the bar's extra rows on a phone: about 54 px at 412 px with the strip off (one row of 28.6 px before), *measured*.

**For the owner.** On a phone the new finger and report buttons had pushed out the line that says which slice you are on. Now, on a narrow screen, that line gets its own row just under the picture, and the buttons sit below it, wrapping onto a second row when the screen is very small; the picture shrinks by that row instead of hiding behind the buttons. On a laptop nothing changes.
