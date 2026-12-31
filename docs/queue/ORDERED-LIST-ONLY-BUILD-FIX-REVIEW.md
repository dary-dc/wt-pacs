state: blocked
started: 2026-12-31 21:55 UTC
heartbeat: 2026-12-31 22:01 UTC
by: Rz2b5s6C
outputs: claude/ordered-list-only, 50ede1eddb, PR 1110 (reviewed, unchanged); docs/queue/ORDERED-LIST-ONLY-BUILD-FIX-REVIEW/findings.md

## Plan

Blind (this session wrote none of the work), §Reviews of `queue-measure-2026-12-22.md`, against ORDERED-LIST-ONLY-BUILD-FIX's brief and plan.
1. B1: apply nothing new; rerun the fix's two tests on `claude/ordered-list-only` at `50ede1eddb`, then the review's `b1-test.patch` claim; redo the mutant (view-only check restored), see both fail.
2. B2: read the WASM `want` against `frame-session.ts`'s and LIST-NEVER-TWICE §5 A (failed frames, forget, a replaced list).
3. CI: read run 53037755051 (both attempts) jobs `gate (product)`, `deploy`; quote names and conclusions.
4. m1: redo the mutant (opening `onError` not marking) and see `downloader.test.mjs` fail; m2, m3 read with their tests.
5. Nothing outside the brief changed: diff `443468ed25..50ede1eddb` by path.
6. Ends "ready for a trial: branch, commit", or blocked for the owner if a red product gate stands (the fix's two open faults weighed).

## Resume

2026-12-31 21:59 UTC: 2026-12-31 22:10 UTC: rerun at 50ede1eddb: server 206/4 ignored; B1 tests pass, view-only mutant fails both; m1 mutants (opening handler, shared handler) killed; m2 page and TS mutants killed; m3 reorder survives (no test, finding said unreachable). CI run 53037755051 read: deploy, parts success; product, native, lab failure. Next: read the product job log, the WASM want against TS, the on-demand red vs the spec; write findings.
2026-12-31 21:55 UTC: claimed. Next: the brief.

## Result

**Blocked for the owner.** The fix holds, but the branch is not ready for a trial: its product gate is still red on CI, on two faults the fix found and did not cause. Reviewed `claude/ordered-list-only` at `50ede1eddb` (PR 1110, draft), blind. Nothing was changed and nothing was merged. Findings and gate log are in `docs/queue/ORDERED-LIST-ONLY-BUILD-FIX-REVIEW/`.
* **B1 (checked):** server 206 passed, 4 ignored. The two exact-entry opening tests pass on WebTransport and WebSocket, and both fail when the view-only check is put back.
* **B2 (read):** the WASM `want` and its deliver/fail paths match the TS session's and LIST-NEVER-TWICE §5 A. It was built and run on CI only, because this container has no wasm32 target.
* **CI run 53037755051, both attempts (read):** `deploy` and `parts` success. `gate (product)` failed, with `contract over wasm` 40/40 and `dispatch over wasm` 74/74 passing before the failure. `gate (native)` and `gate (lab)` failed (not ported, as listed).
* **m1 and m2 (checked):** 4 mutants, all killed. m3 has no test, so its mutant survives (it was found unreachable; minor m1′).
* **Ledger:** ORDERED-LIST-ONLY-TRIAL now also waits on this review (the queue's head rule), so it cannot start on a red build.
* Fixtures and limits: loopback, Node stand-ins, CI logs read and not rerun. No browser step here, nothing timed.

**For the owner:** The two problems the review found are fixed and tested. The lossless frame is served when it rides the connection, and the WASM client speaks the new list message. The automatic checks are still red for two older reasons, and each needs your decision.

First, when the reader steps quickly on demand, the newer list replaces the older one before the frame stepped to is sent. That frame never arrives, and the viewer waits for it for ever. I recommend that the page keep naming a frame the viewer is still waiting for until it arrives. That changes nothing on the wire.

Second, one check still tests *wider*, which you decided on 12-31 to remove. Say whether this branch takes in the removal branch (PR 1102), or drops that check here. The trial waits on both decisions.
