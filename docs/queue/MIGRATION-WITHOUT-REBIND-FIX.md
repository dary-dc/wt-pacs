state: done
started: 2026-12-30 23:29 UTC
heartbeat: 2026-12-30 23:38 UTC
by: XnFKFL1V
outputs: claude/migration-without-rebind, c12bea52c2, PR 1104

## Resume

2026-12-30 23:37 UTC: Code + README + rows pushed. Simplest threshold (from SILENT_SERVER_QUIET.start) ruled out: nopause mutant moves it; took the fallback (server's last send). Next: gate --quick --brief, line doc, PR 1104 body, done.
2026-12-30 23:31 UTC: db78895baa pushed (facts, run.sh bounds). Next: mutants rebind (moves,stays x5) and nopause (silent-keep-alive x20) from a scratch copy with review rows/mutants.py, BIN=... ./run.sh; then README + rows/2026-12-30 dated section.
2026-12-30 23:30 UTC: Brief has its plan. Working on claude/migration-without-rebind: same_port + moved_by_keep_alive facts, run.sh bounded waits, ended: prints out; next rerun 25 + mutants rebind/nopause (review's rows/mutants.py).
2026-12-30 23:29 UTC: claimed. Next: the brief.

## Result

done. PR 1104 updated: claude/migration-without-rebind at c12bea52c2 (db78895baa code, e540c3fc1d README and rows, c12bea52c2 line doc). lab/ only.
Two facts were added on data the server already holds. same_port: the rebind mutant now fails `moves` 5 of 5. quiet_until_the_keep_alive: the pause-dropped mutant now fails `silent-keep-alive` 20 of 20 (*measured*).
Change of plan: the simplest threshold, counted from SILENT_SERVER_QUIET.start, was ruled out by its own check. The mutant empties that constant, so the threshold moved with it, and 20 of 20 runs passed. I took the plan's fallback: KEEP_ALIVE less 100 ms after the server's last number before the move.
As written: every case passed 5 of 5, in 5 suites (125 runs). Keep-alive moves came at 2.50–2.53 s. Owed-ACK moves under the mutant came at 2.04–2.09 s.
Also removed: the client's `ended:` prints and `server's 0..N`. run.sh's waits are now bounded at 10 s. The BIN, RUNS and case knobs stay.
Fixture: one cloud container, veth, no loss or delay, IPv4; behaviour only, no timing claims.
Gate: --quick stops at its prerequisites in this container (the WASM client is not built). Not in the gate; CI on PR 1104 is to be read.
For the owner, in plain words: the test now also checks that the client kept its port, so a rebind can no longer pass for "without rebind". It also checks that the silent client moved only when its keep-alive was due, so a stray acknowledgement can no longer pass for the keep-alive. Each check was broken on purpose and seen to fail.
