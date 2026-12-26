state: done
started: 2026-12-26 09:59 UTC
heartbeat: 2026-12-26 10:11 UTC
by: eJMwwiMo
outputs: findings on claude/work-ledger d2c41bdfd; PR 956 not merged (B1); UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX appended

## Plan

Decided: whether PR 956 (`claude/under-page-whole-restart-unheard` at `adeaf2ea9`) is ready, by §Reviews, not merged.
1. The claims rerun: `cargo test -p series-server -p native-client` at `adeaf2ea9`; the restart test alone.
2. The mutant redone: `unkeyed.patch` (keys per process) and the reset-key-only variant; the restart test must fail each.
3. The cause shown, not assumed: with keys per process, the server's own trace shows the old session's packets dropped
   (`invalid CID` or none sent), and with the fix a stateless reset sent; read the emulator rows for the same.
4. The rows: the page's protocol commit before CI 51887692332's run; each end recomputed from `rows.jsonl`/`verdict.json`.
5. Nothing outside the brief changed; the simpler form looked for (one key vs two, `ring` already a dependency).
Ends "ready to merge: branch, commit" or fix rows with their review.

## Resume

2026-12-26 10:03 UTC: 10:25 tests green at adeaf2ea9 (cargo test -p series-server -p native-client); rows recomputed (heard and fill-end match the page). Finding: the restarted servers' logs per process show no packet reached the restarted server in r1 unkeyed-restarted (owed frames, 30 s) and r2 unkeyed-killed; the fix's reset rides one early client packet. Next: mutants rerun (unkeyed.patch, M2, M3), a local delayed-restart check, then findings + fix row.
2026-12-26 09:59 UTC: claimed. Next: the brief.

## Result

Done, blind. PR 956 (`claude/under-page-whole-restart-unheard` `adeaf2ea9`) is not ready to merge: B1. Findings: `docs/queue/UNDER-PAGE-WHOLE-RESTART-UNHEARD-REVIEW/findings.md`.
Rerun here (Linux, loopback): `cargo test -p series-server -p native-client` is green. The 3 mutants (both keys per process, reset key only, CID key only) each fail the restart test, and the fix passes. Every end in the page's table recomputes from `rows.jsonl`. The protocol was pushed with the run's commit.
B1 (*measured*, each restarted server's log read per process): the cause, an old packet dropped under a new key, shows in 3 of the 5 rounds that held 30 s. In round 1 `unkeyed-restarted`, a close lost mid-fill, no packet reached the new server in 30 s. A keyed server would have had nothing to reset there (*derived*). Every reset answered one burst of client packets 16-58 ms after the new process came up, then nothing more came.
The restart was immediate in the run and in the test. So "ends whether the close is lost", "option (2) not needed" and the owner's "within half a second" go past the rows. The code fix is right and needed.
Appended: UNDER-PAGE-WHOLE-RESTART-UNHEARD-FIX, a 2 s gap arm and, if it holds, the client's keep-alive. Also its review.
Minors m1-m3: fresh servers not started on every visit, verdict.json's FAILED on `step`, per-round logs.
Not run: `scripts/gate.sh`, which stops at its prerequisites (no `wasm-pack`, nothing installed). CI's gate does not run on this PR. `docs/lines/release.md` is over its size, from the base.
For the owner: the server now keeps its connection keys across a restart, so a phone that sends a packet to the new server is told at once that the old connection is gone. In the test, the new server was up within milliseconds, in time to catch the phone's last packets. If it comes up later, the phone may send nothing more and still wait 30 s. The fix row measures that and, if the wait is real, has the phone send a small keep-alive.
