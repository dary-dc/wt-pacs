state: done
started: 2026-12-24 12:14 UTC
heartbeat: 2026-12-24 12:21 UTC
by: gFu4x27E
outputs: review of claude/native-shared-switch-parts a8119b19f (PR 788); docs/queue/SWITCH-CLIENT-PORT-RACE-REVIEW/

## Plan
Decided: a blind review of SWITCH-CLIENT-PORT-RACE (its commits on `claude/native-shared-switch-parts` and its ledger files). No code
changed there, so the brief's before/after rounds and mutants do not apply; the review checks instead, simplest first:
1. Nothing else changed: the row's commits on PR 788's branch touch only `shared-switch-parts.md` §7.4 and the line doc.
2. The race shown: `forced.txt` rerun here from `force-taken.patch` at `9926a3b53` (taken by a server, by a socket, none; 3 each,
   interleaved), the counts recomputed from `show-runs.tsv`, the patches read against `run.rs` `serve`.
3. The claim that `series_server` can neither give its bound address nor take a socket, read in the code (rules out the brief's
   first two forms, so a server row is the simplest fix).
4. The appended rows' briefs consistent with that and with §Rules of this file.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 12:15 UTC: checked: row's diff 9926a3b53..a8119b19f is docs only (§7.4, line doc); show-runs.tsv recomputed (54 suites, 1242 servers, 0 bind fails, 37673 shared round 4, 4 slow-link fails); run_server binds inside (build_endpoint), takes no socket: confirmed. Next: forced collision rerun interleaved (server/socket/none x3, seeded order) from force-taken.patch at 9926a3b53 into docs/queue/SWITCH-CLIENT-PORT-RACE-REVIEW/forced-interleaved.txt
2026-12-24 12:14 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. The row changed only `shared-switch-parts.md` §7.4 and the line doc (`9926a3b53..a8119b19f`).
*Measured* again, forced collision on `9926a3b53` with its `force-taken.patch`, one cloud container (4 CPUs, debug,
loopback), arms interleaved in a seeded order: port taken by another server, `UnknownIssuer` 4 of 4; by a plain socket,
handshake timed out 4 of 4; untaken, 0 of 4 (`docs/queue/SWITCH-CLIENT-PORT-RACE-REVIEW/forced-interleaved.txt`).
`show-runs.tsv` recomputed: 54 suites, 1 242 servers, 0 bind failures, one port probed by two suites, 4 suites failed on the slow-link test.
Read in code: `run_server` binds inside `build_endpoint` and neither takes a socket nor returns the address, so the
appended SERVER-BOUND-ADDRESS is the simplest fix. Its brief's probe sites are right.
No code changed, so before/after rounds and mutants do not apply. m1: the row's own forced runs were blocked, not interleaved; the rerun here is interleaved and agrees
(`findings.md`). Limits: a forced collision on loopback stands in for a natural one, which was not caught.
Ready to merge: claude/native-shared-switch-parts, a8119b19f.
For the owner: the earlier finding holds. When a test's network port is taken by something else, that test fails in
exactly the two ways it failed before, and the fix belongs in the server. Nothing for you to decide.
