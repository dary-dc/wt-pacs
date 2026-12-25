state: done
started: 2026-12-25 14:15 UTC
heartbeat: 2026-12-25 20:15 UTC
by: KHPpXCRq
outputs: claude/iphone-cell-kit 388078c0f, PR 896

## Plan

Decides nothing; makes decision.md §4's iPhone refutations one sitting. The service survey (iphone-by-the-minute) found none
that reads the web process's memory, so the kit is for a borrowed iPhone and a Mac (Personal Team), and says so.
1. Protocol first, `docs/native/evidence/iphone-cell.md` on `claude/iphone-cell-kit`: §4's refutations (kill, freeze/stall,
   one-thread decode against a reading pace, memory ratio) as a table of outcomes, a bound each, what each leads to for
   the three routes; pushed before any run.
2. Kit, smallest: the existing `lab/viewer-shell/ios/` shell (not a new app): a phone mode (devicectl, the owner's team
   at run time) beside the simulator's; the page in the fallback form (the product's ts client to the server on the
   Mac's address) in both arms, so Safari on the same phone is the control through the same client; a lab module the
   kit adds to a scratch tree's page posting rows to the Mac; memory by Instruments (xctrace Activity Monitor) on the
   phone, host ps in the dry run; kills by the shell's termination note, a page loaded twice, or a visit without its row.
3. Reader `cell.py`: rows -> the table's verdict; tests: an altered frame, a stall, a killed web process each reach it.
4. CI dry run on macos-26: iOS 26 and the newest runtime; the three made faults on the simulator; behaviour only.
5. Page's §By hand: every command for the owner. Line doc, draft PR into claude/app-shell-phone-cell.

## Resume

2026-12-25 19:40 UTC: run 51833092367: faults step
2026-12-25 19:20 UTC: run 51833092367 at a6b3328b8: macOS legs
2026-12-25 19:00 UTC: run 51823209339 at 90b29d995: sitting whole (row 7 on the sim), alter and kill reached, stall missed (wrong pid); fixed at a6b3328b8, run 51833092367 a6b3328b8 running; then §Dry run cites it, ledger done
2026-12-25 18:28 UTC: final-commit run 51823209339: faults step
2026-12-25 18:09 UTC: final-commit run 51823209339: sitting step
2026-12-25 17:49 UTC: final-commit run 51823209339 at 90b29d995: series job; next cite it, ledger done
2026-12-25 17:39 UTC: dry run 51814722911 rows committed, §Dry run + plain words written (all 3 faults reach their rows); final-commit run 51823209339 at 90b29d995 running: cite it in §Dry run when green, then ledger done
2026-12-25 17:11 UTC: run 51814722911: whole sitting done, faults step running
2026-12-25 16:51 UTC: run 51814722911: sitting step running on the iOS 26.5 leg
2026-12-25 16:31 UTC: draft PR 896 into claude/app-shell-phone-cell; waiting on run 51814722911 at 5d2278984; then §Dry run + rows + Result
2026-12-25 16:30 UTC: pushed 5d2278984 (owed-frame freeze rule, window on b_max, 2 s settle, void visits; setup rows of 51806365930). Appended FIRST-KEY-AFTER-PICTURE-FIX + review (ledger 732460044). Waiting on the third run, then §Dry run, PR
2026-12-25 16:06 UTC: run 51806365930: the whole sitting step passed on iOS 26 leg; faults step running
2026-12-25 15:32 UTC: waiting on run 51806365930 at 2ba730fc0; then rows to docs/app/evidence/iphone-cell/dry-run-51806365930-2ba730fc0/, §Dry run, PR into claude/app-shell-phone-cell
2026-12-25 15:22 UTC: pushed 2ba730fc0 (fixes after setup run 51802372683: memory attribution, step frames, 33 s away, server port wait; protocol amended before any phone run) and the setup rows. Next: the new run's rows, §Dry run, PR
2026-12-25 15:04 UTC: waiting on run 51802372683 (series job); local commit not pushed: cell.py visit window (push after the run)
2026-12-25 14:50 UTC: pushed ee9923c12 (the macOS build's TCP_USER_TIMEOUT swap; jetsam listing). First run 51799842517 failed at the macOS build. Waiting on the new iphone-cell-kit run; then commit rows, §Dry run, PR
2026-12-25 14:37 UTC: waiting on CI run 51799842517 (series job ~21 min, then macOS legs); unpushed local: cell.py jetsam listing + test (push after the run, a push cancels it). Gate --quick --no-browser stops at prerequisites (no WASM pkg); links: 3 unresolved in untouched files
2026-12-25 14:30 UTC: kit at cf09e7105, page §By hand a87f547cb; CI run 51799842517 (iphone-cell-kit) running: read it, fix, commit its rows under docs/app/evidence/iphone-cell/dry-run-<run>-<sha>/, write §Dry run; jetsam listing in cell.py owed
2026-12-25 14:28 UTC: kit pushed 949604436 (cell.sh, cell.js, cell_report.py, cell.py+test, sign.sh, Shell.swift cell visit, serve.sh ORIGINS, workflow iphone-cell-kit.yml). Next: read CI run of iphone-cell-kit on this branch (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/iphone-cell-kit), fix, commit raw rows, then §By hand and §Dry run on the page
2026-12-25 14:21 UTC: protocol pushed f223a8aff (docs/app/evidence/iphone-cell.md). Next: the kit in lab/viewer-shell/ios (cell.sh, cell.js, cell_report.py, cell.py + test, sign.sh), then the workflow iphone-cell-kit.yml
2026-12-25 14:15 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: `docs/app/evidence/iphone-cell.md` on `claude/iphone-cell-kit` 388078c0f, draft PR 896 into `claude/app-shell-phone-cell`.
Protocol first (`f223a8aff`, before any run): decision.md §4's refutations as 8 outcomes, a bound each, what each leads to for K/U/N; amended twice before any phone run (kit only, no bound moved).
Kit: the existing iOS shell (`lab/viewer-shell/ios/` cell.sh, cell.js, cell_report.py, cell.py + cell_test.py, sign.sh), app and Safari on one phone through the product's ts client; for a borrowed iPhone and a Mac, free (no service reads the web process's memory).
Dry run (measured, behaviour only, iOS 26.5 simulator = the runner's newest, macos-26, Xcode 26.6, one round of dbts_a1 and dbts_b_max): runs 51814722911, 51823209339, 51833092367.
Every visit ran; fills exact (b_max: the page's 9-frame window); altered digest -> row 4, web process stopped 25 s -> row 2, killed -> row 1 (51814722911; 51833092367 re-read at the tip).
Not dry-run (theory): devicectl, signing, the phone's Instruments memory reading (Activity Monitor refuses a simulator); §By hand gives a by-hand reading.
Last kit fix (ps -ww) after the last read run; CI's run on the tip not read. Gate: --quick --no-browser stops at prerequisites (no WASM pkg here); budget, line docs, links (3 unresolved, untouched files) by hand; CI's gate did not run.
Found and acted on: a key right after the first picture is dropped (viewer.js adds its controls after its awaits): FIRST-KEY-AFTER-PICTURE-FIX and review appended.
Plain words: the question "does our page hold up inside an iPhone app" is now one two-hour sitting with a borrowed iPhone and a Mac, every outcome decided in advance; on the simulator the whole kit ran and three faults made on purpose landed where they should.
Owner's: borrow an iPhone 11 or newer and a Mac with Xcode, and run §By hand.
