state: done
started: 2026-12-03 18:46 UTC
heartbeat: 2026-12-03 19:03 UTC
by: Xz9xXfPH
outputs: findings here, of claude/window-strip 2a2e071cf (PR 481); boxes.txt, check-runs.txt, shots.mjs and pictures (phone and 1280x720, folded and unfolded) in docs/queue/WINDOW-STRIP-FIX-REVIEW/
## Resume
Done. No blocker: B1 is closed. Not merged (the owner's word). The client line on claude/window-strip already carries WINDOW-STRIP-FIX; this verdict is
here and in the PR's next body update, left to whoever merges (no push to claude/window-strip from this row).
## Result
Fixtures and limits: 200 copies of the contract's 16-bit grey frame (a tiny HTJ2K frame), series-server over loopback, headless Chromium on SwiftShader,
an emulated Pixel 7 (412 CSS px) and 1280x720; a 4-core cloud host. No real phone, no real link, no screen share. Nothing re-timed (no drawing-path change).
* **B1 closed** (*measured*, boxes.txt): unfolded on the phone the counts end at 404 of 412 px on two lines (before: 501); the line at 648-656 sits on
  the bar's top (656; before: hidden under it). At 1280 the counts end at 1272, one line, the line above the bar. Folded, both widths are identical
  to the reviewed tip c0c6eab18, box for box: nothing else moved there.
* Mutants: the wrap rule removed, FAIL (501 of 412 px); the line not moved, FAIL unfolded and folded; N2 (no `% n`), the controller test FAILs;
  N1 (`kept()` returning nothing) survives cache.test.mjs but `check.mjs --tabs --strip` FAILs it twice. `kept()` has one caller, at the open, after the listing.
* **M1 (minor, the check, not the product)**: `check.mjs --strip` failed 3 of 11 runs on the correct tip, each time line 675 against bar 656 while a
  fill was still running: the bar grows once more after the first move and the check measures before the observer's next pass. 40 samples at 50 ms
  after the tap read 656/656 every time, in all three arms. One-line fix: settle on `above` itself (or two frames) before measuring. Not in the gate.
* N1: at 1280 the unfolded counts take a whole row though they fit (`flex: 1 1 100%`): the bar is 110 px, not 81, and covers 73 px of picture,
  not 44. `flex: 0 1 auto; min-width: 0` should wrap only when needed (*theory*, not tried).
* Gate: `scripts/gate.sh --quick` exit 0 on 2a2e071cf; skipped: numpy, pydicom, ingest builds, Mesa/Xvfb, nginx, fetched stacks, Firefox.

For the owner, in plain words: the fix does what the review asked. On a phone, tapping the strip now shows all four totals in full words, wrapped
onto two lines inside the screen, and the thin line stays visible just above the opened bar; on a laptop screen it shows them on one line. When
folded, nothing changed. The new automatic phone check catches both ways of breaking it, but it sometimes fails on correct code (3 times in 11)
because it looks a split second too early while the page is still loading; that is a one-line repair to the check, not to the product. No blocker.
Owner decision: whether PR 481 merges.
