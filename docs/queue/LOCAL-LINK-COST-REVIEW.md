state: started
started: 2026-12-21 20:25 UTC
heartbeat: 2026-12-21 20:27 UTC
by: 3yVStK6t
outputs: (none yet)

## Plan

Decided by the brief: a blind review of `docs/native/evidence/local-link-cost.md` (+ `local_link_cost.py`) on PR 593
(`claude/local-link-cost` b49e5281b); findings here, nothing merged; blockers append FIX rows (the review fix loop).
1. Recompute §1 from the 2026-12-10 rows (goodput, fill, the frame and 34 MB on the wire).
2. Redo §3 from the formula with my own code: does the script compute the stated formula and the §2 counts; recompute each band and each "binds above".
3. Re-fetch L1-L9; mark each verbatim / differs / unreachable.
4. Re-read every `C:` and `W:` line at Chromium 153.0.8010.0 and WebKit-7625.2.8.18.3; mark holds / differs.
5. Check each verdict and refuting check follows from 1-4 and is observable.
Blocker: a derivation, quote or line that is wrong and moves a verdict or a check. Checked by: each finding names its line, URL or tag.

## Resume

2026-12-21 20:27 UTC: §1 recomputed from the rows (holds); §3 bands recomputed (script = formula); Chromium lines read at 153.0.8010.0: WebSocket read-size switch differs (a 100-read window from read start: a frame at reading pace switches to 32 KiB after ~100 reads, B1 candidate). Next: WebKit lines, quotes L1-L9, then findings here.
2026-12-21 20:25 UTC: claimed. Next: the brief.

## Result
