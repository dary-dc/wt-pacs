# ROUTE-A-PHONE-COST-FIX-REVIEW: findings (2026-12-27)

Blind review of `207e9c8782` on `claude/work-ledger` (`docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md` §Results), against
ROUTE-A-PHONE-COST-FIX's brief and plan. Nothing run on a phone. Every new figure recomputed by `tools/recompute.py`
(written here; the review's `tools/` read, not run) over `docs/phone-rows/raw/2026-12-27/route-a-cost/visits.tar.gz`
(`route-a/`, whose `rows.jsonl` is byte-identical to the committed one).

## What changed

`git show 207e9c8782`: one file, 12 lines in, 4 out: the (a) − (b) at peak line, the bullet *The peak is a sampled one*,
and Compose's bytes cell. Nothing else of the record moved; no later commit touches it or its raw rows.

Old words quoted verbatim, checked against `207e9c8782^`: "the median, 10, is under the predicted 20, three rounds are
over it" and "so a visit has at most one reading inside its fill and a short peak can be missed, in any arm. This may be
part of (a) − (b)'s spread; not tested" ✓.

## Each new figure, recomputed (measured, from the rows)

| record says | recomputed | |
| --- | --- | --- |
| (a) − (b) at peak by round 121, 53, 2, −7, 6, 10, 47 (unchanged) | 121, 53, 2, −7, 6, 10, 47 | ✓ |
| after 15 s, (a) − (b) median 7 MiB, −2.7 to 48.4 | 30.7, 48.4, −2.7, 3.4, 7.1, 0.4, 31.1; median 7.1 | ✓ |
| peak − after 90–127 MiB in every (a), (b), Chrome visit but (b)'s round 1 (22) | 90 (Chrome r3) to 127 ((a) r6); (b) r1 22 | ✓ |
| (b) r1's readings either side of the transient | 659 at `t1`, then 641 | ✓ |
| peak read 0.8 to 4.0 s after `t1` in 27 of 28 visits | 27 of 28 ((b) r1 at `t1`); Chrome r3 0.8, Compose r5 and r6 4.0 | ✓ as a position, see m1 |
| margin for 1.5 × Chrome 474–576 MiB (derived) | 501, 474, 496, 576, 554, 503, 519 | ✓ |
| margin for 2.5 × Compose 633–684 MiB (derived) | 640, 660, 664, 679, 660, 684, 633 | ✓ |
| largest rise between two readings of an (a) visit 267 MiB | 267 (r5: 484 → 751), excluding each visit's first reading, taken before the app's processes exist (0 → 541–599) | ✓ |
| Compose bytes 1.33 (1.22–1.56) | `summary.txt` 1.33 (1.22–1.56); wlan0 receive 82.7–105.9 MB against (a)'s 70.8–71.1 MB at 1.05 gives 1.22–1.56 (derived) | ✓ |

The fix's plan items hold: no sentence reads (a) − (b) at peak against the 20 MB prediction; 0.897 against 0.9 is placed
inside the sampler's error; the bounds are carried by the derived margin, labelled derived; the tables' figures stay (the
bytes cell gains its range only, which m1 of the review asked for).

## Blockers

None.

## Minors

* m1. "the peak quoted is a transient after the fill, not inside it, in 27 of 28 visits read 0.8 to 4.0 s after the fill's
  end and gone by the next reading" counts Compose's seven visits as transients. They are not: Compose has no fill
  (`fillMs` absent), its peak is 0–19 MiB above its 15 s reading and falls 0–7 MiB at the next one; the same bullet's next
  clause and the fix's own Result already narrow the transient to (a), (b) and Chrome. Measured: the transient is in 20 of
  21 visits of those three arms, read 0.8 to 2.9 s after `t1`, falling 82–115 MiB by the next reading; 27 of 28 is the
  peak's position after `t1`, all four arms. Replacement words: "in 20 of the 21 (a), (b) and Chrome visits the peak quoted
  is a transient read 0.8 to 2.9 s after the fill's end and gone by the next reading". No number of the decision or the
  bounds moves (Compose's flat peak is the well-read denominator). A wording minor for the gathering row (this file's
  rule); ROUTE-A-PHONE-COST-JOINED writes from the record and should not carry "27 of 28" as transients.
* m2. "the fill's end" is `t1`, the visit's end as the kit records it; the findings say "the visit's end (`t1`)". Same
  instant on this kit (`samples.py` takes the fill as ending at `t1`); no change asked.

Fixtures: one S23, one series (56 frames), one 5 GHz Wi-Fi, one day, cold visits, memory read about every 2.2 s; the
loopback WebSocket arm; Compose a trial, not a whole viewer.

ready to merge: `claude/work-ledger`, `207e9c8782` (the record, already on the ledger; nothing to merge), and, as the
first review found, `claude/page-whole-phone-results`, `67de9fc777`. Not merged.
