# ROUTE-A-PHONE-COST-REVIEW: findings (2026-12-27)

Blind review of `claude/page-whole-phone-results` at `67de9fc777` and `docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md` at `d10fc6d1da`.
This session wrote none of the kit, the protocol or the sitting. Every number below is **measured** in the sitting's rows unless
labelled **derived**; recomputed by this row's own scripts, `tools/recheck.py` and `tools/samples.py` (not the sitting's `summary.py`),
over `docs/phone-rows/raw/2026-12-27/route-a-cost/` (`rows.jsonl`, and `visits.tar.gz`'s `route-a/`: each visit's `samples.jsonl`,
`visit.json`, `dialog.txt`, `relay.log`, `listening.json`, `netdev-*.txt`, and the server's `server.out`).

## Checked, and holds

1. **Order.** `1458f17e7d` reached GitHub at 15:12:35 UTC (the branch's activity: `branch_creation`), the record's protocol
   commit `039d197cd4` at 15:12:22; the first counted visit's `t0` is 15:32:28 UTC. The uncounted passes ran 15:08–15:09 and
   15:31 (the dialog pair). `git diff f5e9c9d84 1458f17e7d`: the evidence page gains one paragraph (the dialog) and `run.sh`
   `leftover_dialog`; §The decision, its three bounds and §Theory are unchanged. `1458f17e7d..67de9fc777` corrects one clause
   of that paragraph in place ("(c) in none" → two), marked as corrected after the run.
2. **Every median, range and paired ratio** of the record's two tables and of `summary.txt` recomputes to the printed
   figure (peak 751.24 / 738.92 / 852.87 / 568.06 MiB; (a)÷(c) 0.897 (0.846–0.933) peak, 0.934 (0.882–0.986) processor;
   (a)÷(d) 1.331 (1.306–1.374), 1.834 (1.714–1.909); (a)÷(b) 1.013 (0.991–1.184), 1.005 (0.942–1.063); (a)−(b) at peak
   121, 53, 2, −7, 6, 10, 47 MiB). Each visit's `peak_kb` is the largest of its own samples summed over its `names`.
3. **The arms, by the server's log.** `server.out` has 28 `session opened` lines and no WebSocket session: in each visit's
   window exactly one, `wt-pacs/1` for every (a) and (d), `h3` for every (b) and (c), each peer the phone. Each (a) visit's
   `relay.log` opens one session and its app holds a second TCP listener beside 47200; no (b) visit has either.
   Over Wi-Fi: every visit's `wlan0` bytes ≥ 1.04 × the series, no other interface but `lo` moved. 28 of 28 exact
   (56 of 56 by digest in each page visit; Compose's `verdict.mjs` pass in 7 of 7). No kill.
4. **The dialog, by round.** `dialog.txt` is `closed_by_backs=1` in exactly the seven visits the record names: (a) in 1, 4, 5, 7;
   (b) in 3; (c) in 3 and 7 (each first in its round, after the previous round's last visit, Compose). Route A after
   Compose (rounds 1, 4, 5, 7) against its other rounds (2, 3, 6), medians: peak 756 against 749 MiB, after 15 s 639 against
   642 MiB, processor 7.85 against 7.75 s, first picture 395 against 393 ms. *Measured:* no effect visible at 4 against 3 visits;
   nothing smaller than the rounds' own spread is claimed.

## B1. The (a) − (b) reading at peak is the sampler's, not the relay's (blocker on the record's words, not on the decision)

The record reads "(a) − (b) at peak ... the median, 10, is under the predicted 20, three rounds are over it", and says the
sampling "may be part of (a) − (b)'s spread; not tested". The rows test it:

* In 27 of 28 visits the peak is the reading **after** the fill: 0.8 to 4.0 s after the visit's end (`t1`), never inside the fill.
  It is a transient about 100–127 MiB above the 15 s plateau, seen by one reading and gone by the next (e.g. (a) round 2:
  563, 781, 669 MiB at 3.9, 6.2, 8.3 s).
* **(b)'s round 1** is the one visit whose readings fell either side of it: 659 MiB at `t1`, then 641, 641. Its peak − after
  is 22 MiB where every other visit of every arm has 90–127. So the 121 MiB of round 1 is (b)'s missed transient. Rounds 2
  and 7 ((b) 727 and 713, against (a) 781 and 760) are the same transient read at a different height.
* So a sampled peak resolves about a 100 MiB transient by one reading: it cannot judge a 20 MB prediction, nor whether 0.897
  sits inside or below the predicted 0.9–1.2.

**Fix (text only):** the record's sentence on (a) − (b) at peak and the sampling bullet, corrected in place, the old words
quoted: the prediction is neither met nor refuted by this sampling; the reading after 15 s, (a) − (b) median 7 MiB (−2 to 48
by round), is the resolved one, with its own spread named; 0.897 against 0.9 is inside the sampler's error. Appended as
ROUTE-A-PHONE-COST-FIX and its review; ROUTE-A-PHONE-COST-JOINED waits on that review.

## The brief's question: can a peak read every 2.2 s over a fill of about 2 s carry the memory bound?

*Measured:* readings 1.78 to 2.46 s apart (median 2.18); one reading or none inside each fill ((a) 4 of 7 visits, Compose 0 of 7);
the peak is a post-fill transient caught once. *Derived:* a sampled peak only under-reads. An under-read denominator
((c) or (d)) raises the true bound, so only (a)'s own miss can hide a breach: (a)'s true peak would have to exceed its
highest reading by 1.5 × (c)'s sampled peak − (a)'s, **474 to 576 MiB by round**, or 2.5 × (d)'s − (a)'s, **633 to 684 MiB**.
The largest rise seen between two readings of any (a) visit is 267 MiB (5-relay: 484 to 751) and the transient's height above the plateau
106–127 MiB. **Yes, it carries the two bounds** — a miss of four to five times the transient seen would be needed — with that
derived margin, not a measured peak. **No, it does not carry** (a) − (b) at peak or the 0.9 edge (B1). Deciding those needs
a denser reading of the arm's processes over the fill and the 5 s after it; nothing asks for it before the next phone sitting
that judges (a) − (b), so no fix row is appended for the sampler.

## Minors

* m1. The record's bytes column gives Compose 1.33 alone; its rounds run 1.22 to 1.56 (`summary.txt`), the only arm whose
  bytes vary. Give the range (the owner's rule on bytes quoted as sent per byte needed). Gathered with B1's fix, no row of its own.
* m2. "a visit has at most one reading inside its fill and a short peak can be missed, in any arm": true, but the peak the
  table quotes is after the fill, not inside it (B1).

ready to merge: no — B1 first (ROUTE-A-PHONE-COST-FIX, then its review). The branch `claude/page-whole-phone-results` at
`67de9fc777` itself has no blocker: its protocol, `run.sh` change and correction are as the record says.
