state: done
started: 2026-12-27 05:44 UTC
heartbeat: 2026-12-27 05:46 UTC
by: ws4D8upV
outputs: claude/cubic-queue-cap, 639deb690, PR 1045

## Resume

2026-12-27 05:45 UTC: Numbers recomputed by own script (let-gos per viewer cell, K1 misses, R2I fill/pause, K01 rounds) all match findings; next: edit §The run of docs/transport/evidence/cubic-queue-cap.md on claude/cubic-queue-cap in place, push, gate --quick comment-budget/line-doc, PR, done.
2026-12-27 05:44 UTC: claimed. Next: the brief.

## Result

Doc only, `docs/transport/evidence/cubic-queue-cap.md` §The run on `claude/cubic-queue-cap` corrected in place at `639deb690` (draft PR 1045), no rerun, no new section; the retirement (P2) unchanged.
(1) B1: every viewer cell's let-gos added to the table (R1I 8/8 · 8/8, R2I 8/8 · 8/8, K1 6/8 · 8/8; none on K0, WIFI, P30, P50, K01; R1D 8/8 · 8/8 as before).
(2) The R1D bullet becomes three labelled readings: the rate fall (theory); K1's misses with a 0 ms bottleneck queue, 13/29 and 17/26 reads at 1.27–1.30 × a 26.2–26.5 ms least, 7.0–8.0 ms over it against a 6.6 ms margin (M, source not isolated; K1 runs at the host's ceiling); R2I's let-gos all at 16.50–16.57 s after the pause, R2D none (M). The Verdict's P1 sentence says the same.
(3) m1 R2I `Q3` fill 1.011 (1.003–1.014) named outside the range rule, with `Q2`'s pause 1.008 (1.005–1.024) and fill 1.013 (1.010–1.020); the range rule's review reading stated; m2 K01 is one round (round 1), both arms, `C` slow in round 5; m3 NB20 per round `Q2` refuted, median (−7.8 · −3.3) holds, the protocol silent; m4 P3 "≤ 0.5 s" with the aliasing.
(4) `design.md`'s line names the other let-gos; the line doc's entry shortened (12 286 bytes).
Fixtures: the run's raw rows `lab/cubic-queue-cap/rows-viewer-2026-12-27.jsonl` (320 visits, one VOID), relay in a 4-core container, nothing claimed past 30 Mbit/s but K1's read counts. Every number recomputed by a script of this session's own from the rows; all match the review's.
Checked: comment budget ok; line docs within 12 288 bytes. Gate otherwise not run (doc only); CI on PR 1045 to be read.
For the owner, in plain words: the page now says the fix's self-check switched itself off in three situations, not one: when the mobile line slowed, on a steady line with no queue at all (ordinary small delays at the line's ends exceed what the check allows), and after a quiet spell when the radio wakes up. The decision to drop the fix stands.
