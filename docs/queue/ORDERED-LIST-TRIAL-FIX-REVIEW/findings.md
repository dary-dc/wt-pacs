# ORDERED-LIST-TRIAL-FIX-REVIEW: findings

Blind (this session wrote none of the trial, its review or its fix). Reviewed `claude/ordered-list-trial` at `44aaa7deb7`
(PR 1109, draft into `claude/ordered-list`), `docs/transport/evidence/list-against-today.md` §4–§6, against
`ORDERED-LIST-TRIAL-REVIEW/findings.md` and the fix's brief. Nothing run in the lab; nothing merged.

## What was checked, and what held

* **The addendum before the rerun's first row (read, GitHub's branch activity):** §6 (cells, stop rule, predictions) and
  `against-today-rerun.sh` are in `cc51ca84de`, pushed 2026-12-31T20:11:06Z. The first rerun row is stamped
  20:17:45.819Z; the first commit carrying rows is `f542a86de1`, pushed 20:28:05Z. Holds.
* **The rows recomputed (measured, by this review's own script):** [`recheck.py`](recheck.py), output
  [`recheck.txt`](recheck.txt). It reads VOID afresh from each row's relay line (p99 lateness over 1 ms, the trial's
  rule), not from the row's `void` field, and agrees with it on all 54 rows. Rounds 200–205; T-cubic VOID 17 of 18
  (FLICK 6/6, OPEN-SCROLL 6/6, SMALL 5/6); D-cubic 8 of 18; f20 SMALL T 4, TS 2, D 5 of 6. Counted pairs: none at c725,
  f20 TS − T 2, f20 D − T 0. T-cubic's p99 median 1.53 ms (0.66–2.74), D-cubic's 0.86 (0.33–2.38). FLICK with VOID back
  (derived): median −343, mean −345, t95 [−353, −337] over 6 pairs; T-cubic 753–766 ms, D-cubic 407–429. Every figure
  of §6's Results recomputes.
* **Seeded and interleaved:** the arms' order changes by round (`order(UNITS, k)` in `against-today.mjs`), as in §1.
* **The stop rule as written:** after 6 rounds, 17 of 18 is past one in four; the runner's `verdict` checks the same
  and the rerun stopped after round 205. The page names the lateness, writes FLICK (and OPEN-SCROLL) **not measured**,
  and §5, the Result and the plain-prose paragraph say **provisional**. No new VOID rule was written. Holds.
* **m1–m5 closed in the page's words:** m1 (§2's correction: nothing at c725 or f20 under one in ten, with the VOID-back
  sensitivity); m2 (SMALL's 2 and 4 pairs said, marked short of `n`, §5's 0.8 s said to stand on 4 pairs); m3 (T named
  as the release with the trial's flags, its default `bbr`); m4 (pushed 02:51:00, `598aff2a70`, first visit 02:51:06);
  m5 (prediction 2 held on the means and on every step after the first two, the short steps named). Each holds.
* **Nothing outside the brief changed:** `b867763911..44aaa7deb7` touches the page, the rerun script, its rows and
  reader output, and two lines of `docs/lines/transport.md`.
* **Gate:** `check_links.py` reports 5 unresolved here and 5 at `b867763911` (rerun by this review); the two in this
  page are its old text. CI did not run (the PR's base is `claude/ordered-list`).

## Minor (for the row that gathers this queue's minors; not a blocker)

* **m1 · The cause is wider than Cubic's queue.** §6 says *"The relay cannot carry Cubic's queue at c725 under today's
  server."* In this container the relay was late on every arm, including those with no Cubic and no deep queue
  (measured, [`lateness.py`](lateness.py) on both rows files, [`lateness.txt`](lateness.txt)):

  | arm, link | trial (rounds 0–10): p99 median, VOID | rerun (200–205) |
  | --- | --- | --- |
  | T-cubic c725 | 1.01 ms, 52/99 | 1.53 ms, 17/18 |
  | D-cubic c725 | 0.63 ms, 14/99 | 0.86 ms, 8/18 |
  | T f20 | 0.54 ms, 9/99 | 1.27 ms, 4/6 |
  | TS f20 | 0.51 ms, 9/99 | 0.99 ms, 2/6 |
  | D f20 | 0.51 ms, 14/99 | 1.13 ms, 5/6 |

  T-cubic is the latest arm in both runs, so Cubic's queue is a cause; but the rerun's container ran the relay about
  twice as late as the trial's on f20, so the rerun alone does not show that the relay cannot carry that queue on a
  quieter host. The stop rule's outcome does not move (it fires on either reading). The page should say the rerun's
  container was slower on every arm, and the owner's choice should read: a kernel link emulator, **or** the same relay
  on a host that is idle and as quick as the trial's (the trial already had T-cubic counted in 47 of 99 visits).

## Verdict

**Holds.** The addendum was pushed before the first row, the rows recompute, the stop rule was applied as written and
its words are on the page, and m1–m5 are closed. The verdict stays **provisional** on the owner's controller check for
FLICK under `cubic-restart` at c725. The one minor above changes a sentence of scope, not a figure or a verdict.

*Fixtures and limits (the trial's):* headless Chromium, the Python relay's simulated links (c725, f20), padded `dbts_b1`
and 600 × 50 kB, one 4-core cloud container, no phone; this review ran nothing but its reader over the committed rows.

## In plain words, for the owner

The fix row did what was asked. It wrote down how the extra test would run and when to give up, and it pushed that
before collecting anything. Then it ran the test and gave up at the point it had promised to. Every number on the page
comes out the same when I count from the raw records with my own script. The question it could not answer is whether
the design still wins on a fast flick when the server uses the older congestion control. The network simulator kept
falling behind, so those runs don't count. The design is still recommended, provisionally on that one check. One
correction: in this second run the simulator was slow on every kind of run, even the easy ones, so "it cannot keep up
with the older control" is only part of the story. A quieter machine might be enough to finish the check. A different
simulator is not the only way.

Owner's decision: accept the verdict as provisional on FLICK under Cubic, or have the check run again, either on a
kernel link emulator or on the same relay on an idle host as quick as the trial's.
