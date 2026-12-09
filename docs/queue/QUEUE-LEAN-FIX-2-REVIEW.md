# QUEUE-LEAN-FIX-2-REVIEW

state: done
started: 2026-12-09 03:16 UTC
heartbeat: 2026-12-09 03:26 UTC
by: PkNN91oP
outputs: claude/work-ledger: this file and docs/queue/QUEUE-LEAN-FIX-2-REVIEW/ (probe.sh, probes.txt, replay.txt, replay-resumes.txt, due-suggest.py and its replay); docs/queue/QUEUE-LEAN.md set blocked; docs/lines/coordination.md §The week toward V0 (one clause). The page unchanged; no PR, nothing merged.
## Resume
2026-12-09 03:16 UTC: claimed. Next: read docs/queue/QUEUE-LEAN-FIX-2.md, docs/design/queue-lean.md and its diff since QUEUE-LEAN-FIX-REVIEW, the probes of docs/queue/QUEUE-LEAN-FIX-REVIEW/mutants.txt; re-run each probe on due-before.py and due-fixed.py, the replay whole.
2026-12-09 03:19 UTC: read; page script identical to due-fixed.py; brief's probes reproduced on scratch commits of 4fc593ed1; six new spellings probed: three the old script read are now skipped, exit 0 (rows in docs/queue/QUEUE-LEAN-FIX-2-REVIEW/probes.txt). Next: the replay whole (claims.txt and resumes.txt, due-fixed.py, xargs -P6), then findings.
2026-12-09 03:26 UTC: replay whole done (285 of 285, 4 of 4, and the 2 claims since); a sketch of the fix probed and replayed. Done; QUEUE-LEAN set blocked for the owner (the last round). Nothing left to resume.

## Result

Read at ledger `4fc593ed1` (QUEUE-LEAN-FIX-2's done commit). The page's script is byte-identical to `due-fixed.py`.

* **B3 closed as stated** (measured, `probes.txt` rows A-H, scratch commits of `4fc593ed1`, never pushed, `python3 -I`,
  `TZ=UTC`): no year, no closing time, and the 12-09 file without its year at 12-10 12:00 each `check`, exit 1 (before:
  exit 0, row missing or 0 rows); parenthesis now listed; all closed at 12-12 00:00, 0 rows both. Counts differ by one
  from the fix's table (14/35 against 15/36) only because this ledger revision has one more row running.
* **Replay re-run whole** (measured, 03:19 to 03:21 UTC, `xargs -P8`): 285 of 285 claims listed, no exit 1; 4 of 4 stall
  resumes listed stalled; the 2 claims made since 02:41 listed too (`replay.txt`, `replay-resumes.txt`).
* **Nothing else in the page changed** (read, `git diff e9e1b3d6d 4fc593ed1`): the header line, the line count, the
  qualified sentence, the rerun section, the script's 4 lines and label, the owner's paragraph.
* **B4, blocker, a regression of the same kind** (measured, rows I-L): the fix reads only lines spelled `N. ` with a
  backticked path. A file listed as a bullet (`* `), as `5)`, or indented, which the old script read, is now skipped,
  **exit 0**; without backticks both skip it. The page's qualification ("a file named only in prose there ... is read by
  neither the script nor the procedure") is not true of these: the worker's prompt reads the files §Queue files lists,
  numbered or not. Fix, tested as a sketch (`due-suggest.py`, 4 lines in place of 6): read every `path ... closes STAMP`
  in the section, then `check`, exit 1, if any `docs/queue-….md` named anywhere in it was not read. Rows A-P: every
  probe listed or `check`; replay 287 of 287, 4 of 4. Limit: a prose line naming a file and a later, unrelated "closes"
  would give it that date.
* **Last round** (the brief): B4 stays open; `docs/queue/QUEUE-LEAN.md` set `blocked` for the owner.

Fixtures and limits: one ledger, claims from 12-06 00:00 to 03:16 12-09; 16 spellings probed, not every one; recall
only (a row listed wrongly is the worker's to catch).

**For the owner**: the hole the last review found is closed, and rechecked on every task taken since Saturday: none
missed. But the fix closed it by reading only lines written exactly as `5. ` and a path in backticks, so a queue file
listed as a bullet point, or indented, which the earlier script did read, would now be ignored in silence. It is the
same kind of hole, opened by the fix. A four-line change closes both (read every queue file the section names, and say
"check" if any lacks a readable closing date); it is sketched and tested here. This was the last review round, so the
proposal comes back to you blocked: accept it with that change, or ask for one more fix round.
