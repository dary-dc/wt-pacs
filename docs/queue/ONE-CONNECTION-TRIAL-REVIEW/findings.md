# ONE-CONNECTION-TRIAL-REVIEW: findings

Blind review (this session wrote none of the trial, its port, its advocates' fixes or its page) of
`docs/client/evidence/one-connection-for-both-series.md` on `claude/one-connection-trial` at `fd044a96b` (PR 747, into
`claude/exact-pauses-fill`), by §Reviews of `docs/queue-measure-2026-12-22.md`, 2026-12-23.

## What holds (checked)

* **Pushed first.** The page to §Results was pushed at `af399a59a` at 14:19:27 UTC (the branch's push events); the first counted
  row is 14:20:27. Everything above §Results is unchanged since (`git diff af399a59a fd044a96b`: 83 lines added, none removed).
* **The rows are what the page says.** 288 rows: 3 arms × 2 cells × 4 forms × 12 rounds, the arms in the Williams order of
  `lab/order.mjs` repeated every 6 rounds inside each cell, no error, 73 void (recounted from the rows).
* **The numbers recompute.** `summary.py` rerun on the rows reproduces both committed summaries byte for byte; an independent
  round-paired median with its own bootstrap reproduces the press (LOSS and DEEP18, against PR and REL), J1 (DEEP18, LTE) and the
  first picture (LOSS) to the millisecond. Every figure on the page matches its summary but those in B2.
* **The code.** Only `lab/` and `docs/` change; nothing in `server/` or `client/`. On the branch merged into
  `claude/exact-pauses-fill` in a scratch tree: comment budget ok, every line doc within 12 288 bytes, `check_links.py` the base's
  3 unresolved and no new one, no personal path. `scripts/gate.sh` not run here (no wasm-pack); CI's gate does not run on a PR into
  this base.
* **No arm below its best that moves the verdict.** REL and PR run the pause run's tree and settings; C's three build defects the
  advocates and the pilot found were fixed before the count. The relay's hop is left in C (named on the page; see B1).

## Blockers

**B1, the verdict's scope.** "Building (b) is refuted on all three of the rule's terms" (§The verdict; the row's Result) counts
the first picture against (b), while the page itself reads the first picture's +0.10-0.18 s as "the relay's hop, which a product
(b) would not have". That term is the stand-in's, not the design's. J1's cost is the briefed design's ("first in line" held after
the reader leaves), and the page then says a product ranking the shown slice's ask above that frame "would be a different design,
owing a trial of its own": an open question with no row and no reason none is owed (§Rules: "Open" and "noted" are not actions).
What the rows do carry: **the press term alone refutes (b), in any ranking of the jump.** C ties PR on LOSS (+375 [−93, +656]) and
DEEP18 (+3 [−395, +109]); with the hop's cost taken as its first-picture cost against PR on the same cell and subtracted (derived:
LOSS +375 − 182 = +193 [−275, +474], DEEP18 +3 − 102 = −99 [−497, +7]) both stay ties, and LTE cannot make the rule's two of three.
Fix: the verdict rests on the press (measured tie, derived still a tie without the hop), J1 is the briefed design's further cost,
the first picture is the stand-in's; the variant owes no trial because it cannot change the press term; the same in the plain
words and, via the fix row's Result, the ledger. "Without it C would still fail on the press" gets the derived arithmetic and its
label.

**B2, figures that do not recompute.**
* J1 on LTE against PR is quoted "+378 [+253, +442] (n 7, with the top-up)". The summaries: counted +116 [+95, +327], n 4
  (`one-connection-1223-vs-PR.txt`); with the top-up +134 [+95, +327], n 5 (`…-with-lte-topup-vs-PR.txt`). +378 is C against REL
  (n 5, [+108, +442]); +253 appears in no summary.
* "The derived 0.94, 0.85, 0.34 and 0.19 s hold on DEEP18, LTE and CLEAN": measured against PR, DEEP18 0.82, LTE 0.12, CLEAN 0.13;
  LTE's interval excludes 0.34. It holds on DEEP18 only, roughly on CLEAN; LTE is under it.
* For the owner, "waits 0.4 to 1.3 s longer": against PR the rows give 0.12 to 1.35 s (LTE and CLEAN 0.1, DEEP18 0.8, LOSS 1.3).

## Minors

* **m1, voids by arm.** Not given but for LTE X: REL 19, PR 33, C 21 of 96. PR voids more. Its voided presses do not differ from its
  kept ones (LOSS X: 1 212-1 320 ms voided against a kept median of 1 259), so no sign of bias. Give the per-arm counts and that check.
* **m2, bytes sent twice under C.** "One view frame (0.46 MB) … in at least half of C's X visits on every form": LOSS 7 of 11,
  DEEP18 9 of 12, CLEAN 6 of 10, LTE 1 of 3. Up to three frames (1.39 MB) were sent twice, not one.
* **m3.** "Measured … 14:20 to 14:45 UTC": the last counted row is 14:47:45.
