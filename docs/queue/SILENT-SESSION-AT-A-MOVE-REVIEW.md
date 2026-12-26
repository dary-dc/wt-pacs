state: done
started: 2026-12-26 14:07 UTC
heartbeat: 2026-12-26 14:11 UTC
by: J1qYdMkd
outputs: docs/queue/SILENT-SESSION-AT-A-MOVE-REVIEW/findings.md at 6a5f93309; reviewed PR 921 claude/page-dials-at-change 8698bdb58; ready to merge

## Resume

2026-12-26 14:07 UTC: claimed; reviewed row built nothing, points at PR 921 (claude/page-dials-at-change 8698bdb58). Next: read PR 921 diff, rerun its tests and mutants, read network-change.md §6-7.
2026-12-26 14:07 UTC: claimed. Next: the brief.

## Result

Done, no blocker: the reviewed row's verdict holds. It built nothing because PR 921 (`claude/page-dials-at-change` `8698bdb58`) is the fix: `networkChanged()` closes and re-dials on every move to a type not `none` (the plan's option (2)), and removes `cfg.networkChange` and `recycle()`.
Rechecked on `8698bdb58` (*measured*, behaviour only: this container's Node, the fake transport): `aChangeToANetworkDialsWhileTheSessionIsOpen` and the whole downloader and consumer suites pass; release-v0's `downloader.js` under the same tests fails it; four mutants redone (move ignored 12 fail, `none` counted 4, a dial only when idle 2, only when owed 7).
The brief's question: yes, option (1) would have made `network-change.md` §7's arm `C` the default and taken measurement 3's decision ("build it") and measurement 1's before their run. PR 921 takes measurement 1's on the evidence §6 names as its refutation (phone n = 1, emulator 3 of 16), and turns measurement 3 from `O` against `C` into `R` against `C`.
m1 (minor, for the gathering row): §7 still names arms `O` and `C`, whose code PR 921 removes; a dated line there is owed. §7 is not rewritten here.
ready to merge: nothing of this row (it has no branch); PR 921 at `8698bdb58`, as its FIX-REVIEW found.
Fixtures and limits: nothing ran on a phone, an emulator or the lab host; no code changed, so no gate run; CI did not run; the brief's 276 ms is not on the reading page and was not read from the raw rows. Details: `docs/queue/SILENT-SESSION-AT-A-MOVE-REVIEW/findings.md`.
For the owner, in plain words: the earlier row was right that nothing new needed building. The change already waiting for you (PR 921) fixes the three-second wait on a dead connection, and I re-ran its test and broke the code on purpose four ways to confirm the test catches each one. One thing to know: PR 921 removes the switch the planned phone measurement needed to compare "open the new connection before dropping the old one" against "drop first". That comparison is still open, and its write-up needs a note saying so before anyone runs it.
