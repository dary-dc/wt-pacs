state: done
started: 2027-01-02 12:45 UTC
heartbeat: 2027-01-02 12:49 UTC
by: wGVriShh
outputs: claude/work-ledger b31e0bbb4, findings.md; fix rows STORE-FREES-OLD-SERIES-FIX(-REVIEW)

## Resume

2027-01-02 12:47 UTC: 12:47 UTC: read the diff at 2ab444294; test passes, fails on base; mutants M1-M5 redone (each caught), two survive (missing-from-recent first; a second removal for one write); stand-in probe: a store full at open keeps the new series in memory, a refused 'recent' write frees the wrong series. Next: gate --quick log, findings, fix rows.
2027-01-02 12:45 UTC: claimed. Next: the brief.

## Result

Does not hold: one blocker. Reviewed `claude/store-frees-old-series` 2ab444294 (PR 1121), blind, node and the OPFS stand-in only: `docs/queue/STORE-FREES-OLD-SERIES-REVIEW/findings.md`.
Read in the code: least recently opened other series first, one at a time, the series being read never removed (one open cache a tab). The test passes at the tip and fails on the base; the row's five mutants each caught (rerun).
B1 (shown on the stand-in, probe P1/P2; browser rate is theory): the open's own writes skip the free-and-retry. A refused `recent` write leaves the series out of the order, and a name missing from it is freed first, so the next full store frees the series opened just before (P2). A refused `manifest` write sends a new series wholly to memory with nothing freed (P1): the defect the row removes.
m1: two stated behaviours untested (missing name freed first; two series freed for one write), both mutants survive. m2: ordering by the manifest's modification time could drop `recent` (to be sourced).
Gate: stops at its prerequisites here (no transport WASM build, not installed): gate.log; the node tests reaching the cache pass, comment budget ok. CI not run on this base.
Fix rows appended: STORE-FREES-OLD-SERIES-FIX and its review. Nothing merged; client line doc left to the fix row (not this session's branch).
For the owner, in plain words: the new code deletes the oldest other study to make room, which is right, but in a full store the bookkeeping written at the moment a study opens can itself be refused, and then the newest study rather than the oldest gets deleted next, or a new study is not stored at all. The fix routes those small writes through the same make-room-and-retry step.
