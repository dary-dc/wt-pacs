state: done
started: 2026-12-27 05:55 UTC
heartbeat: 2026-12-27 05:59 UTC
by: 1Hf1PFTY
outputs: findings on claude/work-ledger docs/queue/CUBIC-QUEUE-CAP-REWORK-FIX-REVIEW/; claude/cubic-queue-cap e4b7f9c62 (line doc); PR 1045 draft, not merged; fix rows appended

## Plan

Reviews CUBIC-QUEUE-CAP-REWORK-FIX (`claude/cubic-queue-cap` 639deb690..77ced7c30, PR 1045), blind (written by VkLdUMWS, not this session).
Decides: "ready to merge: branch, commit" or fix rows. Simplest first:
(1) the diff's scope: only §7 of `docs/transport/cubic-on-a-deep-queue.md` and `design.md`'s line (anything else is a finding);
(2) every new or changed number recomputed from `lab/cubic-queue-cap/rows-*-2026-12-27.jsonl` by a script of this session's own (not the fix's `bins10.py`/`seeds24.py`, nor the review's `sizes.py`);
(3) each finding of `CUBIC-QUEUE-CAP-REWORK-REVIEW/findings.md` (B1, m1-m3) checked closed; theory/measured labels read; quiche quotes against the source;
(4) comment budget and line-doc size on the branch merged onto `claude/release-v0` in a scratch tree.

## Resume

2026-12-27 05:59 UTC: findings pushed (B1, m1), fix rows appended, line doc e4b7f9c62; next: done
2026-12-27 05:55 UTC: claimed. Next: the brief.

## Result

Fix rows: one blocker (B1), doc only; the verdict "none" holds. Read: `claude/cubic-queue-cap` 639deb690..77ced7c30 (PR 1045, draft, not merged); line doc at e4b7f9c62; findings `docs/queue/CUBIC-QUEUE-CAP-REWORK-FIX-REVIEW/findings.md`.
Fixtures: the trial's raw rows `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` (relay, ≤ 30 Mbit/s, one Chromium build, no phone) read by this session's own `recount.py`; the round model (ranks, does not size) by its own `nb500.py`.
Scope held: §7's two hunks, `design.md`'s line and the line doc's status line only.
Held (recomputed): every bin at 10 packets (K1 22/26, 8/17; R1D 26/44, 0/14, 14/24; R2I 34/36; WIFI-HELD 11/14, 22/121; CELL-LONG 0/168, WIFI-LONG 0/169), the let-go counts by excess and by size, NB500 over 24 seeds (35.0, 40.6, 47.8) and −9/−7; m1–m3 of the earlier review closed; the quiche lines verbatim at `211fce416` (fetched again); labels right but for B1.
B1 (M): "It fits K1's 22 misses under 10 packets and R1D's 26": K1's are 0.27–0.30 × the least, but of R1D's 26, 10 are the 19–130 ms rate-fall misses the same paragraph names and only 6 sit within K1's band; "about a quarter of the least" follows a list holding them.
m1: "Not explained" omits R1I (18 of 28 reads on ≥ 10 packets miss) and R2D's 2.
Appended: CUBIC-QUEUE-CAP-REWORK-FIX-2 and its review.
Gate: on the branch merged onto `claude/release-v0` (scratch, clean): comment budget ok, line docs within 12 288 bytes; rest not run (doc only); CI not read.
For the owner, in plain words: the corrected page now says rightly that the browser's late acknowledgements explain only part of the check's false alarms, and the decision to drop the fix stands. One sentence still claims too much: it counts ten alarms on the falling-speed line as fitting that explanation when the page itself blames them on the speed falling. That sentence is fixed next, before the merge.
