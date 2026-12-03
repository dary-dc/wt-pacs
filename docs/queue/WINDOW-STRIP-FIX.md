state: started
started: 2026-12-03 18:06 UTC
heartbeat: 2026-12-03 18:07 UTC
by: SYLaDaLk
outputs: claude/window-strip (PR 481)
## Resume
Pushed claude/window-strip 40c7d93fb: B1 (#bar.unfolded #counts wraps, each count whole), M1 (a ResizeObserver keeps the line above an unfolded bar,
the counts re-written on any unfold), N1 (cache.kept() = listed), N2 (the level case asks frame 0's whole; the `% n` mutant now killed).
Next: client/viewer/check.mjs --strip gains a Pixel 7 pass (tap, counts within 412 px, line above the bar; tap again); run it, mutate it (revert
the CSS), pictures folded/unfolded at 412 and 1280 into docs/queue/WINDOW-STRIP-FIX/, scripts/gate.sh --quick, the line doc, PR 481's body.
## Result
