state: done
started: 2026-12-24 01:48 UTC
heartbeat: 2026-12-24 02:38 UTC
by: tQ1qGV6s
outputs: claude/ws-tunnel-one-address ef73c46ce, PR 792

## Resume

2026-12-24 02:19 UTC: Lab gate red on 6dabeba2c (Sessions literals under telemetry missed the field), fixed ef73c46ce, feature tests green locally; pushed to claude/release-ws-tunnel-one-address: wait for that gate run, then ledger.py done.
2026-12-24 02:17 UTC: Done: PR 792 (draft into claude/release-v0), branch fa22f4546 with release-v0 8d8f81d40 merged in; after-run 51488821300 deploy green (another reader opened). Pushed fa22f4546 to claude/release-ws-tunnel-one-address for the full gate. Next: ledger.py done.
2026-12-24 02:09 UTC: Before shown: gate run 51486715382 deploy step 12 on eeab8dcf4: one reader opened=16, another reader opened=0 refused=1, the 17th refused. Fix+docs 6dabeba2c pushed to claude/release-ws-tunnel-one-address for the after-run. Next: read that run's deploy job, evidence section, PR.
2026-12-24 01:58 UTC: Fix 486fc5d76 on claude/ws-tunnel-one-address (tests mutated). Before-run: gate 51486715382 deploy job on eeab8dcf4. Next: docs (deploy/README §The WebSocket on 443, WIRE §How many sessions, defaults.md, evidence/admission.md dated section, transport design line), push to claude/release-ws-tunnel-one-address for the after-run, gate --quick, PR.
2026-12-24 01:55 UTC: Before: eeab8dcf4 (dialer deploy/websocket_readers.mjs + gate deploy step) pushed to claude/ws-tunnel-one-address and claude/release-ws-tunnel-one-address; read the deploy job of that push (expect red: another reader refused). Next: the fix (--websocket-behind-proxy, X-Real-IP), Rust test, mutate.
2026-12-24 01:51 UTC: Picked form (1): nginx sends X-Real-IP, the server takes it under --websocket-behind-proxy (compose.yml's server only; compose.host.yml overrides the command). Next: code on claude/ws-tunnel-one-address from claude/release-v0 f893d7743, Rust test, then the 17-session deploy check pushed alone to claude/release-ws-tunnel-one-address (before), then the fix (after).
2026-12-24 01:48 UTC: claimed. Next: the brief.

## Result

Done: draft PR 792 into `claude/release-v0`, `claude/ws-tunnel-one-address` `ef73c46ce` (release-v0 `8d8f81d40` merged in). CI's full gate is green on it (run 51490333231, pushed to `claude/release-ws-tunnel-one-address`).
Shown first, measured on the gate's deploy job (behaviour, no time; fixture: compose.yml on a GitHub runner, the 3-frame grey-16 series, test cert, one runner address plus one container address).
- Before (`eeab8dcf4`, run 51486715382): one reader held 16 WebSockets through nginx, another reader's first was refused, and the 17th was refused.
- After (`6dabeba2c`, run 51488821300): 16 held, the other reader opened, and the 17th was still refused.
Fix, form (1):
- nginx sends `X-Real-IP $remote_addr`.
- Under the new `--websocket-behind-proxy` flag (only `compose.yml`'s `server`, whose TCP nginx alone reaches), the server takes the place at the upgrade request by that address: 400 if no address is named, 503 past the bound.
- Form (2), exempting nginx, was rejected: one reader could then take all 256 places.
- What it adds: a flag, a header read, and a second admission point. Behind the proxy a place is taken after TLS, so handshakes in flight are bounded by nginx, not by the 256.
Tests, each mutated: two `server.rs` tests (bounded per named reader; header ignored without the flag) and `compose_test.py` (the flag only on the tunnelled server). The origin check is unchanged.
Limits: rootless podman's TCP forward not run (it may rewrite sources as §2026-12-08 found for UDP); readers behind one NAT are still one address. The local gate could not run whole (no wasm-pack here): server tests with every feature set, the compose tests and the comment budget were run locally.
Evidence: `docs/transport/evidence/admission.md` §2026-12-24. Also updated: deploy/README.md, WIRE.md, defaults.md, the transport design's Decided row, and the line doc.
For the owner: the published site's fallback connection goes through the web server, so our server saw one address for every fallback reader and let only 16 in at once across everyone. The gate showed a second reader turned away. Now the web server passes each reader's address on, and the server counts by it, but only on the listener where the web server is the only caller. The review row WS-TUNNEL-ONE-ADDRESS-REVIEW is next. Merging is the coordinator's, at your word.
