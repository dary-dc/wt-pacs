# WANT-MESSAGE-TRIAL-REVIEW: findings (2026-12-24, blind)

Read: `claude/want-message-trial` at `35fa2d651` (PR 812), page `docs/transport/evidence/want-on-the-wire.md`, the rows
`lab/want-message/rows/counted.jsonl` (48), against the brief and §Reviews of `docs/queue-measure-2026-12-22.md`.

## What holds

* **Page before the count.** Protocol and margins at `78d35d62e` (04:07 UTC); the counted run that gives the rows started at
  `3f6551917` (04:53). Between them the page changed only by the x amendment, made and dated before the rows; its
  withdrawal after the rows restores the pre-registered ratio and keeps the other as *x taken* in the summary, said on
  the page. The rig's changes in between (when the server's tally is read) are named, and the two set-aside starts too.
* **Rows are what the page says.** 48 rows, 2 links × 3 cells × 2 arms × 4 rounds, none VOID, none failed, arms
  alternating within each link and cell.
* **Recomputed.** `python3 lab/want-message/summary.py lab/want-message/rows/counted.jsonl` reproduces every median, x and
  range in the Results table and every C/A ratio quoted (0.616, 1.112, 2.000, 2.121, 1.842, 1.855).
* **Code.** Under `lab-levers` / `fod/want` and the lab key only; no default moves. The 6 new tests pass (fod 7, planner 27
  with `lab-levers`). Mutants redone: `Want` appending to the walk instead of replacing it fails
  `a_want_replaces_the_last_and_serves_again_what_it_names`; a descending range stepped upward fails
  `a_want_walks_its_ranges_in_order`. Nothing outside the brief changed. The count's client +46 is consistent with the
  diff (client product lines added less the 12 tally lines named).

## Blocker

**B1. C may have lost to its build, not its design; the verdict "§7's withdrawal holds by measurement" is not yet earned.**
The rows (*measured*) do not show "each step's new want re-sent the frames on their way": C's steps run at A's pace
(r40 SCROLL ≈ 0.75–0.80 s) and its re-sends come in bursts, a step over 3 s about every 6 steps (66 in C's 16 moving visits, 3.0–6.9 s, against 10 in A's, all at r150, 3.0–3.4 s; r40 C's 4.4–5.3 s) (5–6 a SCROLL visit,
3–4 a RETURN), each re-writing 9.4–13.1 MB, about 5 frames, at both RTTs alike. That fits (*theory*) what the server holds written
and unacknowledged ahead of the reader at the product's default, quinn's 10 MB send window bounded by the peer's
credit (`docs/transport/link-conditions.md` §9, *read*), not a round trip's bytes, which §7's bound assumed. Two
things C at its best would have, both outside "what the server skips":
1. the server's bytes ahead bounded, by the existing lab levers `--send-window-follows-cwnd` or `--send-window-bytes`
   (`server/src/transport/lab_levers.rs`; §9's lever), so what is written and not yet received is about a round
   trip plus what the lever allows;
2. a client that leaves out of the want the frames whose head has already arrived (the server finishes every stream it
   wrote, `docs/adr/stream-shape.md`), so a frame on its way is not named again.
CLAUDE.md §Measurement: "re-check each loser once for losing to its implementation". Fix row WANT-MESSAGE-TRIAL-FIX.

## Major

**M1. The cause is attributed two ways and neither is checked.** The page says Chromium's credit ("a few frames"),
the Result "the send window". 9.4–13.1 MB a burst is past the 6 MiB credit §9 names as binding in Chromium (*derived*
from the rows: bytes written twice ÷ steps over 3 s). The page should say what the rows show (bursts, their size and
spacing) and leave the cause to B1's rerun, which separates it.

## Minors

* m1. The page's command (`python3 lab/want-message/summary.py`, under *The measurement*) lacks the rows' path the
  README gives; without it the script raises IndexError.
* m2. The client's `ranges` and `sendWant` have no test (lab key only); one test of `ranges` (a descending run, a gap,
  a turn) would cover the wire's form, which the server test covers only from its side.
* m3. The count's "12 of `planner.rs`'s 25 tests": with `lab-levers` the module lists 26 (`--list`); say which build.
* m4. The Resume's times run ahead of their stamps (said in the row's own Resume); nothing on the page.

Not ready to merge (and not to be merged: the brief says so). The verdict waits on WANT-MESSAGE-TRIAL-FIX.
