# QUEUE-LEAN-FIX

state: done
started: 2026-12-09 00:53 UTC
heartbeat: 2026-12-09 01:02 UTC
by: jSS7NxDM
outputs: claude/work-ledger: docs/design/queue-lean.md corrected in place at e9e1b3d6d (still a proposal; nothing in the workers, prompts or procedure changed); raw rows, replay.sh and both scripts (due-before.py, due-after.py) in docs/queue/QUEUE-LEAN-FIX/ at 45e66a85a. No PR, nothing merged.
## Resume
Done. Next: QUEUE-LEAN-FIX-REVIEW (another session).

## Result
* **B1 closed** (measured): the script reads both heartbeat forms (`2026-12-09 00:30 UTC`, `2026-12-09T00:30Z`); a
  `started` row with no readable heartbeat is listed as stalled. Mutants on scratch commits of `9c13d8d33` (never
  pushed), run at 12-09 03:00 (`mutants.txt`): ISO heartbeat, before not listed, after stalled; no heartbeat line,
  before not listed, after stalled; space form, stalled both.
* **B2 closed** (measured): a status file with no `state:` line lists the row as `check` and exits 1 (before: crash,
  empty output). The page's rule: exit 0 and an empty list ends the firing; any other exit, the worker reads the queue
  files as today.
* **M1 closed** (measured, `closing.txt`): queue files past their closing time are skipped (12-10 12:00 at `9c13d8d33`:
  5 rows before, 0 after).
* **Found on the way, same kind** (measured, `closing.txt`): the page's script cut §Rows at `## Briefs`, which
  `docs/queue-2026-12-09.md` does not have; it crashed at every revision from the commit that listed that file. Fixed
  (§Rows read to the next heading): 18 rows at 12-09 01:00, exit 0.
* **Replay re-run whole** (measured, `replay.sh`): 265 of 265 claims, 12-06 00:00 to 12-08 23:27, listed, every list
  identical before and after; 4 of 4 stall resumes (12-08 14:36 to 15:36) listed as stalled by both scripts.
* **N1, N2** (measured): briefs 502 `###` sections (the page read 503); list 4 to 68 rows, median 21, first entry 16
  times (the page read 3 to 66, 19, 24): the review's figures reproduce, the page's first ones do not, cause not found;
  corrected in place with the old figures kept.
* Script 53 lines (was 32); an idle firing's output at `c93576f3e`: 2 224 bytes, 18 lines, 2.1 s.
* **Fixtures and limits**: one ledger, its history from 12-06 (two queue files; the 12-09 file only at HEAD); four
  mutants on one status file, covering the failure forms found, not every spelling a file could take; recall only; the
  script was again written after the history it is checked on.
* **For the owner**: the review was right that the short script could have sent every worker home while an abandoned
  row waited, if that row's time stamp used the other date form or its file was malformed. Both are fixed, and a third
  problem of the same kind turned up: the newest queue file is laid out slightly differently, and the old script simply
  crashed on it. Now the script lists any row it is unsure of, and if anything goes wrong it says so and the worker
  reads everything as today, so the script can only save reading, never lose a row. Checked again on the 265 claims and
  the 4 resumed rows of the last three days: none missed. Adopting it is still your decision.
