state: done
started: 2026-12-31 20:29 UTC
heartbeat: 2026-12-31 21:53 UTC
by: 1xCznbtH
outputs: claude/ordered-list-only, 50ede1eddb, PR 1110

## Resume

2026-12-31 21:42 UTC: Fixes pushed at 50ede1eddb. CI: deploy green, wasm rigs 40/40 74/74; product red at viewer run_check on-demand (~20%: a replaced list drops a frame stepped to before written; build's, not this fix's; old client fails 3/14 too). Re-ran failed jobs of run 53037755051 to read later steps. Next: read rerun, write result, done.
2026-12-31 21:02 UTC: CI on 32f5860757: product failed on line-doc size (fixed at 50ede1eddb), deploy green, native failed (expected, not ported). Next: read CI on the new commit.
2026-12-31 20:50 UTC: All fixes pushed at 32f5860757; run_wire ts/ws pass here. Next: gate --quick --no-browser --brief, then read CI on PR 1110, then done.
2026-12-31 20:39 UTC: B1 22aaf3a925; B2 WASM want 7aaab3b754 (host cargo check only; no wasm32 target here), wasm rigs back in run_browser.sh; m1-m3 + tests mutated; refusals.html/ask-during-fill.html ported to want. Next: other wasm callers (viewer/lab?), docs, gate --no-browser, PR 1110 CI read.
2026-12-31 20:31 UTC: B1 done at 22aaf3a925 (opening ask checked by arrive; WT+WS tests, mutant killed). Next: B2 the WASM session speaks want {order, forget}, session-adapter.js; then m1-m3 in downloader.js/frame-session.ts; m4 the build page; gate; PR 1110 CI.
2026-12-31 20:29 UTC: claimed. Next: the brief.

## Result

**Done; the product gate on CI is still red, on two faults that belong to the build, not to this fix** (`on-demand-step.md` here). Branch `claude/ordered-list-only` at `50ede1eddb`, PR 1110 (draft) updated. Never merged.
* **B1** (checked): `parse_opening_ask` only parses; `arrive` checks the opening list against view and exact. Tests `an_opening_ask_of_an_exact_entry_is_served` (WebTransport) and `…_rides_the_websocket_upgrade`; the old view-only check as their mutant fails both. An out-of-range opening ask is now refused like any list (`WIRE.md` §The opening ask corrected in place). Server 206 passed, 4 ignored.
* **B2** (checked on CI): the WASM session speaks `want(order, forget, onFrame, onError)`. `request_frame`, `fill_frames`, `end_stream`, `fill:` and the per-ask timeout are gone; `session-adapter.js` needed no change. CI run 53037755051 attempt 2: `deploy` success, `parts` success; in `gate (product)`, `contract over wasm: 40/40`, `dispatch over wasm: 74/74`, and the viewer check passed over `wasm`. The wire pages (`refusals.html`, `ask-during-fill.html`) now speak `want`: ts and ws pass here against the real server (64/64, 2/2, 3/3); wasm was not run here, and CI's run stopped before them.
* **m1–m3** (checked): one handler for a frame failed on its way. It marks the frame had whatever list it came under, and the TS session names every failed frame. `forget` is taken after the unchanged-list return. New tests, each mutant killed. **m4:** the build's page corrected in place.
* **Still red (checked):** (1) `run_check.sh` on demand fails about 1 run in 5, before this fix too (3 of 14 runs on the build's page). Two quick steps send `want [1]` then `want [2]`; the newer list replaces the older before 1 is written, so 1 never comes. That breaks "a replaced want keeps the frame it asked". (2) The `--strip --preset wider` check always fails, because the branch refuses *wider*. `gate (native)` and `gate (lab)` fail as the build lists (not ported).
* Fixtures and limits: loopback, headless Chromium, no wasm32 target in this container (WASM built and run on CI only). Nothing timed.

**For the owner:** The review's two blockers are fixed. A press on the lossless frame that rides the connection is now served, and the WASM client speaks the new list message, so the product builds and its WASM checks pass. Once CI could run further, two older problems showed. When the reader steps quickly, the page can lose a frame it asked for and wait for it for ever. And one check still tries the *wider* setting, which this branch turns off. You need to decide whether a replaced list should keep the frame the reader stepped to, and whether the *wider* check goes while lists only is on trial.
