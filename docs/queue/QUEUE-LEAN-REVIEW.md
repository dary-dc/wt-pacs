# QUEUE-LEAN-REVIEW

state: done
started: 2026-12-09 00:26 UTC
heartbeat: 2026-12-09 00:31 UTC
by: aZJgRnWR
outputs: this file; QUEUE-LEAN-FIX and QUEUE-LEAN-FIX-REVIEW appended to docs/queue-2026-12-05.md; docs/lines/coordination.md §The week toward V0 (one pointer). No PR, nothing merged; the page itself unchanged.
## Resume
Done. Next: QUEUE-LEAN-FIX (another session), then its review.

## Findings

Reviewed: `docs/design/queue-lean.md` and `docs/queue/QUEUE-LEAN.md` at `origin/claude/work-ledger` `9c13d8d33`. The script
was extracted from the page unchanged and run with `python3 -I`; mutations were made on a detached scratch worktree, never pushed.

* **B1, blocker for adopting option 1 as written: an ISO heartbeat hides a started row** (measured). The script parses only
  `YYYY-MM-DD HH:MM`; 471 status files write `YYYY-MM-DDTHH:MMZ` (rows of the open files among them: WS-NGINX-443 and its
  review, the second account's worker; VIEW-DECISION; WINDOW-V0-DESIGN-FIX-REVIEW). With no heartbeat match the state stays
  `started`, which the output filter drops. Mutant: WS-NGINX-443 set `started`, heartbeat `2026-12-09T00:30Z`, run at 03:00:
  **not listed**; the same with `2026-12-09 00:30 UTC`: listed as stalled. With "an empty list ends the firing", a stalled
  row in that form is never resumed: the procedure's first guarantee.
* **B2, blocker, same fix: a status file with no `state:` line crashes the script** (measured: `AttributeError`, exit 1,
  0 bytes on stdout). Read as "empty list", a crash ends the firing as "nothing due". The script must fail open.
* **The replay never tested stalls** (measured): it keeps commits `<ROW>: claim…`; the four stall resumes since 12-06 are
  `<ROW>: resumed (stalled)`. Run here at each one's parent: 4 of 4 listed as `stalled` (all four in the space form).
* **M1, minor: closing times are ignored** (measured): at `2026-12-10 12:00`, both files closed, it lists 5 rows, so an
  idle firing after the close would not end at once; the worker's own date check still stops it.
* **N1**: the briefs are 502 `###` sections plus one other heading; the page says 503 sections.
* **N2**: the replay reproduced (measured, 265 claims 12-06 00:00 to 12-08 23:27, `TZ=UTC`, 6 in parallel, 98 s): **265 of 265
  listed**, no miss. Its secondary numbers did not reproduce: first entry 16 times (page 24), list 4 to 68 rows, median 21
  (page 3 to 66, median 19). The cause is not found; the verdict does not rest on them.
* **Checked and right** (measured at `107c1d096`): every byte and line count of the table; rules 47 216, table 104 050,
  briefs 404 896 bytes; Amendments 1 to 26, 39 711 bytes; 670 rows: 644 done, 3 blocked, 3 held, 3 started, 17 without a
  status file; status files 2 794 890 bytes; the 12 rows the marks exclude are all `**local**` or `**held**`; the table
  lists TELEMETRY-ONE-STEP-REBASE before rows Amendment 27 puts first; worker F's 22:10 run is real (a disabled worker
  fired by hand, as Amendment 27 allows).
* **The options' reasoning** (theory): 2, 3 and 4 hold as written, their checks sufficient for what they claim. Option 1 is
  the right first step once B1 and B2 are closed; the reorder rule (a reorder moves the rows in the table) is endorsed.

Fixtures and limits: one ledger, its history from 12-06; the mutants cover the two failure forms found, not every
spelling a status file could take; the recall check is the page's own (written after the history it replays).

## Result
* **Verdict**: the measurements hold and the replay reproduces (265 of 265 claims listed, measured); the direction is
  right. **Two blockers** before option 1 is adopted: the script drops a started row whose heartbeat is in the ISO form
  471 status files use (B1), and a malformed status file crashes it to empty output (B2); both would read as "nothing
  due" and leave a stalled row unresumed. One minor (closing times ignored), two nits (a count off by one; the replay's
  secondary statistics not reproduced).
* **Fix loop**: QUEUE-LEAN-FIX and QUEUE-LEAN-FIX-REVIEW appended beside this row in `docs/queue-2026-12-05.md`.
* **For the owner**: the proposal's numbers are right and its script does find every row actually claimed in the last
  three days. But its claims were all fresh rows; a row a worker abandoned mid-way, which the next worker must pick up,
  goes missing from the list when its last time stamp is written in the other date form some sessions use, or when its
  file is malformed, and with the proposed rule an empty list sends every worker home. Neither has happened yet; both
  were shown by deliberately writing such a file. The fix is a few lines: read both date forms, and when in doubt list
  the row rather than drop it. Nothing in the workers has changed; the proposal stays yours to accept.
