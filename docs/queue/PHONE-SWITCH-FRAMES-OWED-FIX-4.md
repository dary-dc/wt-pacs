state: done
started: 2026-12-25 02:00 UTC
heartbeat: 2026-12-25 02:09 UTC
by: kpFJAuQ4
outputs: claude/phone-switch-frames-owed, ff29346e1, PR 827

## Resume

2026-12-25 02:04 UTC: 12-25 02:35: B1, m1 at acac9c50f; page §3–5, §7 amended at 206844b2e, runs 4 and 5 read again; next line doc, gate, PR 827 body, done
2026-12-25 02:03 UTC: 12-25 02:2x: B1 and m1 pushed (acac9c50f), 13 mutants killed; next the page's §3 (m2) and §4 amended, runs 4 and 5 read again by §7's script
2026-12-25 02:00 UTC: claimed. Next: the brief.

## Result

Done 12-25 on `claude/phone-switch-frames-owed` `ff29346e1` (draft PR 827 into `claude/release-v0`, body updated). B1: `owed_rule` reads *nearby* on its first 10 counted opens in run order (`rode_out` per counted open, a failed one riding out nothing); 2 counted not riding out read *pays the loss* at 10 or fewer, so a run stopped by the 4-in-a-row failure stop (kept) no longer reads no verdict; `9 * n / 10` is gone (`acac9c50f`). m1: a failure read at the open's end with no exception (the page found hidden) is stamped and counted, tested. m2 in the page's §3 in place.
Page §3–5 and §7 amended 2026-12-25 02:30, before any counted run (`206844b2e`); runs 4 and 5 read again by §7's script, not rerun: same counts, no verdict, *nearby* first 2 counted of 2 (*measured*, emulator; raw `emulator-4/` and `emulator-5/read-first-ten-counted.txt`). No time from the emulator quoted.
Tests: two new, `viewer_cells_test.py` 75 passed; 13 mutants of the new code killed (the cut removed or at 9/11, the 2 at 1/3, the 9 at 8/10, the 10-check loosened, the run order swapped for valid-first, each half of `rode_out`, the end stamp deleted). Gate `--quick --no-browser --parts lab` green (194 s, on `35dd5c071` before the last line-doc trim; log beside this file); CI did not run. Line doc within 12 288 bytes on the merged tree (12 278).
For the owner, in plain words: the test now settles its answer on the first ten tries that count, in the order they ran, so no later try can be picked to change it; and if two tries already show the reader stalling when Wi-Fi goes, the answer is "it pays", even when the run stops early because the page keeps breaking. Before, that worst case read as "no answer".
