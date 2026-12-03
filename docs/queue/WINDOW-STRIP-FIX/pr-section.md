
### WINDOW-STRIP-FIX (2026-12-03): the review's blocker B1

`40c7d93fb`, `3094804db`, `04b15df1b`, `2a2e071cf`. **B1**: once the bar is unfolded, the counts take the bar's whole row and wrap
between counts, and each count stays whole (`#bar.unfolded #counts`, a `nowrap` span per count). **M1**: the line moves above the
unfolded bar. A `ResizeObserver` on the bar does this, and it also spells the counts out however the bar unfolds (a tap on the
line, the counts or the status line). **N2**: the controller test's level case asks for a whole, so dropping `% n` on the owed
frames now fails it. **N1**: `cache.kept()` is now the listed frames alone. It is called only when the cache opens, before
anything is written. **M2** is not fixed in code. The README names it as a limit: a frame withheld after a failed decode shows
as *not asked for*.

Check: `check.mjs --strip` now also opens the page on an emulated Pixel 7 (412 CSS px). It taps the line and checks that the
counts end inside the screen and that the line sits above the bar. It then taps again and checks the line is back above the
folded bar. Both mutants fail it: without the wrap rule, the counts end at 474 of 412 px; without moving the line, the line
ends at 810 px while the bar starts at 656 px. Six runs of the three arms (fill, `?window=v0`, on demand) passed. Not re-timed:
nothing on the drawing's path changed.

Pictures (`claude/work-ledger:docs/queue/WINDOW-STRIP-FIX/`, made by its `shots.mjs`; 200 copies of the contract's grey frame,
on demand). On the Pixel 7, unfolded, the counts wrap onto two lines ending at 404 of 412 px, and the line sits at 648–656 px, just
above the bar. At 1280×720 the counts fit on one line. Folded on the phone, the short counts still end 3 px past the screen's edge
and push the status line out, as before; the tap is the way to the full words. Unfolded, the bar still covers 146 px of picture
on the phone, which is what unfolding means. Limits: an emulated phone, headless Chromium on SwiftShader, tiny frames; no real
phone and no real screen share.

Gate: `scripts/gate.sh --quick` passed in 555 s on `04b15df1b`. Skipped: the ingest's builds, numpy, pydicom, Mesa, nginx, the
fetched stacks, and the decoders' rebuild and absence checks (--quick).
