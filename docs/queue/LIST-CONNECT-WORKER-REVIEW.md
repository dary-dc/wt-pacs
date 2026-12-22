state: started
started: 2026-12-22 19:28 UTC
heartbeat: 2026-12-22 19:28 UTC
by: e5CEN9vV
outputs: (none yet)

## Plan

Blind review of `claude/list-connect-worker` (`ca89b2c07`, PR 634) against LIST-CONNECT-WORKER's brief and §Reviews.
1. Read the diff from its base `55da266aa`; check nothing outside the brief changed (client view/viewer, stale-port test, line doc).
2. Rerun the claims: `lab/page-open/stale-port.mjs` at `cf6b51270` (the from-the-list case fails) and at `ca89b2c07` (3 cases ok).
3. Redo the mutant (the new `terminate()` removed) and add mine: terminate only on one path; terminate on success too.
4. Look for the simpler form; check the removed `terminate()` in `viewer.js` leaves no path with a leftover worker (refusal before connect).
5. Client unit tests and comment budget; merge-tree against today's `claude/release-v0` for conflicts.
Ends "ready to merge: claude/list-connect-worker, <commit>" or fix rows with their briefs. Not merged.

## Resume

2026-12-22 19:28 UTC: plan pushed; diff read (4 files, in brief). Next: rerun lab/page-open/stale-port.mjs at cf6b51270 and ca89b2c07, mutants, unit tests
2026-12-22 19:28 UTC: claimed. Next: the brief.

## Result
