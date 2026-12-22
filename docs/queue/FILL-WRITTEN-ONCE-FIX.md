state: done
started: 2026-12-22 21:49 UTC
heartbeat: 2026-12-22 21:55 UTC
by: 9ZNhKc6Y
outputs: claude/fill-written-once, a86e91d9b, PR 667

## Resume

2026-12-22 21:52 UTC: m1 at 59227036b; next TS tests and scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/FILL-WRITTEN-ONCE-FIX/gate.log, then PR 667 body (m2, m3) and done
2026-12-22 21:51 UTC: B1 and M1 at a028395b9; next m1 native test, then gate --brief
2026-12-22 21:51 UTC: B1 and M1 at a028395b9 on claude/fill-written-once; next m1: a native-client test in client/native/src/transport.rs that fill_ended on control leaves the session up, then gate --brief
2026-12-22 21:49 UTC: claimed. Next: the brief.

## Result

B1, M1 and m1 closed on `claude/fill-written-once` (PR 667 updated, draft, not merged); nothing rerun on the runners.
* B1 (`a028395b9`): the running fill acts on its run only when a `fill_ended` names it (`to` its last frame, `next` within it); a stale one only forgets the ended frames it names. The review's probe kept as a downloader test: fails on `de4f1f7bc`, passes here; dropping the guard fails it, dropping either half alone does not (each half alone rejects that message). WIRE.md's *A late `fill_ended`* corrected in place.
* M1: WIRE.md's clause renamed *A client built before the change*, corrected in place: TS ignores the op, WASM's control reader stops at it (later refusals unread), native ends its session.
* m1 (`59227036b`): native test `a_fill_ended_leaves_the_session_up`, 17 pass; fails with the `FillEnded` arm removed. m2, m3 named in the PR.
* Checks: downloader, consumer, cache, window, controller tests ok; TS session tests pass, `session.js` at its pin; comment budget ok; links: 3 unresolved, the same at `de4f1f7bc`, none in a changed file.
* Not run: `scripts/gate.sh` stops at its prerequisites (no `wasm-pack`/`wasm32`, no WASM `pkg/`); the WASM build and browser steps. Log: `docs/queue/FILL-WRITTEN-ONCE-FIX/gate.log`.
In plain words: a "that fill ended" message arriving late can no longer cancel the newer download, so frames are not sent twice in that case; the docs now say honestly that old WASM and native clients break on the new message.
For the owner: may a server sending `fill_ended` meet WASM or native clients built before it (M1)?
