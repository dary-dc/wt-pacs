state: done
started: 2026-12-06 07:37 UTC
heartbeat: 2026-12-06 07:38 UTC
by: PjfqEBG7
outputs: findings in this file (read at claude/exact-race-run 3aa0d7bcc: the fix's 063f6351a and 7f1142621; work-ledger 1be48dd27); nothing merged, nothing pushed to the run's branch
## Resume

Done. No blocker, so no second round. Nothing left for this row.

## Findings (blind: this session wrote neither the race, C, the run, its review nor the fix)

**Checks that hold** (*measured* by this review unless said):
- `python3 race.py` over the six race files (`race-{18m-46-20,18m-46-800,103m-46-20,103m-92-20,103m-46-360,103m-46-5}-1206.jsonl`)
  at `3aa0d7bcc` regenerates `rows/race-1206.race.md` **byte for byte** (`cmp`); `race.py` and the table last changed at `682161e6f`.
- **B1 closed.** README §The race in plain words and `EXACT-RACE-RUN.md`'s plain words now state the one resolved delay: the table's
  103 Mbit/s 46 ms 360 ms, during · 2, view done C - A **+37 [+28, +68]**; it is the only view-done interval wholly above 0 in the
  table. Both corrections labelled, the old words quoted. No other sentence in the README, the line doc or the status file still says
  the view was never later (grep for "not delayed", "never slower", "never later": only the labelled quotations and the status
  file's "never later by more than 37 ms", which is true).
- **M1 closed.** RTT + F / R = 0.046 + 0.167 = 0.213 s, 1.28 times F / R (*derived*, re-done); 252 / 213 = 1.18; the bar at
  18 Mbit/s 800 ms, during · 2, is 20 % of A's 1947 ms = 389 ms and the interval -54 [-616, -4] misses it, so the verdict is
  *not decided* under either reading. The README now says the correction decides whether cells 4, 7 and 8 count and was written after the rows.
- **m1.** `race-18m-46-20-loss1-cut-1206.jsonl` re-counted: C's six loads of rounds 0-2 all "timed out"; rounds 3-4's four C rows are
  `browser.newContext ... closed`; A arms' loads in rounds 0-2: `pauseIw` 6 of 6, `base` 5 of 6 (round 2 at rest `page.evaluate ...
  closed`): 11 of 12, as corrected.
- **m2, m3.** The table's wire / floor at rest, press 2: A 1.18 / 1.01 / 1.18 and C 1.06 / 1.02 / 1.30 on the 20 / 360 / 5 ms queues;
  92 ms A 1.44, C 1.42, `base` 362.6 / 259 = 1.40. The corrected figures match.
- **m4.** The note beside the table is true: no *pass* row has a view-done interval wholly above 0.
- No claim moved beyond the findings, but n2 below; REDIAL's later edits to the README (`3aa0d7bcc`) touch only the loss paragraph
  and are its own review's.

**n1 (nit): "0.2 to 1.0 s sooner on three links" undercounts by the document's own rounding.** On the counted cells the view
finished resolved sooner by 0.21 (103/46/20), 0.22-0.24 (103/46/5), 0.75-0.97 (18/46/20) and **0.196 s** (18 Mbit/s 46 ms 800 ms,
during · 1, -196 [-204, -190]) s: four links at one decimal, three only if 0.196 is read as under 0.2. It understates C's benefit,
not its cost, so it moves no verdict. Optional: "on four of the five counted links".

**n2 (nit): one unlabelled change.** The loss paragraph's "then a second session idle until the relay's 30 s timeout" became
"ended 30 s later, at the relay's idle timeout" without the *corrected* label. It drops an unshown claim (the review's M2) and moves
no number; REDIAL has since rewritten that paragraph.

## Result

EXACT-RACE-RUN-FIX reviewed blind: B1 and M1 closed as the findings asked, both labelled in place with the old words quoted; m1-m4
re-counted and re-computed from the rows and the table, all match; the race table still regenerates byte for byte from the six files;
no other claim moved. **No blocker**; two nits (n1: the view sooner on four counted links, not three, at one decimal; n2: one softened
sentence unlabelled). Fixtures as the run's: one 4-core cloud host, headless Chromium, the userspace link, `dbts_b1` with its view at
Q 8 G 1; this review ran no load and no gate (text only, no code touched by the fix).

In plain words, for the owner: the race's report had told you the shared line (C) never slowed the rest of the series; on one simulated
link it did, by four hundredths of a second, and the report now says so where you read it. It also now says that one check of the test
machine was reinterpreted after the runs, that this decides whether three of the five links count, and that the conclusion, not decided
yet, comes out the same either way. I re-checked every corrected number against the raw rows and rebuilt the results table exactly.
The only slip left is in C's favour: the rest of the series finished sooner under C on four links, not three. No decision is asked of you.
