state: started
started: 2026-12-24 23:37 UTC
heartbeat: 2026-12-24 23:37 UTC
by: pppDf8ne
outputs: (none yet)

## Plan
Review PR 839 (`claude/ask-depth-by-link` c8e60fe99) and its rig/rows (`claude/ask-depth-by-link-metrics` 1fcb02e50), blind.
1. The bound: read `askDepth()` and every caller; does the depth stay <= the server's command bound (16) and within the
   control stream's credit (bytes or messages the server or QUIC allows unanswered)? Find the server's bound in `server/src`.
2. 2.15 MB frames: do they move at depth 16 (rows complete, no stall, no fail); recompute big rows' waits and depths.
3. Measurement: pre-registration 6bd7f9a6e before the first counted row; rows match the page; 0.742 recomputed; VOID rule as written.
4. Code: rerun the test, redo the mutant, diff outside the brief, the simpler form.
Blockers append fix rows (ASK-DEPTH-BY-LINK-FIX already exists for the overshoot); else "ready to merge: branch, commit".

## Resume

2026-12-24 23:37 UTC: claimed. Next: the brief.

## Result
