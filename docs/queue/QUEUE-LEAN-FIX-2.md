# QUEUE-LEAN-FIX-2

state: done
started: 2026-12-09 02:40 UTC
heartbeat: 2026-12-09 02:46 UTC
by: mz5rYcxM
outputs: claude/work-ledger: docs/design/queue-lean.md corrected in place (the script, option 1's fail-open sentence qualified, a dated rerun section, a paragraph for the owner); raw rows in docs/queue/QUEUE-LEAN-FIX-2/ (due-before.py, due-fixed.py, mutants.txt, claims.txt, resumes.txt, replay.txt, replay-before.txt, replay-resumes.txt); docs/lines/coordination.md §The week toward V0 (one clause). Still a proposal: no worker, prompt or procedure changed; no PR, nothing merged.
## Resume
Done. Next: QUEUE-LEAN-FIX-2-REVIEW (another session).
2026-12-09 02:40 UTC: claimed (US-ELEMENT-DEMO-MODES was claimed first by another worker).
2026-12-09 02:42 UTC: fix drafted; found the blocker live at HEAD (the client queue file skipped).
2026-12-09 02:44 UTC: probes before and after pushed.
2026-12-09 02:46 UTC: replay whole, both scripts; page corrected.

## Result

* **B3 closed** (measured): the script now takes every numbered line of `docs/lines/coordination.md` §Queue files that
  names a `docs/queue-….md`; a line without a readable `closes YYYY-MM-DD HH:MM` (either date form) prints `check`,
  exit 1. The path pattern accepts any name (it took digits and dashes only). 4 changed lines and the label; 57 lines.
* **The blocker was live** (measured, ledger `06d56efc8`): `docs/queue-client-2026-12-09.md`, listed at 02:35, has
  letters in its name; the old script skipped it, exit 0, leaving its 21 rows out (15 rows listed against 36).
* **Probes** (`mutants.txt`, scratch commits never pushed, `python3 -I`, `TZ=UTC`): no year, 12-09 03:00: before not
  listed exit 0, after `check` exit 1; parenthesis: before not listed, after listed; no closing time: after `check`;
  the 12-09 file without its year at 12-10 12:00: before **0 rows, exit 0**, after `check`, exit 1; all closed at
  12-12 00:00: 0 rows both.
* **Replay whole** (02:43 to 02:46 UTC, 6 in parallel, ~100 s each script): 285 claims 12-06 00:00 to 12-09 02:41,
  **285 of 285 listed**, no exit 1; the 281 before 02:35 identical to the old script's; 4 of 4 stall resumes stalled.
* **The sentence** "never cause a row to be missed" is kept, qualified: a row *of a listed queue file*; a file named
  only in prose in §Queue files, or not at all, is read by neither the script nor the procedure.
* **Nothing else changed in the page** but the header's line, the line count (53 to 57) and the label's width.

Fixtures and limits: one ledger, its history from 12-06; probes cover the spellings named, not every one; recall only.

**For the owner**: the review was right, and the hole had already opened: when the client's queue file was listed this
morning, the script did not recognise its name (it has letters) and quietly left its 21 rows out. Nothing was lost,
because no worker uses the script yet. Now any queue-file line the script cannot read makes it say "check", and the
worker reads everything as today. Rechecked on all 285 claims since 12-06 and the 4 resumes: none missed. The proposal
stays yours to accept.
