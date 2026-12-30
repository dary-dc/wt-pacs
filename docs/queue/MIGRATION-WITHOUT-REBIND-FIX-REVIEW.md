state: done
started: 2026-12-30 23:40 UTC
heartbeat: 2026-12-30 23:48 UTC
by: TJ4fE8W1
outputs: claude/work-ledger, 007877f3ab, PR 1104 reviewed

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

Holds: PR 1104 at c12bea52c2 (claude/migration-without-rebind), no fix row. Review: docs/queue/MIGRATION-WITHOUT-REBIND-FIX-REVIEW/review.md, raw rows beside it.
As written: 125 of 125 runs pass, 25 per case.
Rebind mutant: moves fails 20 of 20 (same_port false). Pause-dropped mutant: silent-keep-alive fails 20 of 20 (10 by an owed ACK at 2.03-2.08 s, 10 by the keep-alive at 3.51-3.58 s while the server still sent). Bound, no-keep-alive and keep-alive-everywhere still fail their cases 20 of 20.
Threshold (1.4 s after the server's last number): keep-alive moves at 1.51-1.54 s after it (>=110 ms clear), owed-ACK moves within ~0.1 s (~1.3 s clear). The fallback form is justified in the PR and README; the quinn-proto 0.11.19 keep-alive sentence checked at connection/mod.rs:1938.
Outside lab/migration/: only docs/lines/app.md. Merges cleanly onto claude/release-v0; line docs within size; comment budget clean. Gate not run (lab only); CI not read. No line doc edited: the output branch is not this row's.
Fixture: one cloud container, 4 cores, veth, no loss or delay, debug build; behaviour only, no phone or radio times.
For the owner: the test now catches both accidental passes. A new socket changes the port, which is now checked; an early ACK-driven move comes before the 1.4 s mark, which is now checked. Everything as written still passes.
