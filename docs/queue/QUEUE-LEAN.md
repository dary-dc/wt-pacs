# QUEUE-LEAN

state: blocked
started: 2026-12-08 23:26 UTC
heartbeat: 2026-12-08 23:36 UTC
by: aBtprPxs
outputs: claude/work-ledger: docs/design/queue-lean.md (the proposal); docs/lines/coordination.md §The week toward V0 (one pointer). Nothing in the workers, prompts or procedure changed; no PR.
## Resume
2026-12-09 03:26 UTC: blocked by QUEUE-LEAN-FIX-2-REVIEW (the last review round): its B4 open, the script skips a queue file listed as a bullet or indented, exit 0; its fix sketched and tested in docs/queue/QUEUE-LEAN-FIX-2-REVIEW/due-suggest.py. The owner's: accept with it, or one more fix round.
Done. Nothing left to resume.
## Result
* **Measured** (ledger `107c1d096`): a firing is asked to read ~700 KB before it knows a row is due (the 11-30 queue file
  alone 556 162 bytes, 5 503 lines: 47 KB rules and amendments, 104 KB table, 405 KB briefs); 644 of 670 rows are done;
  the 26 live rows' lines and briefs are ~22 KB, 3.6 % of the two queue files. A literal full read (~139k tokens,
  derived at ~4 bytes/token) does not fit, so workers already skim by judgement.
* **Measured**: the table order disagrees with Amendment 27 (TELEMETRY-ONE-STEP-REBASE listed before rows 27 puts first).
* **Proposal**: (1) a 32-line due-rows script run first; empty list ends an idle firing (output 1 334 bytes, 2.0 s);
  plus "a reorder moves the rows in the table". (2) The next queue file carries only live rows, a brief per file.
  (3) An in-force rules page with a map of archived amendments, only with a review. (4) Keep four workers; no event firing.
* **Replay, measured**: at the parent of each of the 265 claims since 12-06, the script listed the claimed row 265 times
  (list 3 to 66 rows, median 19). Limits: recall only; script written after the history, not pre-registered.
* **For the owner**: the workers are told to read everything, can't, and skim; a short script that lists only the rows
  still open would let an idle worker stop in seconds and a busy one read only its own brief. It found every row
  claimed in the last three days. Rewriting your amendments onto one page is left for a reviewed step.
