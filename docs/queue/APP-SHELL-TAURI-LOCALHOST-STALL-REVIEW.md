state: done
started: 2026-12-25 03:06 UTC
heartbeat: 2026-12-25 03:10 UTC
by: XyxVLPZM
outputs: findings in ledger 4d7d15103; reviewed claude/app-shell-tauri-arm 2dce165c0, PR 847, not merged

## Plan

Decided: whether PR 847's stall work (claude/app-shell-tauri-arm c01eedbe9..2dce165c0) holds, blind (§Reviews).
1. Page pushed before the first counted run: c01eedbe9's commit time against run 51701275023's start (gh api).
2. The change is only the plugin's threading: diff localhost-plugin/src/lib.rs against tauri-plugin-localhost 2.4.0's source (crates.io); drive.rs, Cargo, run.sh, workflow diffs read.
3. Rows are what the page says: recompute every stall count, per WebView and arm, from android-rows.jsonl; the served/written pairing from trace.txt.
4. No emulator time quoted as a phone's; the verdict's scope (Android x86_64 emulator, two WebViews, these counts); any arm below its best (stock stopped at 7 by run.sh's rule).
5. Mutant: the serial arm is the mutant; check it is 2.4.0's loop.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-25 03:09 UTC: 03:28 UTC: PR 847 read; counts, trace, protocol time, plugin diff vs crates.io 2.4.0 all checked; findings M1 run.sh stop rule, M2 retracted claims uncorrected, m1-m4; next: findings.md in ledger, note on VIEWER-START-STALL brief, done
2026-12-25 03:09 UTC: 03:25 UTC: read PR 847 c01eedbe9..2dce165c0: page pushed 01:21:29 before run 01:23:39; plugin diff vs crates.io 2.4.0 = thread::spawn + written log only; counts and trace recomputed, all match; findings M1 (run.sh stop rule), M2 (retracted claims not corrected in place), m1-m3; next: findings file, result
2026-12-25 03:06 UTC: claimed. Next: the brief.

## Result

No blocker. Ready to merge: claude/app-shell-tauri-arm, 2dce165c0 (draft PR 847; not merged, by the row). Findings: docs/queue/APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW/findings.md (4d7d15103).
Checked: the protocol c01eedbe9 was pushed 01:21:29, before counted run 51701275023 (01:23:39). Diffed against crates.io's 2.4.0 crate (its checksum matches the old lock), the change is one thread::spawn round the write, plus a written log line, cut doc comments and 4 unused dependencies dropped. Recomputed from the 61 rows: 2 of 16 and 6 of 45, 10 of 97 with the rerun. In the trace, each of the 8 stalled visits wrote every file it served and never asked view-worker.js. No emulator time is quoted as a phone's. Scope as stated: one x86_64 Android 16 emulator, stock 133 and snapshot 162, one series, behaviour only.
M1: run.sh's stop-after-one-first-visit-stall rule (Tauri's and the plain shell's driver) left the threaded stock arm at 7 of 36 visits and ran rounds 4 to 12 with the mutant alone. The refutation stands, but "about as often" rests on fewer visits than it looks. Noted on VIEWER-START-STALL's brief, whose 60-visit count the same rule would cut.
M2: three claims of §Results and §Rerun ("the plugin's serving, not the page") are retracted by this run but not corrected in place. m1 to m4 are small wording points (wasm-glue.js is not among the last files, the resource list holds only the last 8, one written line is missing in a loaded visit, the dropped dependencies are not named). These are doc minors, so no fix row.
Not run: CI's gate (no check runs on 2dce165c0). The local check_links fails on 3 links in files this branch does not touch, as it does on claude/release-v0. The line doc is on the author's branch and was not edited by this review.
For the owner: the earlier row's conclusion holds. Making Tauri's little server answer requests in parallel did not stop the freezes, and the record shows the server delivered every file the page asked for, so the freeze is in our page's start-up. One weakness: the test script gives up on a setup after its first freeze, so the parallel version got fewer tries than planned. The next row has been warned to count past freezes.
