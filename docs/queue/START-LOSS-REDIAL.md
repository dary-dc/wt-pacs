state: done
started: 2026-12-23 10:03 UTC
heartbeat: 2026-12-23 10:12 UTC
by: ixRYs3Yi
outputs: claude/start-loss-redial, 3fbc435f5, PR 736

## Resume

2026-12-23 10:11 UTC: 11:55 draft PR 736 (claude/start-loss-redial 3fbc435f5 into claude/release-v0). Gate steps log pushed. Next: read CI's gate on 3fbc435f5, then ledger.py done.
2026-12-23 10:10 UTC: 11:35 fix pushed (firstDial re-dials any failure under survival; docs corrected in place; client line doc). Dispatch ts 740/740, downloader ts 52/52 locally. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/START-LOSS-REDIAL/gate.log, draft PR into claude/release-v0, done.
2026-12-23 10:08 UTC: 11:15 repro pushed 5eebe9168 (fails on release-v0 over ts and ws: 'dial refused', 'WebSocket dial failed (code 1006)'). Fix in firstDial (any failure re-dialled under survival, up to tries) passes, two mutants killed. Next: full dispatch+downloader rigs, node tests, docs (ARCHITECTURE §A dial that never settles, client/README clause row), gate, draft PR.
2026-12-23 10:06 UTC: 10:50 read: the trial's miss is not a loss after open. Its first picture came from the cache (cfg.cache, serveKept) before the app link dialled (native 'dial' at +2.2 s, picture at ~+1.1 s); the link closed 1006 before its 'open', so openSession rejected, firstDial rethrew a non-timeout error, command() sent failed -1, consumer rejected. In WS/WT no macrotask separates open from 'started'. Next: rig repro of a first dial lost outright on ts and ws (fake-session gets ?client=ws), fix firstDial under survival, branch claude/start-loss-redial from release-v0 d38be878b.
2026-12-23 10:03 UTC: claimed. Next: the brief.

## Result

Done: draft PR 736, `claude/start-loss-redial` `3fbc435f5` into `claude/release-v0`, at base `d38be878b`.
Cause (read from the trial's rows and the code, not run on the emulator): the session was not lost after its open. The first picture came from the cache before the app's link dialled. The link then closed 1006 before its `open`. `firstDial` retried only a `DialTimeoutError`, so it rethrew, `command` sent `failed` −1, and `consumer.js`'s "failure before `started`" ended the start. The step that ends it is `firstDial`. In WS and WT nothing separates the open from `started` (derived).
Reproduced in the dispatch rig, headless Chromium with the fake transport in the worker (`fake-session.ts` gains `?client=ws`). On the base it fails over TS ("dial refused") and over the WebSocket client ("the WebSocket dial failed (code 1006)").
Fix: under `survival`, `firstDial` re-dials any failure up to `tries`. Tests: `aFirstDialLostOutrightIsDialledAgain` (ts and ws) and `aFirstDialLostAtEveryTryFailsByName`, replacing `aRefusedFirstDialFailsAtOnce`. Both fail on the base, and two mutants are killed.
Measured here: dispatch/ts 740/740 and downloader/ts 52/52. Node tests, type-check, comment budget, the pinned bundle and the line-doc size pass. Not run: the full gate and the -wasm rigs, because no WASM pkg is built in this container. `contract/run.mjs` exits 2 for the same reason. `check_links` has 3 misses, in files this branch does not touch. CI's gate does not run on this branch or on PRs into release-v0, so the merge's push is the CI check. Log: `docs/queue/START-LOSS-REDIAL/gate.log`.
Docs corrected in place: ARCHITECTURE §A dial that never settles, WIRE.md, admission.md, the client README; `docs/lines/client.md` updated.
Limits: a fake transport on desktop Chromium. Nothing ran on a phone or emulator, and nothing against the app shell's link (not on release-v0).
For the owner: if the network changes in the viewer's first second, the page now tries again instead of showing an error. The price: a server that is really unreachable or misconfigured is reported after about 5 attempts and 4 s of waiting (derived), not at once.
Owner decision: whether that delay is acceptable. The alternative is to keep refusals immediate and accept the miss, since a browser cannot tell a refusal from a dropped network.
