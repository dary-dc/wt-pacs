state: done
started: 2026-12-07 00:13 UTC
heartbeat: 2026-12-07 00:23 UTC
by: Nqw7NY7R
outputs: findings in this file; DBT-HW-TRY-FIX and DBT-HW-TRY-FIX-REVIEW appended to docs/queue-2026-11-30.md (PHONE-ROUND-PREP now waits on the fix's review); claude/hardware-table 44aef9814 docs/lines/codecs.md (one sentence: reviewed, one blocker). Nothing merged, no PR (the row names none).
## Resume
Done 2026-12-07 00:23 UTC. Nothing to resume. Next: DBT-HW-TRY-FIX (B1, m1-m3), then DBT-HW-TRY-FIX-REVIEW.
## Result
Read: `git diff b38bbde9c bf6468cac` on claude/hardware-table whole (hardware.md §1, §21.4, §23; codecs line; lab/devices README, hwdbt.js, .mjs, .test.mjs, hwdbt_log.py, make_dbt_units.py; the dry-run rows). Labels: measured (M), derived (D), theory (T).
Fixtures and limits of this review's runs: `dbts_b1` (fetched and checked by lab/av1/fetch_data.sh: 50 frames 2560 x 3328, 10-bit stored), its first 12 slices, units from ingest/tools.sh (aomenc 3.15.1, dav1d 1.5.4) built here; one 4-core cloud container, headless Chromium 158 on SwiftShader, software decode only; 2 rounds as written, 1 round a mutant. Nothing here is a phone's number.

Re-checked and holding:
* The units rebuild byte for byte as the dry run's (M): `full` 5 636 600 B (0.0551 B a pixel), `crop` 2 656 487 B (0.1068).
* `node lab/devices/hwdbt.test.mjs --rounds 2`: 14 of 14 claims pass (M); the `fixed` mutant moves latency 18.0 and 19.7 ms, every mutated fill at most 37.9 slices a second; `grey` moves the wide window's mean Δ 1.00.
* §23.3's table and depth figures re-derived from the kept rows `hwdbt-as-written.jsonl`: every median, quartile and n as printed; 74 % and 52 % same code against the view's luma (6 327 552 of 8 519 680; 1 087 571 of 2 073 600), largest 2.19 and 2.09; narrow 18/64 and 17/64 (D).
* §23.1's bands re-derived from §22.2's lines: hardware `output` 3 + 0.5 x 8.52 = 7.3 to 8 + 3.65 x 8.52 = 39.1 ms; software 85.2 to 180.9; `crop` at 2.07 MP 4.0-15.6 and 20.7-45.5 (D). Codec strings: level 5.0 (seq_level_idx 12) for 8.52 MP and level 4.0 (8) for 2.07 MP, full range flag 1, as the bitstream's.
* §21.4 corrects the verdict in place with the old text quoted, dated, the owner's word named: as `CLAUDE.md` asks (disk-access §2's model). §1's line and the codecs line follow it; coordination.md §Decisions this week carries the withdrawal. Comment budget ok on the five files.
* A fresh mutant of mine was killed: the software luma check hashing half of each row (`row = frame.codedWidth`) fails "every slice's luma is dav1d's" (M).

**Blocker B1: the depth read is held by no test.** Mutant: `level[...] = rgba[4 * i] * 1024` in place of `* 1023` in `depthRead` (hwdbt.js) passes all 14 claims (M, 1 round). That scale is what §23.1's depth row reads ("none rounding off by 3 codes or more against the view's luma"; §19.1's phone figure is 2.61): a scale error of up to one code at the top of the range moves the bins the prediction is judged on, on a phone run nobody can repeat cheaply. The grey mutant only covers the window pass. Fix: a claim on the software arm's depth read against the view's luma that the mutant breaks (for example |mean signed Δ| under 0.15 and largest under 3; the dry run reads -0.06 and -0.13, 2.19 and 2.09), and the mutant run to show it killed.

Minor (to fix in the same row):
* **m1, hwdbt_log.py attributes boundary lines to two runs or to the next one.** Runs are contiguous (each run's `startEpochMs` is the last one's `endEpochMs` in all 71 joins of the kept rows) and the bounds are inclusive; a codec's release line logged after `close()` falls in the next run. A synthetic log (one allocation line at each run's midpoint) already gave 2 software runs "c2.android.av1.decoder + c2.qti.av1.decoder" (M). Attribute each run by the lines of its own decoder's creation (or half-open bounds and the first naming line after start), and say which in §23.2.
* **m2, the command passes a glob where the tool takes one file**: `hwdbt_log.py /tmp/hwdbt/rows/rows-*.jsonl /tmp/hwdbt/logcat.txt` reads `argv[1]` and `argv[2]`, so a second rows file (a re-run, or the date changing mid-run) becomes the "logcat". Take every rows file and the logcat last, or name one file.
* **m3, a hardware fill closes frames undrawn.** §22's step 9 puts a hardware frame's render-to-surface wait at its first use; `fill` closes each frame at `output`, so the hardware fill excludes a cost the product pays on every slice, while the software fill has none such. Say so in §23.2's reading (the fill is decode only, the draw is read from latency runs), or draw in the fill.
* n1: §23.3 divides a rate into a latency ("1 000 / 11.2 = 89 ms") a page after §23.2 says the two are never divided; reword as two facts or drop.
* n2: the brief's "one phone command" is a sequence of eight; acceptable as written (each is needed), noted only.

For the owner: the test for the phone's video chip on tomosynthesis is sound in its timing and in how it checks that the software picture is the right one: I rebuilt everything from scratch, got the same bytes and the same numbers, and planted faults it catches. One gap matters before the phone run: the part that counts how many grey levels survive the chip's picture is not checked by any test, and I planted a small scaling slip there that went unnoticed. Since that count is one of the four things the phone run is meant to decide, a fix row adds a test that would catch such a slip, and tidies how the device log is matched to each run. Nothing for you to decide now.
