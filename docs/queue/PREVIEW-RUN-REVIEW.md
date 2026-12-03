state: done
started: 2026-12-03 13:47 UTC
heartbeat: 2026-12-03 13:50 UTC
by: 3famaA5Y
outputs: claude/preview-vs-preview 0fd357507 (docs/client/evidence/preview-vs-preview.md §12 Review; docs/lines/client.md); fix rows PREVIEW-RUN-FIX and -FIX-REVIEW appended; nothing merged, no PR (none asked)
## Resume
Done. Nothing owed by this row; PREVIEW-RUN-FIX takes B1, M1-M3, N1-N4 (text only).
## Result
1. Re-derived every ratio and verdict of §12 from rows.jsonl by an independent script, and quality.jsonl's medians: the
   table, the ms medians and the predicted column reproduce but for small slips (N2). 512 loads, 0 errors, 6 capped,
   relay peak 58 % of a core.
2. The freeze holds: §10's seven amendments committed 09:01-09:20 UTC, predictions.json 09:20:05, first counted row
   09:22:49; none of them, nor §7 or summary.py, changed after. Amendment 6 rests on the smoke rows (view received 48).
3. B1 (blocker): §7.3 says "if (1) fails, the recommendation is V where R would apply, until a phone says otherwise";
   §12 finds (1) not met but instead reads the result by fixture and recommends a geometry-and-two-shares rule, a rule
   found after the run, not marked so.
4. M1: T3 is a tie on the predicted side, not refuted. M2: where the level delivery falls back, it is slower than
   exact on first (usb_cine LTE x1.06, LOSS x1.07, decided): viewer.js fetches the level series' metadata before
   falling back, one round trip more. M3: "no stretching costs nothing" does not follow, S was never timed.
5. N1-N4: capped rounds dropped from clocks they reached (same verdicts); four numeric slips; ~27 Mbit/s reads ~35 from
   the rows; dbts_c1 desktop CLEAN is above its G_R, so T4 fails there by rule.
6. Fixtures and limits: §12's own (three DBT volumes of one dataset, one lossy-sourced 512x512 clip; one 4-core
   container, SwiftShader, a userspace relay, no phone, no radio); nothing re-run.

For the owner: the run that compared the two previews was done carefully: its predictions were frozen before the first
load, and its numbers are what the raw rows say. The problem is in how its conclusion was worded. The run's own rule,
written in advance, said that if the half-size preview did not win its first picture on all three cells it applies to,
the advice would be "use the AV1 view there until a phone says otherwise". It won on two cells and tied on the third,
so the rule's advice is the view; the write-up instead proposed a new rule (decide by how the two previews' sizes
compare), which is a fair idea from the data but was found after seeing it, and must be labelled so. Nothing changes
for Friday: the view is the default either way. One small product finding: when the half-size preview does not apply,
the page wastes one network round trip (about 40 ms on these links) before falling back. Owner decisions: none.
