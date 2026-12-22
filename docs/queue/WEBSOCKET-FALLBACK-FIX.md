state: done
started: 2026-12-22 21:11 UTC
heartbeat: 2026-12-22 21:28 UTC
by: npmNnMYS
outputs: claude/websocket-fallback-build, 52cdc7db3, PR 650

## Resume

2026-12-22 21:26 UTC: 22:45 code, checks, rows, docs pushed (c31a2901f); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/WEBSOCKET-FALLBACK-FIX/gate.log, PR 650 body, done
2026-12-22 21:23 UTC: 22:20 probe reworked (remember at fallback, forget when probe reaches: a probe-first memory lost hosts on pages closed within 4 s), fallback-check 18/18 pushed; next: review's blip-check copied to client/viewer/ uncommitted, rows to lab/websocket-fallback/rows/, then m2 + §Built + line doc
2026-12-22 21:15 UTC: 21:55 probe 587a29812 pushed; fallback-check.mjs edited (held TCP, blip-at-open cases, the probe's way back), uncommitted; cargo build --release series-server pack-series running; next: run fallback-check and the review's blip-check (copied to client/viewer/, not committed), then m2 and §Built
2026-12-22 21:14 UTC: 21:40 probe + tests pushed (587a29812), 7 mutants caught; next: blip-check.mjs and fallback-check.mjs with held TCP on the viewer, then m2 wording
2026-12-22 21:12 UTC: 21:25 read the brief and findings on claude/websocket-fallback-build 3c3a66c82; next: tests first (probe, way back, m1) in client/transport/downloader.test.mjs, then the probe in downloader.js
2026-12-22 21:11 UTC: claimed. Next: the brief.

## Result

Done 12-22. B1, m1, m2 closed on `claude/websocket-fallback-build` `52cdc7db3` (PR 650 updated, draft, not merged).
B1 (**measured**): the host is still remembered at the fallback; one WebTransport dial beside the WebSocket session, closed at once, forgets it when it reaches the server; on a page opened over the WebSocket from memory the same dial is the way back sooner than a day. The brief's order (remember only if the probe is also unreached, `587a29812`) lost the memory on a page closed within Chromium's ~4 s handshake timeout behind a UDP block, so it was reordered (`4e6d4fb90`).
The review's `blip-check.mjs`, run unchanged: next page on WebTransport 20 of 20 (was the WebSocket 14 of 20); `fallback-check.mjs` with TCP held while down: 18 of 18, UDP swallowed still remembered, blips at 1/3/5 s not remembered. Rows: `lab/websocket-fallback/rows/2026-12-22-{fix-be09e0471,blip-at-open-94b5a705d}.txt`.
m1: the idle network-change test asserts the page stays off the WebSocket (mutant caught). m2: §Built's outage paragraph corrected in place; a dated fix section added.
Tests fail 5 checks on `3c3a66c82`; 8 mutants each caught. Lines: product +14 −4, tests +35 −9, viewer check +25 −10.
Fixtures: headless Chromium, loopback, relays adding no delay, a held connection accepting at once; behaviour only, not a reader's time; no phone, no real link.
Not run: the full gate stops at the missing WASM package (`gate.log`), as for the PR and the review; no CI workflow triggers on this branch. Link check (4 unresolved) and the line doc's size (over 12 288) are failing on `3c3a66c82` already.
Left (**theory**): a page closed within the probe's one round trip after a blip keeps the day's memory; the probe adds one handshake per first dial over the WebSocket.
In plain words: if the network drops for a few seconds just as a study opens, the viewer still uses the backup connection for that page, but it now checks the fast one once in the background and, when it gets through, goes back to it from the next page rather than staying on the backup all day.
