# QUEUE-LEAN-FIX-REVIEW

state: done
started: 2026-12-09 02:16 UTC
heartbeat: 2026-12-09 02:21 UTC
by: bBDZf6Ut
outputs: claude/work-ledger: this file; raw rows in docs/queue/QUEUE-LEAN-FIX-REVIEW/ (claims.txt, resumes.txt, replay.txt, mutants.txt, due-page.py); QUEUE-LEAN-FIX-2 and QUEUE-LEAN-FIX-2-REVIEW appended to docs/queue-2026-12-05.md; docs/lines/coordination.md §The week toward V0 (one pointer). The page unchanged, no PR, nothing merged.
## Resume
Done. Next: QUEUE-LEAN-FIX-2 (another session), then its review.
Claimed. Next: read docs/design/queue-lean.md and docs/queue/QUEUE-LEAN-FIX.md at origin/claude/work-ledger; re-run the two mutants and the replay from docs/queue/QUEUE-LEAN-FIX/.
2026-12-09 02:19 UTC: page script identical to QUEUE-LEAN-FIX/due-after.py (53 lines); replay re-run whole with the page's script at cc5271a2b: 265 of 265 claims OK, 4 of 4 stall resumes listed stalled (raw in docs/queue/QUEUE-LEAN-FIX-REVIEW/). Next: the four mutants on a detached scratch worktree at 9c13d8d33, then extra fail-open probes (queue-file listing without a closing time, an unknown state word, a malformed row line).

## Findings

Reviewed: `docs/design/queue-lean.md` at `origin/claude/work-ledger` `cc5271a2b` (last changed by QUEUE-LEAN-FIX at
`e9e1b3d6d`), `docs/queue/QUEUE-LEAN-FIX.md` and its raw rows. The page's script was extracted and run with `python3 -I`;
every mutant and probe is a detached scratch commit, never pushed (`mutants.txt`).

* **B1 closed** (measured): ISO heartbeat, listed `stalled`; space form, `stalled`; no heartbeat line, `stalled`.
* **B2 closed** (measured): no `state:` line, an empty file, and `state: \`started\`` each list the row as `check`, exit 1.
* **Replay re-run whole** (measured, 2026-12-09 02:17 UTC, 102 s, 6 in parallel, `TZ=UTC`): the same 265 claim commits
  (12-06 00:00 to 12-08 23:27) as QUEUE-LEAN-FIX's `claims.txt`: **265 of 265 listed**, every line identical to its
  `replay-new.txt` (status, position, list size); **4 of 4** stall resumes listed `stalled`.
* **Independent check** (measured): at `cc5271a2b`, 02:30 UTC, the script's 13 rows equal those of a separate scan
  written for this review from the procedure (rows with no status file or `started`, held, local and the owner's left out).
* **Nothing else in the page changed** (read, `git diff 9c13d8d33 cc5271a2b`): the header's date, option 1's text, the
  replay's rerun table, the script, N1 and N2 corrected in place with the old figures kept, one paragraph for the owner;
  each follows from B1, B2, M1, N1 or N2. The page's script is byte-identical to `QUEUE-LEAN-FIX/due-after.py`.
* **B3, blocker for adopting option 1 as written: a queue file whose listing line is spelled differently is skipped
  whole, exit 0** (measured). The script keeps only `` `docs/queue-….md`, closes YYYY-MM-DD HH:MM `` lines. A new
  file listed `closes 12-12 23:59 UTC` (no year), or `` (closes …) ``, is not read and nothing says so. At 2026-12-10
  12:00, with the 12-09 file listed `closes 12-11 23:59 UTC`, the list is **empty, exit 0**, where the unchanged ledger
  lists 8 rows: by the page's rule, every firing ends "nothing due". The line is hand-written once per new file
  ("A new queue file is added here"), so the form is one edit away; the page's sentence "it can save a read, never
  cause a row to be missed" does not hold for it. Fix: every numbered line of §Queue files that names a
  `docs/queue-….md` without a readable closing time is a `check`, exit 1.
* **Not a finding** (measured, read against step 4): a status file with another state word (`paused`, `resumed`) is not
  listed; the procedure takes a row with a status file only when it is stalled, so the script and the procedure agree.
  At HEAD the state words in use are done, blocked, started, held and open (`PHONE-ROUND-RESUME`, not a row).

Fixtures and limits: one ledger, its history from 12-06; the mutants and probes cover the failure forms named, not
every spelling; recall only, the script written after the history it replays.

## Result
* **Verdict**: B1 and B2 are closed (measured, every mutant `stalled` or `check`), the replay reproduces whole (265 of
  265, 4 of 4), and the page changed only where the review asked. **One new blocker, B3**, of the same kind: a queue
  file listed in another spelling is skipped silently, which can make the list empty and end every firing.
* **Fix loop**: QUEUE-LEAN-FIX-2 and QUEUE-LEAN-FIX-2-REVIEW appended beside this row in `docs/queue-2026-12-05.md`
  (the second and last round, `docs/agents/reviews.md`).
* **For the owner**: the two holes the first review found are closed: a row someone abandoned is listed whatever date
  form its file uses, and a broken file makes the script say "read everything" instead of going quiet. Rechecked on all
  265 rows taken in the last three days and the 4 resumed ones: none missed. One more hole of the same family turned
  up: the script learns which queue files are open from one hand-written line each in the coordination page; if that
  line is written a little differently (a date without the year, say), the script ignores the whole file and, when
  nothing else is due, tells every worker "nothing due" while that file's rows wait. No such line exists today. The fix
  is a few lines (an unreadable line means "read everything"), queued with its review. The proposal stays yours to accept.
