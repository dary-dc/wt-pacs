state: started
started: 2026-12-30 23:40 UTC
heartbeat: 2026-12-30 23:40 UTC
by: TJ4fE8W1
outputs: (none yet)

## Plan

Decided by the brief: blind review of PR 1104's fix commit on `claude/migration-without-rebind`; merges nothing.
1. Run first: `lab/migration/run.sh` as written, 5 runs a case, under `unshare` (no root here); every case 5 of 5?
2. Redo the review's mutants with its `rows/mutants.py` (rebind, nopause; bound, nokeepalive as controls): rebind
   must fail `moves`, nopause must fail `silent-keep-alive` in the runs that move by an ACK (counted).
3. Read the moves' times from the rows: is the threshold clear of the owed-ACK cluster and the keep-alive cluster?
4. `git diff` of the fix against its parent: nothing outside `lab/migration/` (and the line doc).
5. Then read the code and README against the FIX brief; end "holds" or append one fix row and its review.

## Resume

2026-12-30 23:40 UTC: claimed. Next: the brief.

## Result
