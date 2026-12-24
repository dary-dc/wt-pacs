state: started
started: 2026-12-24 01:48 UTC
heartbeat: 2026-12-24 02:19 UTC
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
