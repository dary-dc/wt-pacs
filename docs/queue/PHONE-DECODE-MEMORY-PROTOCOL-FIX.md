state: done
started: 2026-12-22 02:47 UTC
heartbeat: 2026-12-22 03:06 UTC
by: ESkSvMAb
outputs: claude/phone-decode-memory 23048eb7b, PR 606

## Resume

2026-12-22 02:53 UTC: fix code at fc0254a88 (B1, M1, M2, m1-m3; 40 tests, 18 of 19 mutants killed, mem[0]>=0 equivalent); next: the page's dated change note, README, line docs, desktop dry run (lab/phone/viewer_cells_dry.sh)
2026-12-22 02:48 UTC: claimed; fixing B1, M1, M2, m1-m3 in lab/phone/viewer_cells.py and its tests on claude/phone-decode-memory (PR 606); next: push the fix, run the tests, update the page's text (dated), lines docs
2026-12-22 02:47 UTC: claimed. Next: the brief.

## Result

PR 606 (`claude/phone-decode-memory`) at `23048eb7b`: every finding of PHONE-DECODE-MEMORY-PROTOCOL-REVIEW closed, before any counted run.
B1: the phone's PSS sum takes only `com.android.chrome:sandboxed_process` by the NAME column; a test runs the shell command on a `ps` listing with Chrome's GPU process, a WebView renderer and another app's sandboxed process, and reads Chrome's renderer alone.
M1: the driver checks the battery at each pair's start; over 40 °C it waits until under 38 °C and writes a `pause` row; tested (pause, no pause at 40 or unread, one check a pair).
M2: a case for each listed mutant; 18 of 19 mutants killed (`docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-FIX/mutants.txt`). The survivor, `mem[0] > 0` → `>= 0`, is equivalent: the rule also asks every pair's difference to be positive, so the interval's lower end is one of them and positive (derived).
m1: `--read` prints dbts_b1's cached decode against 78–109 ms, the three volumes' decode a megapixel against 25 %, each cold open's decode floor ÷ fill against 0.8 (frame sizes from the page's §3, so the series run under the fixtures' names). m2: the crossover uses `view.linkFrames`. m3: M's median and longest gap between PSS samples.
The page's predictions and rule unchanged; its text says what changed and why, dated 12-22.
Checked: `viewer_cells_test.py` 40 tests OK; comment budget OK; desktop dry run (90×70 synthetic frames, loopback, headless Chromium, OpenJPH 0.31.0 built from its pinned commit with cmake) 20 opens on two hosts, none failed, rows in `.../PHONE-DECODE-MEMORY-PROTOCOL-FIX/dry/`; it times nothing and no phone ran. `scripts/gate.sh` not run: the transport wasm package and its toolchain are missing here; no CI gate runs on this branch.
For the owner: the phone measurement's script now counts only Chrome's memory (it would have counted other apps' too, and those vanish under memory pressure), pauses itself when the phone runs hot, and prints each prediction's pass or fail. PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW is next.
