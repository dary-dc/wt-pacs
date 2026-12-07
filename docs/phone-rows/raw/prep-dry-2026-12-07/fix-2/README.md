# PHONE-ROUND-PREP-FIX-2's checks (2026-12-07)

Fixtures and limits: one cloud container (4 cores), headless Chromium 158 desktop, no phone, no adb (stood in by
`lab/window-size/adb-dry.py`, which reads the local `/proc`), no series served, no Wi-Fi. No number here is a phone's.

1. `probe.mjs` (`claude/window-size-trade` at `401f62436`): run.mjs's renderer pick alone. DevTools lists the renderers, the
   stand-in `adb shell cat /proc/<pid>/stat` reads each one's CPU, one tab idle, one burning 3 s of CPU.
   `PATH=<dir holding adb-dry.py as adb>:$PATH TREE=<worktree> NODE_PATH=$(npm root -g) node probe.mjs`
   ```
   renderers 2391:3.02 2378:0.04
   pick {"pid":2391,"cpuS":3,"runnerUpCpuS":0}
   ```
   With `ADB_DRY_CPU=0` (every renderer's utime and stime 0, as Chrome on Android may read them):
   ```
   renderers 2501:0 2488:0
   error: no renderer's CPU grew over the visit (2 read)
   ```
2. `node lab/window-size/renderer.test.mjs`: 7 of 7; six mutants (the stat field, `lastIndexOf`, the zero test, the margin,
   `before`, the tick) each killed. `meminfo.test.mjs` 5 of 5.
3. `node --test lab/resolution-preview/observer.test.mjs` at `59bcc0998`: 3 of 3 (2 of 2 failed at `4b0e8162a`); the hidden
   test fails when `document.hidden`'s test is inverted. `summary.py` on the 12-07 dial dry rows with one V load marked hidden
   (its `dialMs` 999, its viewable 99 999): listed as hidden, out of `dial ms` (n 3, max 14) and `V ms` (viewable 1 762).
4. The day-before block, run as written with `R` in a scratch folder, in this container (no `meson`, no `adb`): it printed
   `install first: meson adb` and stopped before the clone, exit 1.

Not run: cell 11 whole over DevTools from the block's worktrees, nor cells 4–5's first lines (they need the block's build and
`meson`, missing here); both are its review's.
