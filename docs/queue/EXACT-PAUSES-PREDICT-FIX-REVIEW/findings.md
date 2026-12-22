# EXACT-PAUSES-PREDICT-FIX-REVIEW: findings

Blind review (§Reviews, `docs/queue-measure-2026-12-22.md`), 2026-12-22, of EXACT-PAUSES-PREDICT-FIX's commits on `claude/work-ledger`:
`ecc286040` (`docs/queue/EXACT-PAUSES-FILL/predictions.md`), `ade47a804` (EXACT-PAUSES-FILL's brief), `03977968e` (`docs/lines/client.md`).
Read as the diff `0a45b742e..ecc286040` against `docs/design/exact-behind-fill.md` at `050087d5b` (*D*) and
`docs/transport/link-ceiling.md` at `708615b98` (*LC*), and against `docs/queue/EXACT-PAUSES-PREDICT-REVIEW/findings.md`.
Nothing built or run; every number below is recomputed here (**derived**) from the line cited. Rates are the forms' (LC:78-82):
LOSS 2.5, DEEP18 2.25, LTE 6.25, CLEAN 11.25 MB/s; F = 2 148 202 B (D:74).

## Closed

* **B1, closed.** DEEP18's bytes sent twice under P with R: 4 × (46 + 27) ms × 1.125 MB/s = 0.329 MB; 11 × (46 + 294) ms × 1.125 MB/s
  = 4.21 MB; and 1.87 s × 2.25 MB/s = 4.21 MB, the same arm's time cost. The page now gives 0.33-4.2 MB, the arithmetic shown, the first
  wording quoted. LOSS's 0.34-2.2 MB rechecked (4 × 67 ms and 11 × 160 ms at 1.25 MB/s; q = 300 kB ÷ 2.5 MB/s = 120 ms). Under D's 5.1 MB.
* **B2, closed.** P with B's refill end is a new row: P's +0.04 to +0.93 s (D:41-42, +932 ms) plus B's 0 to +0.11 s (D:95, +13 to
  +108 ms) = +0.04 to +1.04 s; labelled derived from two bounds, their adding theory; refuted earlier than the release or later by over
  1.8 s (P's 1.5 s plus B's 0.3 s, as the rows above it). Every §5 arm now has a refill prediction.
* **m1, taken.** E is named the page's own derived bound (press less the press with the fill over, LC:147), tighter than D:113's
  1.3-1.7 s excess; first wording quoted.
* **m2, taken.** W = one BDP in the pipe plus the queue, the queue from one BDP to 294 ms (D:51) capped by the form's, arithmetic shown.
  Recomputed: BDPs 100, 103.5, 237.5, 22.5 kB; 294 ms of queue 735, 661.5 kB, 1.84, 3.31 MB; caps 300 kB, 1.8 MB, 4.95 MB, 450 kB.
  W: LOSS 200-400 kB, DEEP18 207-765 kB, LTE 475 kB-2.08 MB, CLEAN 240 (BBR's initial window, LC:428, above 2 BDP's 45 kB)-473 kB.
  All match. Moved numbers, (F − W) ÷ rate: DEEP18 0.615-0.863 s, LTE 0.012-0.268 s, CLEAN 0.149-0.170 s, LOSS 0.699-0.779 s:
  the page's 0.61-0.86, 0.01-0.27, 0.15-0.17, 0.70-0.78. DEEP18's refutation −0.31 s is half its lower end as LOSS's −0.35 is half
  0.70 (0.305, rounded away from zero). P with R's ranges rest on P with B's upper end, unchanged: −0.65 (0.78 − 0.13) and −0.71 s
  (0.86 − 0.15) still hold. LTE read-ahead's refutation is rewritten, not only recomputed: the first one ("median above −0.03 s")
  would have refuted a result inside the corrected range, so the change is the one the moved number forces; first wording quoted.
* **m3, taken.** "about 1.9 MB" (D:72-75), first wording quoted; the LOSS P row's label now "D 1.9-5.1 MB".

## Nothing else changed

The diff touches only the hunks above and a dated correction note under the page's head. `ade47a804` replaces `0a45b742e` by `ecc286040`
in EXACT-PAUSES-FILL's brief, first commit quoted, one line. `03977968e` changes the client line doc's dated line only. At this reading
(22:00 UTC): `docs/queue/EXACT-PAUSES-FILL/` holds only `predictions.md`, no EXACT-PAUSES-FILL status file, no `claude/exact-pauses-*`
branch on origin: the predictions still precede any run.

## Minor (no blocker, no action)

* **n1.** The correction note says "read 22:00 UTC"; `ecc286040` was committed at 21:55:25 UTC. The fact it states (no run, status
  file or branch) held at 21:55 and holds at this review's reading, so the predictions' standing is unchanged; nothing to fix.

## Verdict

Ready to run: `claude/work-ledger`, `ecc286040`. B1 and B2 closed, m1 to m3 taken, every moved number recomputed, nothing else changed.
Nothing to merge (ledger only); no fix rows. EXACT-PAUSES-FILL's needs on the prediction side are met.
