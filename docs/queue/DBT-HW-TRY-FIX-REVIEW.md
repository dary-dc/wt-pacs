state: done
started: 2026-12-07 01:07 UTC
heartbeat: 2026-12-07 01:18 UTC
by: s6hykPvL
outputs: findings in this file; claude/hardware-table 85e4ea1d8 (docs/lines/codecs.md: the fix reviewed). No blocker, no fix row, nothing merged, no PR (the row names none).
## Resume
Done 2026-12-07 01:18 UTC. Nothing to resume. Next: PHONE-ROUND-PREP (its needs now met on this side; US-PROTOCOL-COPIES-FIX-REVIEW as its row says), which carries r1 and r2 below into the phone run's card.
## Result
Read: `git diff 44aef9814 c4d332401` on claude/hardware-table whole (hardware.md §23.2-23.3, codecs line, hwdbt.test.mjs, hwdbt_log.py, hwdbt_log_test.py, the fix's outputs). Labels: measured (M), theory (T).
Fixtures and limits: `dbts_b1` (lab/av1/fetch_data.sh, checked: 50 frames 2560 x 3328, 10-bit stored), its first 12 slices; units from ingest/tools.sh (aomenc 3.15.1, dav1d 1.5.4) built here, byte for byte the fix's (`full` 5 636 600 B, `crop` 2 656 487 B, M); one cloud container, headless Chromium on SwiftShader, software decode only, 2 rounds a run. Nothing here is a phone's number.
* **B1 closed (M).** As written: 15 of 15 pass, the new claim reading mean signed Δ -0.06 and -0.13, largest 2.19 (under 0.15 and 2.5). The fix's mutant put back (`* 1024` in depthRead, hwdbt.js:147): exit 1, 14 pass, the depth claim alone fails (mean signed +0.06 and +0.11, largest 3.00). hwdbt.js restored; `git diff 44aef9814 c4d332401 -- lab/devices/hwdbt.js` is empty.
* **m1 closed in behaviour (M).** hwdbt_log_test.py passes as written; with the old tally put back (every name joined) both its claims fail.
* **m2, m3, n1 closed** as the fix says: every rows file read, the log last (the test's second claim); §23.2 says a fill is decode only and the hardware surface wait is read from the latency runs' `draw`; §23.3 states latency and rate as two facts. Nothing else moved: the diff touches only the files the brief names, plus the new test and the run outputs. Comment budget ok.

Minor, for PHONE-ROUND-PREP's card (no fix row):
* **r1, the half-open bounds are held by no test (M).** Mutant: `start <= t <= end` back in `decoders`: both claims of hwdbt_log_test.py still pass, because the majority rule alone outvotes the line on the bound (3 own lines against 2). §23.2 and the test's docstring credit the bound to half-open intervals. One synthetic run with a single own line would hold it; or say the majority decides.
* **r2, the majority rule can misname or hide (T, no phone log read).** A run is named by the decoder on most of its lines, so a run whose own decoder logs fewer lines than the previous decoder's release burst is named after the previous one, and a prefer-hardware run that falls back to software shows one name where the old tool showed both. How many lines a c2 decoder logs per run on the S23 is not known here. The phone run's reader should print the per-run counts when a run holds two names (a one-line change) or read the logcat for runs named against their arm.

For the owner: the fix holds. I rebuilt the test inputs from scratch (same bytes), re-ran the tomosynthesis video-chip test and saw all fifteen checks pass, then planted the reviewer's scaling slip again and the new check caught it, alone. The script that matches the phone's log to each run now names each run by the decoder that logs most during it, which fixes the double naming; two small weaknesses remain, both about reading that log, not about the timing: the rule about lines landing exactly on a boundary is not itself tested, and if the phone logs only a few lines for a run, a neighbour's lines could outvote them. Both are worth a glance when preparing the phone run; neither changes a number. Nothing for you to decide.
