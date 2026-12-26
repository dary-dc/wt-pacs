state: done
started: 2026-12-26 20:46 UTC
heartbeat: 2026-12-26 20:58 UTC
by: KEk6Y7Ka
outputs: claude/admission-crowded-by-sessions d9cc37c2d, PR 1029

## Resume

2026-12-26 20:54 UTC: 2026-12-26 21:55 UTC: d9cc37c2d, draft PR 1029 into claude/release-gather-13. Full gate stops at its prerequisite (no wasm pkg; no wasm target here); running scripts/gate.sh --no-browser --brief. Next: its log to the ledger, CI on PR 1029, done.
2026-12-26 20:53 UTC: 2026-12-26 21:45 UTC: d9cc37c2d (fix, tests, mutants seen failing, WIRE.md, evidence, line doc). Next: scratch merge onto claude/release-gather-13, scripts/gate.sh --brief, draft PR.
2026-12-26 20:50 UTC: 2026-12-26 21:25 UTC: 08f92c195 on claude/admission-crowded-by-sessions (established() marked, tests). Next: mutants, docs/WIRE.md, line doc, gate, draft PR into claude/release-gather-13.
2026-12-26 20:46 UTC: claimed. Next: the brief.

## Result

Done: `claude/admission-crowded-by-sessions` `d9cc37c2d`, draft PR 1029 into `claude/release-gather-13` (merges cleanly; line docs within size on the merged tree).
* Fix: `Admitted::established()` after the raw QUIC handshake, after the WebTransport CONNECT, and at a WebSocket's admission; `admit`'s per-address trigger counts established places only. `crowded()` (the Retry trigger) and the bound in all still count every place (F2). One counter moves; nothing removed.
* Checks (loopback server tests only, *not measured*; 127.0.0.x relays stand in for forged sources): `dials_that_never_answer_do_not_bound_one_address` un-ignored, passes; new `silent_dials_past_half_the_bound_are_retried_and_leave_the_rest_to_readers` (four silent Initials under four places answered Initial, Initial, Retry, Retry; two honest sessions open beside them); new unit test on unestablished places; four unit tests now establish their places. Both server tests 5/5 green.
* Mutants seen failing: `crowded()` on established places (4 tests incl. the new one); `admit` on every place (2); no mark after CONNECT (1); no mark at either WebSocket admission (1 each). The raw QUIC mark has no test of its own.
* Docs: `docs/WIRE.md` §How many sessions a server admits, `docs/transport/design.md` (one rule, one Decided row), `docs/transport/evidence/admission.md` §2026-12-26, `docs/lines/transport.md`.
* Gate: `scripts/gate.sh` (also `--no-browser`) stops at its prerequisite, the missing WASM client (no wasm target in this container). The server steps it runs were run by hand, all green (`docs/queue/ADMISSION-CROWDED-BY-SESSIONS/server-steps.log`). CI did not run on PR 1029.

For the owner, in plain words: anyone can send the opening packet of a connection from a made-up address and never finish it. Each such packet used to count as a session, so about 4 a second made the server look half full, and readers behind one shared address were cut back to 16 pages. Now a session counts toward that only once the other side has answered. The made-up packets still count toward the challenge the server sends once half full, and toward the 256 in all, so they still cannot fill the server.
