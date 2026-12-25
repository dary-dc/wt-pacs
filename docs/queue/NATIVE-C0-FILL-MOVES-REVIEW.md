state: started
started: 2026-12-25 03:07 UTC
heartbeat: 2026-12-25 03:13 UTC
by: J7zTKzyH
outputs: (none yet)

## Plan

Decided: whether PR 860 (`claude/native-c0-fill-moves` 945019754) stands: C0's fill moves because of the server's BBR patch `ad291e2c1`.
1. Same runner: did the five builds run interleaved in one job, in a seeded order, and does b76b09bcc reproduce 12-22's deaths there (rows, not the page's word).
2. Cause not the machine: the arms' order and per-round host load from the rows; old/new split by run index; the no-patch arm differs from the new server only by `ad291e2c1` (git diff of the two `--bin` builds' sources).
3. Pre-registration: b22b2cdf4 and the amendment ef3865af5 both before the counted run 51696963328 (commit vs run start times); attempt 1 rows not counted.
4. Recompute 2/20, 20/20, 20/20, 3/20, 0/20 and the client-side first-send times from the committed rows.
5. Claims inside fixtures; the `phone.py --fill-arms` change: tests rerun, mutant redone; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows (blockers append FIX and FIX-REVIEW).

## Resume

2026-12-25 03:13 UTC: 03:15 UTC: findings pushed (B1 blocker; m1-m4), fix rows appended. Next: line doc, ledger done.
2026-12-25 03:07 UTC: claimed. Next: the brief.

## Result
