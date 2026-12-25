state: done
started: 2026-12-25 15:46 UTC
heartbeat: 2026-12-25 16:00 UTC
by: dMY7iKh5
outputs: claude/both-down-flake, 9c1b24b91, PR 893

## Resume

2026-12-25 15:52 UTC: pushed d2fb27ab1 (the test fix; mutation red locally). CI before-fix run 51809837699 at df5a8fa23, after-fix run to follow at d2fb27ab1. next: collect both runs' artifacts into docs/queue/BOTH-DOWN-FLAKE/, write results, gate, PR
2026-12-25 15:50 UTC: pushed e03481e15 (pre-registered page docs/client/evidence/a-decoder-timeout-in-a-later-test.md) and df5a8fa23 (workflow both-down-flake.yml); before-fix CI run 51809837699 in progress. next: fix the test (end crash and need worlds, guard on a 10000 ms deadline), push, second CI run
2026-12-25 15:49 UTC: cause found locally: the crash world (aCrashIsRecovered) and startOnNeed leave decoders owing frames; their real 10 s decodeMs timer fires ~10.7 s into the run and posts a 'failed' into whichever later test is reading posted. next: CI loop workflow on claude/both-down-flake, before and after the fix
2026-12-25 15:46 UTC: claimed. Next: the brief.

## Result

Done: the test, not the product. `claude/both-down-flake` at `9c1b24b91`, draft PR 893 into `claude/release-v0`.
Cause (read, then measured): every world of `downloader.test.mjs` is a module copy whose timers outlive its test, all posting into one `posted`. `aCrashIsRecovered` left decoder 1 owing frames 0 and 1 (already lost once); its real 10 s decode deadline fired ~10.7 s into a ~11.5 s run and posted `decoder 1 answered nothing in 10000 ms (lost 2 times)` into whichever later test was running.
Fix (`d2fb27ab1`, test only): the crash world and `startOnNeed` answer what their decoders owe before ending; any `failed` naming the default 10 s deadline fails the run by name. No longer timer.
Measured on ten `ubuntu-24.04` runners, Node 22.22.0, the test file alone (behaviour, not a reader's time): 2 red in 200 before (`df5a8fa23`, run 51809837699, both CI's exact message on the both-down test), 0 in 200 after (run 51810093433). The six-re-dials test was not red in these 400. Mutant (the crash world not ended): red on every run, by name. Protocol pushed first at `e03481e15`; raw rows at ledger `ada0c704a`.
Product: nothing to do. In the browser a downloader is one worker and its decoders end with it; the handshake error stays the reason when both carriers are down.
Not run: `scripts/gate.sh` (the container lacks `wasm-pack` for its prerequisite; nothing installed); CI's gate does not run on PRs into `claude/release-v0`.
For the owner, in plain words: the red check was not the viewer telling a reader the wrong thing. One test left a pretend decoder waiting on a frame; ten seconds later its alarm went off while a different test was listening, and that test heard the wrong message. The tests now tidy up after themselves and fail loudly if one ever forgets again.
Page: `docs/client/evidence/a-decoder-timeout-in-a-later-test.md`.
