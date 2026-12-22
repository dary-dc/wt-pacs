state: done
started: 2026-12-22 17:24 UTC
heartbeat: 2026-12-22 17:54 UTC
by: XCLBkKSK
outputs: claude/websocket-fallback-build 3c3a66c82, PR 650

## Resume

2026-12-22 17:52 UTC: 19:40 docs pushed in merge 3c20f2d81 (PR 622 merged in; evidence §Built, design.md Decided/T6, ARCHITECTURE, CLIENTS, wire, paths-inventory, line doc). Next: gate --brief (log to the ledger), then draft PR into claude/release-v0, then done.
2026-12-22 17:49 UTC: 19:05 viewer check pushed (client/viewer/fallback-check.mjs; rows in lab/websocket-fallback/rows/: release-v0 fails 5 of 11, built passes 11). Next: docs (evidence §Built, transport design.md line, ARCHITECTURE race section, CLIENTS.md), line doc, gate, PR.
2026-12-22 17:34 UTC: 18:25 race removed baf90804f. Next: client/viewer/fallback-check.mjs (UDP swallowed via a node UDP relay, no WebTransport, silent session, both down, an outage), then docs and the line doc.
2026-12-22 17:34 UTC: 18:15 C pushed 0e309fc54. Next: remove the race (race-session.ts, contract/race.ts, adapters, build.sh, absence lists), then the viewer check, docs.
2026-12-22 17:32 UTC: 18:05 B pushed: claude/websocket-fallback-build 0620ec59d (downloader fallback + IndexedDB memory, contract clause, 6 unit tests failed-first and mutated). Next: C (lost(proved) sets overWebSocket), then race removal, then viewer check (client/viewer/fallback-check.mjs), docs.
2026-12-22 17:25 UTC: 17:35 read brief, design (claude/websocket-fallback 79b19c1a4) and review m1-m5; branch claude/websocket-fallback-build from release-v0 524e57ed0 (local). Next: B (dial-failure fallback + IndexedDB memory in the downloader worker), then C, then race removal, tests, viewer checks.
2026-12-22 17:24 UTC: claimed. Next: the brief.

## Result

Done: PR 650 (draft, into `claude/release-v0`), `claude/websocket-fallback-build` 3c3a66c82. B `0620ec59d`, C `0e309fc54` (reverts alone, checked), the race removed `baf90804f`, the viewer's check `5a4864d87`, PR 622's page merged in with m1–m5 closed and §Built (`3c20f2d81`).
Rules built: the WebSocket after a WebTransport dial that never reached the server (marked `unreached` in session.ts), only the page's first dial remembered for the host a day (IndexedDB in the worker, read at the start); a refusal or both down move and remember nothing; a remembered host whose WebSocket fails comes back to WebTransport and is forgotten; a session proved silent finishes the page on the WebSocket, unremembered.
Lines: product +74 −48; contract +24 −158; downloader tests +105 −1; viewer check +222.
Measured on the product's viewer (headless Chromium 159, loopback, UDP/TCP relays adding no delay, 40 × 38 KB HTJ2K frames, one run a case; behaviour, not a reader's time): before (524e57ed0) UDP swallowed fails at 4 s, a silent session gives no result in 120 s, no WebTransport fails at once; built, 11 of 11 checks pass: UDP swallowed fills over the WebSocket at 4 148 ms then 137 ms on reopen; silent, outage, both down and no-WebTransport cases as specified. Rows: lab/websocket-fallback/rows/.
Tests failed first (8 checks against 524e57ed0) and mutated (8 downloader mutants, 2 contract mutants, each caught).
Not run here: the full gate stops at the missing WASM package (no wasm-pack in this container; log in docs/queue/WEBSOCKET-FALLBACK/gate.log); its other client steps run by hand, all green but the two that need WASM (steps.log). CI's gate does not run on this branch or on PRs into release-v0.
Not measured: Safari, a phone, a real link, a field rate; the network change is a 5 s outage of both relays (no new address, no change event).
In plain words: the viewer now switches to its backup connection by itself when the fast one cannot work, and only then. On a network that blocks it, the first page of the day waits about 4 seconds and then works; later pages that day open at once. A browser without the fast connection works at once. A connection that goes silent mid-download (what Safari on macOS 15 does) finishes over the backup instead of waiting longer and longer. A server that is down, or a series it refuses, does not switch anyone. The old "race both" code is deleted. Still to see on real devices.
