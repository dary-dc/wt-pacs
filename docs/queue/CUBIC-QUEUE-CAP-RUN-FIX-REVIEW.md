state: done
started: 2026-12-27 05:53 UTC
heartbeat: 2026-12-27 05:56 UTC
by: 3zNBsjma
outputs: claude/work-ledger 822ac8cc3 (findings, check.py); claude/cubic-queue-cap 639deb690 reviewed, ready to merge, not merged; PR 1045

## Resume

2026-12-27 05:53 UTC: claimed; read brief, findings, diff of 639deb690. Next: own recompute script from lab/cubic-queue-cap/rows-viewer-2026-12-27.jsonl at 639deb690, findings to docs/queue/CUBIC-QUEUE-CAP-RUN-FIX-REVIEW/ on the ledger.
2026-12-27 05:53 UTC: claimed. Next: the brief.

## Result

Blind review of CUBIC-QUEUE-CAP-RUN-FIX, `claude/cubic-queue-cap` `639deb690` (PR 1045): **B1 closed, no blocker; ready to merge: `claude/cubic-queue-cap`, `639deb690`** (not merged; the tip `77ced7c30` is CUBIC-QUEUE-CAP-REWORK-FIX, under its own review).
Every number the fix adds was recomputed from `lab/cubic-queue-cap/rows-viewer-2026-12-27.jsonl` by this session's own `docs/queue/CUBIC-QUEUE-CAP-RUN-FIX-REVIEW/check.py` (output `check.out`), and all match: the let-gos (R1I 8/8 · 8/8, R2I 8/8 · 8/8, K1 6/8 · 8/8, none elsewhere), K1's 13/29 · 17/26 misses at 1.27–1.30 ×, 7.0–8.0 ms over a 6.6 ms margin with a 0 ms queue, R2I's let-gos at 16.50–16.57 s, the R2I ratios and K01's round 1. The labels are right (theory, M, derived), m1–m4 of the run review are closed, and nothing has changed outside §The run apart from the design line and the line-doc entry that (4) allows.
Fixtures: the run's 320 viewer rows (one VOID) and 144 long rows; relay in a 4-core container; K1 is at the host's ceiling.
Checked: comment budget ok, and line docs within 12 288 bytes, on `639deb690`. No CI ran on PR 1045 (its base is `claude/release-gather-13`), and the rest of the gate was not run (doc only).
Minors, none with a fix row (`findings.md`): m1, the Verdict and the owner's paragraph cite K1 without saying it is at the host's ceiling; m2, the design line's "every visit" covers K1, where `Q2` let go 6/8; m3, one slow K01 visit (`Q3` round 6) has no drain lines; m4, P3's "every window from 10.5 s" leaves out isolated poll gaps, which `C` has too.
Line doc not touched: its entry already reads right, and it has 1 byte of room.
For the owner, in plain words: the corrected page matches the raw records. It now says that the fix's self-check switched itself off in three situations: a slowing mobile line, a steady line with no queue, and after a quiet spell. The decision to drop the fix stands. One small caveat should be added to its summary: the steady-line case ran at the test machine's top speed.
