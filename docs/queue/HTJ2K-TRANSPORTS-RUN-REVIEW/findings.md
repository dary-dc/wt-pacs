# HTJ2K-TRANSPORTS-RUN-REVIEW: findings

Blind review (queue-measure-2026-12-22.md §Reviews) of `claude/htj2k-transports` at `1c5d953ea` (PR 603, draft):
`docs/transport/evidence/exact-frames-under-loss.md` §11, its rows `lab/htj2k-transports/rows/counted/` and the build.
2026-12-22, by a session that wrote neither the page, its reviews nor the run. Nothing merged, nothing pushed to the branch.

**Verdict: one blocker (B1), seven minor (m1-m7). Not ready to merge; fix rows HTJ2K-TRANSPORTS-RUN-FIX and its review appended.**
Outcome C on every lossy form stands: B1 changes what the page says about the cells, not the outcome.

## What was checked, and holds

* **The page before the rows** (GitHub's run records). Protocol `97962bda9` pushed 01:58; the pilot amendment `855df79fc`
  and `19613eb90` pushed 05:09:34 and 05:09:43 (their workflow runs 50978362400, 50978385229: `plan.json` `off`, no job);
  the one counted run 50978390648 at `c05f6be2d` created 05:09:46, its jobs started 05:11. No other run had `counted`:
  no counted run was discarded. Every one of the 2 000 rows cites `page: 19613eb90`, `pilot: false`.
* **The rows are what the page says.** 10 forms × 2 runs × 5 arms × 2 kinds × 10 rounds, every cell 10 rounds; per round
  the five plain visits then the five jump visits in the same arm order; each file's ten orders a Williams square (every
  arm at every position twice, every ordered pair adjacent twice). 2 000 distinct seeds. Chrome 158.0.8127.88 on every row.
  Every frame checked exact (16 or 17 per visit; 0 for the 3 failed visits). Check 1: all 800 TCP visits read `bbr`.
  Check 3: H2 `h2` on 400, H3 `h3` on 399 (the 400th is the failed `fetch`), WS upgrade on 400.
* **The numbers recompute.** `recompute.py` (this folder; the reviewer's own code, F, G, J, JF from `lastByte` and
  `askAt`, not the rows' stored metrics) matches every stored metric (0 mismatches) and §11's table **exactly**: every
  median and every verdict letter, by `aa_rule.py --confirm --bar 0.05` on inputs it built itself. Check 2's figures
  (0.98-1.04 / 2.94-3.04 % each way; runs 3.93-4.04 on `b`, 1.01-1.03 on `r`), the busiest core (0.28 over a visit, 1.00
  over a second), the guard p99 (0.31 ms), 0 VOID and 3 failed visits all recompute.
* **The amendment's readings change nothing** (see m6): the 3 failed visits read strict (dropped) give the same verdict in
  every cell they touch; check 4's exclusion of the frame in flight applied to 0 of 400 fetch-arm jump visits.
* **The mutants.** Each mutant job of run 50968349728 succeeded; the logs read `MUTANT ge-r-100: FIRED check 2`,
  `MUTANT await-restored: FIRED check 4`, `MUTANT cubic: FIRED check 1`. Redone here on `checks.test.mjs` (node 22): three
  mutants of `checks.mjs` (check 4's `slice(1)`, `dropRuns`' run join, G's first gap) each fail a test; tree restored.
* **The gate.** `check_links.py` on `1c5d953ea` reports the same 3 unresolved links as on `claude/release-v0`'s tip
  (`docs/av1/queue.md` 180, `docs/cloud-queue.md` 9 and 230): not this branch's. `comment_budget.sh` ok. The rest of
  `gate.sh` was not rerun here, and no gate workflow ran on the branch's commits.

## B1 (blocker): the QUIC arms overflow the relay's queue on about half their packets at 150 ms; the page does not say so

**Measured, from the rows' own relay tallies** (`relay["server->client"].overflowed`, the 100 ms tail-drop queue):

| forms | WT, WT′, H3 | H2, WS |
| --- | --- | --- |
| every 150 ms form | 97-100 % of visits overflow > 5 000 packets; median overflow 0.48-0.52 of the packets offered (≈ 23-26 k a plain visit, against ≈ 24 k sent) | 0-3 % of visits; median 0.022-0.029 (≈ 640 a visit, BBR's startup) |
| 40 ms forms | 15-60 % of visits overflow > 5 000; median 0.00-0.31 | none |

Client→server: no overflow on any arm. So at 150 ms the product's sender (and the H3 arm's, the same quinn `bbr`) offers
the bottleneck about twice what it delivers and the queue drops the rest, on clean forms too; the kernel's `bbr` does not.
The form's model loss (check 2) is right on every arm, because overflow is counted only as offered; but the loss each
arm met is not: about 50 % plus the form's for the QUIC arms, about 3 % plus the form's for the TCP arms.

Why it blocks. §5's premise, "one controller family on every arm", is what §2's first source requires so that a cell
does not "measure the controller". The rows show the two BBRv1 implementations behaving an order of magnitude apart on
the same queue, and §11 attributes F (WT ×1.05-1.23 faster than the TCP arms at 150 ms), G (H3 waits longest at 150 ms;
WT's 150 ms gaps are irregular, per-gap medians 0.16-1.26 s at `c150`, against H2's 0.83-0.90 s but one of 1.28 s) and part of J to the
transports, with no word of it. `design.md`'s new line says "every arm on BBRv1" and "WT fills fastest" unqualified.
At `c40`, WT's jump visits with overflow have J median 2.24 s, those without 1.80 s: overflow adds to J but is not all of
WT's J gap (H2 0.95 s).

Not decided here: whether the overflow is quinn's `bbr` (a port of quiche's BBRv1) or how the relay meets its packets
(for example their burst size on the TUN). The rows cannot tell them apart.

Fix (docs only, no rerun): §11 reports the overflow per arm and form from the rows (the table above, its fixture: the
relay's 100 ms tail-drop queue at 20 Mbit/s); F, G and J's lines say which of their cells the controllers' behaviour, not
only the transport, may explain; *What it does not say* and `design.md`'s line carry it in a clause; the plain-words
paragraph tells the owner the product's sender drops about half its packets at the queue at 150 ms; `design.md` *Open*
gains the question (quinn's `bbr` or the relay), what decides it, and its evidence so far.

## Minor

* **m1, §11's prose against the rows.** WS J is ×0.47-0.98 (`c40` run 2 ×0.984), not 0.96, and also `better` at
  `r3-40`, not only at 150 ms. JF is ×0.78-0.94 (H2 `r3-150` run 1 ×0.935), not 0.92. H3 G holds its band at `b3-150`
  run 1 (×1.026) and `b3-40` run 1 (×0.978), so "misses at every 150 ms form" is per run, not per form. H2 G misses in
  15 of 20 cells, not "about half", and high also at `r1-40` run 1 (×1.109). F's "WS the same" is ×1.12-1.14 at `r3-150`
  against H2's ×1.19-1.23.
* **m2, the jump's cause is theory.** "our server finishes images it has already started sending before it answers" and
  "not a weakness of WebTransport that this test shows" are explanations nobody measured; label them theory, and say that
  WT's J is about one frame's time longer even at `c40` without overflow.
* **m3, the page's head is stale.** Line 3 still says "**Protocol only: nothing here is measured.**", §10 ends "Nothing
  has been run yet.", and §11 sits before §10.
* **m4, a queue-row name in `docs/`.** `docs/lines/transport.md` names "HTJ2K-TRANSPORTS-RUN" (`CLAUDE.md` §Names).
* **m5, `design.md`'s "WT fills fastest".** WT ties H3 on F on every form but `r3-150`; "WT and H3 fill fastest".
* **m6, the pilot amendment went past the timeout.** §8 lets the pilot "set only the visit timeout"; the amendment also fixed
  three readings (failed visits count at the limit, check 4's frame in flight, check 2's per-visit count). Recomputed above:
  none changes a verdict. Say so in §11 in one clause; no change of rule.
* **m7, the forms' order.** §8 orders the forms; the run ran all 20 jobs at once on 20 runners. Harmless (a form is one
  machine and nothing is compared across machines); say it in §11's fixtures.

## Fix rows

* HTJ2K-TRANSPORTS-RUN-FIX: B1 and m1-m7 on `claude/htj2k-transports` (PR 603), docs only, no rerun; by a session that wrote
  neither the run nor this review.
* HTJ2K-TRANSPORTS-RUN-FIX-REVIEW: blind, §Reviews; ends "ready to merge: branch, commit" or, a second round past, `blocked`
  for the owner.
