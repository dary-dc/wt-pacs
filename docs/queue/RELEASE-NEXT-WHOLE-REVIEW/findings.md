# RELEASE-NEXT-WHOLE-REVIEW: findings

Blind review, 2026-12-27, of RELEASE-NEXT-WHOLE (status `by: PQJU2rj4`; this review wrote none of it). Read: the brief,
`protocol.md`, `page.md`, both summaries, `ancestry.txt`, and the rows on `claude/release-next-whole` `e64156c69`
(`lab/release-whole/rows/{cellular,wifi,edge}.jsonl`, 90 + 90 + 18 rows). The numbers were recomputed by the review's own
scripts ([`recheck.py`](recheck.py)), not by `summary.py`. Nothing was run on a link: this is a reading of the rows.

## What holds (checked)

* **The protocol came first.** `91becd76a` (00:34:02 UTC) is on `claude/work-ledger`, and `protocol.md` has not changed since.
  The first counted row is at 00:47:41 (cellular, round 0). The edge round at 00:46 is not counted.
  Harness commits after the protocol: `c080af261` (the refused reader in its own context) and `f19c79f30` (a restart after the fill is
  named, not timed) both land before the first counted row. `81ae02bd3` (a cut-short run resumes) lands mid-run and only skips visits
  already in the rows. None of them changes a read.
* **The rows are what the protocol says.** There are no duplicate (round, arm, cell) visits. The banners read `bbr` for v0 and g13
  (30 each) and `cubic-restart` for next (30) on both links. The visit order of every round on both links equals the seeded Fisher–Yates
  on SHA-256 of `release-next-whole-2026-12-27/<link>/<round>`, recomputed in Python. That includes cellular round 3, which was resumed.
  `void` is set exactly when the relay's p99 is over 1 ms: 1 of 90 cellular, 9 of 90 Wi-Fi, and 17 of 18 edge visits.
* **The ancestry holds.** `git merge-base --is-ancestor` for 972 `26597eb66`, 975 `68364e04b`, 994 `e26bc7383` and 999 `f85ee6319`:
  none of them is in v0, all are in g13 and in next. 959 `50aacdd88` is in next only.
* **Every number in the summaries recomputes** to the millisecond: medians, paired differences and pair counts, per cell, on both links.
  The page's first-picture row (cellular 415 / 405 / 551 ms, Wi-Fi 198 / 220 / 233) is the median of the page's own
  `end.firstPicture` over every cell but refused. It recomputes.
* **The one loss is stronger than stated.** Under `cubic-restart`, the page's first picture is later than under g13 in **25 of 25**
  cellular pairs across the five cells (+71 to +222 ms), not only in the open cell's 5 of 5. On Wi-Fi it is mixed (13 of 22 later).
* **No frame was inexact**, every non-refused visit received 64 frames, no page error was raised outside the refused cell,
  and each restart took 2 sessions. The claims stay inside the fixtures, and the page names its limits and the host's edge.
* **No arm was below its best for this question.** Each arm ran its own default controller, which is what the brief asks.
  The rows do not carry each arm's commit, only the banner (see m3).

## Blockers

None for what the row decides. The page's two words (gather 13 yes, PR 959 yes with its named loss) follow from the rows by the
pre-registered rule.

## Not acted on (rule: "a problem found gets its action the same day")

* **A1. A reader turned away by a full server is stuck, in all three arms.** Measured in 15 of 15 cellular visits and 14 of 14
  counted Wi-Fi ones. The page dials 7 times, throws an uncaught page error ("the downloader failed to start: Opening handshake
  failed."), and never shows frame 1 within 30 s after the seat frees (`afterCloseMs` null every time). The row named it, but it
  appended no fix row and gave no reason why nothing is to be done. **This review appends FULL-SERVER-FIRST-DIAL-WAITS and its review.**

## Minors (for the gathering row; no fix row for these alone)

* **m1.** The page's first-picture row mixes two reads. Its medians are the page's `firstPicture` pooled over the cells, while
  "+136 ms … 5 of 5 pairs (open cell)" is the navigation-to-frame-1 read (`firstMs`) in the open cell. Say which read is which, or quote
  the pooled 25 of 25.
* **m2.** The bytes range. The page's table gives v0 "1.02–1.18" and calls "1.18, on the scroll under `bbr`" the most. But v0's
  cellular scroll median is 1.19, and one g13 visit reached 1.21. The Result's "1.02 to 1.18" needs the same correction.
* **m3.** The rows carry each arm's controller but not its commit. That an arm is the commit named rests on `/tmp/rnw` of a
  container that is gone. A `commit` field per row would let a review check it.
* **m4.** *"Gather 13 has no loss against today on any read here"* is true by the rule, but the Wi-Fi open cell cannot decide it.
  The navigation-to-frame-1 read is +106 ms at the median, worse in 3 of 4 pairs (one pair void), with v0's round 0 at 513 ms.
  The page should say that this read is undecided at the host's edge, rather than "no loss".
* **m5.** `docs/defaults.md` on `claude/release-next` gives `redialMs, tries` as "1 000 ms, 5", but `downloader.js:31` has
  `tries: 6`, which matches the 7 dials counted here. The row noted that #979's new rule is missing, but not this mismatch.
* **m6.** *"`--congestion bbr` takes that cost back without a new build, but it also takes back the gains"* is **derived**. It
  rests on g13 differing from next by the controller only. No arm ran `next --congestion bbr`, and the page should label it as derived.
  FIRST-PICTURE-UNDER-CUBIC-RESTART runs that arm.

## Verdict

ready to merge: `claude/release-next-whole`, `cd94d98ec` (the harness, the rows and the line doc; it changes no product code).
Fix rows appended: FULL-SERVER-FIRST-DIAL-WAITS and FULL-SERVER-FIRST-DIAL-WAITS-REVIEW.
