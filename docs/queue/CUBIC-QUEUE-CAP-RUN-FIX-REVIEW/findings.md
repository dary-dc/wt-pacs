# CUBIC-QUEUE-CAP-RUN-FIX-REVIEW: findings

*This is a blind review, done 2026-12-27 by a session that wrote none of the page, the run, the first review or the fix. What I read: the
fix `639deb690` on `claude/cubic-queue-cap` (its diff from `653d0e691`: `docs/transport/evidence/cubic-queue-cap.md`,
`docs/transport/design.md`, `docs/lines/transport.md`), the first review's
[`findings.md`](../CUBIC-QUEUE-CAP-RUN-REVIEW/findings.md), and the raw rows
`lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` at `639deb690`. I recomputed every number the fix adds with
[`check.py`](check.py), written in this session, which imports nothing from the run or from the first review
(`python3 -I check.py rows-viewer-2026-12-27.jsonl`; its output is in [`check.out`](check.out)). Because I wrote my own, I
did not read the first review's `recompute.py`.*

## Scope of the change

All three files are the ones the brief allows. In the evidence page, every hunk falls inside §The run (lines 201 onward: the
table, the range-rule paragraph, §Why, §Verdict, and §For the owner). The design file changes its one line; the line doc
changes its one entry, and the doc is 12 286 bytes, under the 12 288 limit. I ran `scripts/comment_budget.sh` and the gate's
line-doc step on `639deb690`, and both are green. PR 1045 has no CI run, because its base is `claude/release-gather-13`, not
`claude/release-v0`. I did not run the rest of the gate, since the change is docs only. The later commit `77ced7c30`
(CUBIC-QUEUE-CAP-REWORK-FIX) does not touch the evidence page and has its own review.

## Each corrected number, recomputed (measured: the run's rows)

| claim of the fix | rows |
| --- | --- |
| let-gos R1I · R2I · K1: `Q2` 8/8 · 8/8 · 6/8, `Q3` 8/8 · 8/8 · 8/8; none on K0, WIFI, P30, P50, K01 | same |
| R1I let-go at 0.95–1.90 s (`Q2`), 0.71–5.00 s (`Q3`); misses at 1.26–2.95 × | same (`Q3`'s misses reach 2.53 ×) |
| R1D let-go at 1.09–1.87 s · 1.65–2.31 s | same |
| K1: bottleneck queue p50 0 ms every visit; 13 of 29 · 17 of 26 reads miss; 1.27–1.30 ×; 7.0–8.0 ms over; least 26.2–26.5 ms; margin 6.6 ms; let-go at 2.1–10.4 s | same (`Q2` 2.11–6.28 s, `Q3` 2.10–10.39 s) |
| R2I let-go at 16.50–16.57 s every visit; reads at 1.26–1.56 × | same |
| R2D: no let-go; one miss per arm, 1.25 · 1.27 × | same |
| R2I pause ÷ `C`: `Q2` 1.008 (1.005–1.024), `Q3` 1.012 (0.988–1.025); fill ÷ `C`: 1.013 (1.010–1.020) · 1.011 (1.003–1.014); `Q2`'s pause and fill and `Q3`'s fill slower in every round | same |
| K01: round 1 `Q2` 5 106, `Q3` 4 971 against `C`'s 1 727 ms (2.96 ×, 2.88 ×, so "2.9 ×"); `C` 4 216 in round 5 | same |
| NB20 medians −7.8 · −3.3 from the table's per-round values, which the fix leaves as they were | same |

The fix gets the first review's figures right without copying them: each figure above comes from this session's own script.

## The labels

* (a) The rate fall is labelled *theory*, and the read and let-go figures inside it are labelled (M). That is right.
* (b) K1 is labelled (M, its source not isolated), and the bullet names three candidates for the delay: the client's
  acknowledgement delay, the host's scheduling, and a single read round. It also says that K1 runs at the host's ceiling.
  That is right as far as it goes; see m1 below.
* (c) R2I is labelled (M), and the timing of the fill's end (about 4.3 s) is labelled *derived*. That is right.
* The minors: m1 names R2I `Q3`'s fill and gives the range-rule reading. m2 is now one round, both arms. m3 gives both
  readings and says the protocol does not choose between them. m4 is "≤ 0.5 s", with the aliasing explained. All four are closed.
* The Verdict still retires the candidate on P2, and the reason for retiring it has not moved.

**B1 is closed.** Every viewer cell's let-gos are reported, and the R1D bullet and the Verdict's P1 sentence give all three
readings, each labelled.

## Minors (none blocks; no fix rows)

* **m1. K1 is past the host's ceiling, and the Verdict and the owner's paragraph do not say so.** K1 runs at K0's rate,
  103 Mbit/s, which the page itself calls "the host's ceiling, not judged". The (b) bullet says this. But the Verdict's P1 sentence
  cites K1 as (M) with no such caveat, and the same paragraph's scope still reads "all at or under 30 Mbit/s". The owner's
  paragraph puts the delay at "ordinary delays at the line's ends", although the host's scheduling is one of the candidates the
  bullet names. The fix: add "(at the host's ceiling)" after K1 in the Verdict, and in the owner's paragraph write
  "small delays at the ends or in the test machine".
* **m2. The design line says "every visit" where the rows do not.** `design.md` says it "let go … in every visit on the
  recorded falling-rate link, and on a steady lossy link and after a quiet as well", which reads as every visit on all three.
  On K1, `Q2` let go in 6 of its 8 visits. It also says "the source of those reads not isolated" for both cells, but on R2I
  the page names a source, the promotion. The fix: "and on a steady lossy link (6 or 8 of 8) and after a quiet (8 of 8),
  the lossy link's reads at the host's ceiling and their source not isolated".
* **m3. One slow K01 visit has no drain lines.** The K01 bullet says the slow `Q` visits are the ones with drain lines.
  But `Q3` round 6 took 2 403 ms against `C`'s 1 797 ms (1.34 ×) and has none. The claim fits the two slowest rounds (1 and 5),
  not every slow visit.
* **m4. "Every window from 10.5 s at ~30 Mbit/s" (P3) needs a qualification.** These figures come from the long rows
  (STEP-RTT, measured). The windows *ending* at 10.5 s read 0–22 Mbit/s in every `Q` visit. The windows from 10.75 s read
  35–49 Mbit/s, then about 30. Later there are isolated 0.0 windows at off-grid times (for example 12.251 s and 19.501 s),
  between two windows of about 30 rather than next to a doubled one. They appear in `C`'s visits as well as `Q`'s, so they
  come from the poll, not from the arm. "≤ 0.5 s" holds if a window is labelled by its end; "every window" holds only
  without those gaps. P3's verdict does not move.

## Verdict

The fix does what its brief asks. Every number it adds matches the raw rows. Its labels are right, apart from the
caveat for K1 that the Verdict leaves out (m1). It changes nothing outside §The run, except the design-file line and the
line-doc entry that the brief allows. No blocker; m1 and m2 are each a few words, and can go in with whatever row next
touches the page.

**ready to merge: `claude/cubic-queue-cap`, `639deb690`** (not merged, as the row's line says; the branch's tip
`77ced7c30` adds CUBIC-QUEUE-CAP-REWORK-FIX, which waits on its own review).

## For the owner, in plain words

I checked the corrected page against the raw records with a script of my own, and every new number on it matches. The
page now says, correctly, that the fix's safety check switched itself off in three situations, not one: when the mobile
line slowed down, on a steady line with a little random loss and no queue at all, and after a quiet spell when the radio
wakes up. Each of these is marked as either measured or reasoned. The decision to drop the fix stands. Four small wording
points remain, and none of them changes the outcome. The most useful one: the steady-line case was run at the test
machine's top speed, so the machine itself may have added the small delay, and the page's summary should say so as the
detailed paragraph already does.
