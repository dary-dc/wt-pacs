state: blocked
started: 2026-12-22 21:43 UTC
heartbeat: 2026-12-22 21:46 UTC
by: j5cFk3sj
outputs: claude/work-ledger, 9d2175222 (findings, fix rows); no PR

## Plan

Decided: a blind read; nothing built or run. (1) List §5's cells and arms from `docs/design/exact-behind-fill.md` at `050087d5b` and check
`predictions.md` (`0a45b742e`) has a prediction and a refutation for each, per measure (press, J1, first picture, refill). (2) Trace every
number to the line it cites (§2, §4, `link-ceiling.md` `708615b98`, READ-AHEAD-O1) and recompute each derived one; check theory/derived labels.
(3) Check it was written before any counted run (EXACT-PAUSES-FILL's status file, page, branch, by commit times). (4) Check `92b07b3b0`
corrects the brief's sentence in place, and that the three commits touch nothing else. Ends "ready" (nothing to merge: ledger only) or fix rows.

## Resume

2026-12-22 21:45 UTC: Read 0a45b742e, 92b07b3b0, 716ff3cde against D 050087d5b, LC 708615b98, READ-AHEAD-O1 ecf047fbd; two blockers (DEEP18 bytes sent twice mis-derived; P with B refill unpredicted); next: findings.md, append FIX rows, done blocked
2026-12-22 21:43 UTC: claimed. Next: the brief.

## Result

Blocked (two blockers, fix rows appended). Blind read of `0a45b742e`, `92b07b3b0`, `716ff3cde` against `exact-behind-fill.md` at `050087d5b`, `link-ceiling.md` at `708615b98`, READ-AHEAD-O1 at `ecf047fbd`; nothing built or run. Written before any run (no EXACT-PAUSES-FILL branch, status file or page). Every press cell and arm predicted with a refutation; inputs traced; derived numbers recomputed and matching but one; the brief's sentence corrected in place, nothing else changed.
B1: DEEP18's bytes sent twice under P with R reads 0.37-2.2 MB; the page's own formula gives 0.33-4.2 MB (derived; LOSS's upper end copied). B2: P with B has no refill-end prediction. m1 E's bound cited to D:113's different excess; m2 W's cap applied two ways, arithmetic unshown; m3 "≥ 1.9 MB" for D's "about".
Findings: `docs/queue/EXACT-PAUSES-PREDICT-REVIEW/findings.md` (`9d2175222`). EXACT-PAUSES-PREDICT-FIX and -FIX-REVIEW appended; EXACT-PAUSES-FILL now needs the fix's review.
For the owner: the predictions for the "pause the download while the lossless picture comes" test were checked line by line before anyone runs it. They hold up except two small slips: one byte estimate for the deep-buffer link was copied from the other link instead of computed, and one option's effect on the refill was never predicted. Both are minutes of fixing; the test waits on that fix so it is judged against correct predictions.
