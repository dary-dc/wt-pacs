state: started
started: 2026-12-24 12:14 UTC
heartbeat: 2026-12-24 12:15 UTC
by: gFu4x27E
outputs: (none yet)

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
