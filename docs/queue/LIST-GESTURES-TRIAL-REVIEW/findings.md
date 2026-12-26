# LIST-GESTURES-TRIAL-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of LIST-GESTURES-TRIAL (by 6ViPwRaH): `claude/list-every-gesture`
`26339e87c`, draft PR 951, `docs/design/evidence/list-every-gesture.md` §10–§12. The reviewer wrote none of it. Rig not rerun.
Reviewed 2026-12-26.

## What holds

* **Pre-registered before the first counted row.** §10 pushed at 12:44:09 UTC (`9920ce10d`), its amendment at 12:52:38
  (`ab5992449`, GitHub's push record for the branch); the first counted visit started 12:52:39 (`t` of the first row of
  `rows/gestures.jsonl`, taken before the visit in `run.mjs`). One second, but before. The pilot's 9 rows (12:37–12:44) are
  kept and not counted.
* **The rows are what §10 says.** Set 1: 5 arms × 3 cells × 2 links × 4 rounds = 120; set 2: 3 × 2 × 2 × 4 = 48; set 3: 2 × 1 × 2 × 4
  = 16. Arms in Williams order by `lab/order.mjs` each round (5 arms, period 10 rounds, so 4 rounds are not balanced: m4). No
  VOID, no error, no missed step.
* **Every wait in §11's table recomputes** from the raw rows with an independent script (`recompute.py` here, not
  `gestures.py`), to the millisecond but rounding; so do the ratios (W ÷ S 2.17–3.06 at the stops of RUN, FLICK, JUMPS;
  S ÷ A4 0.84–1.00 but r150 FLICK 1.36; N ÷ W on the forward jump 0.87, 1.27), frames for nothing, frames twice from the
  page and the page's bytes up.
* **§8 is corrected in place**, not dropped, as CLAUDE.md asks.
* **New only's page key.** `downloader.test.mjs` passes; the two mutants the page names fail it (the filter removed; the
  empty-list return removed). A third survives: m3.

## B1 (blocker): the turn's "loss" is the cell's measure, not the list's

`run.mjs` `CELLS.TURN` is `path: [up(0, 24), up(17, 23).reverse()]`: two gestures, the second started **after 24 is shown**.
So each arm turns at a different time: S waits 2.4–5.9 s at 24 (median 4 028 ms r40, 4 575 ms r150), W 1.2–1.8 s
(1 345, 1 763). S's extra 2.6–2.8 s at 24 is what lands 15–17 before it turns back. §11 compares only the second stop's wait
and concludes "on r150 TURN both lists lose to what ships: 1.3 s against 4 ms", with a theory (the list ranks frames
ahead before those behind) that the rows do not isolate.

Measured from the same rows, from the gesture's first input to 17 shown (`stepAt[-1] - gesturesAt + steps[-1]`), median of 4:

| link | S | W | LA |
| --- | ---: | ---: | ---: |
| r40 | 10 169 | **7 487** | 8 592 |
| r150 | 10 717 | **9 281** | 8 735 |

The whole list reaches 17 sooner than what ships on both links, and shows 24 at the first stop 2.6–2.8 s sooner. The
rows do not show a turn on which a list loses. What is not known: whether a reader who turns back **at the same moment**
under both (a turn on the clock, not on the stop) waits longer under the list. §11's "Found, not predicted", the verdict's
"loses one cell ... which the design must answer before the list is adopted", §12's "One thing is worse with any list ...
must be fixed", the line in `docs/transport/design.md` ("but 1.3 s against 4 ms at a turn on r150") and the row's Action
(the r150 turn loss as LIST-PROPOSAL's first line) all rest on it. The same confound runs in JUMPS (each step waited for)
but there it favours S, so W's wins at the jumps stand.

*Fix:* LIST-GESTURES-TRIAL-FIX, appended.

## Minors

* **m1.** Measures named in §10 and not reported in §11: the relay's client→server tally on the thin link. It shows
  something §11 should say: S overflowed the 256 kbit/s upstream queue in 3 of 4 visits (233–259 packets), W in none.
* **m2.** §11 attributes the misread `session written` tally to "W's rows"; the rows with two sessions are N's (4 of 40). The
  identical tallies in two of them (8 frames, 17 010 257 B, rounds 2 and 3) point at the rig reading a stale log line, not
  at a session overlapping the next visit: the relay is per visit, so a left session carries no bytes into it.
* **m3.** The mutant "a landed frame is not forgotten from `named`" (`named.frames.delete(f.frameIndex)` removed) passes
  `downloader.test.mjs`: the clause has no test, or is not needed. Either test it or remove it.
* **m4.** 4 rounds of a 5-arm Williams design (period 10) is not balanced by position; §11 should say so beside "4 visits a cell".
* **m5.** N's "upper bound on the model's new only" (§10, §11) is **theory** and should be labelled so; §10's prediction 1
  side claim (W's bytes up below S's) is refuted, not "does not" hold; S's frames for nothing are 4–8 "a cell" in set 1
  only (TURN 1–3).

## Verdict

Not ready to merge: B1. The run's other findings stand on its rows: the whole list 2.2–3.1 × sooner than what ships at
a run's, a flick's and a short jump's stop; a tie at a normal scroll and on the thin upstream; new only rejected on a server
that keeps no older list; less arriving tying the whole list but at r40's turn (itself under B1's confound). Fix rows
LIST-GESTURES-TRIAL-FIX and its review appended; LIST-PROPOSAL now needs the fix's review.
