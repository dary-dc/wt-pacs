state: done
started: 2026-12-24 05:05 UTC
heartbeat: 2026-12-24 05:13 UTC
by: HSsKrkxB
outputs: claude/tls-read-once, b3fcee06d, PR 804

## Resume

2026-12-24 05:11 UTC: 9fb71d88b pushed on claude/tls-read-once (code, tests, docs; both mutants fail). Next: gate --brief --log /tmp/wt-ledger/docs/queue/TLS-READ-ONCE/gate.log, draft PR into claude/release-v0, line doc transport.md.
2026-12-24 05:08 UTC: Claimed; branch claude/tls-read-once from release-v0 8d8f81d40. Next: one PEM parse (Identity), bind_any for UDP+TCP, banner line out, tests.
2026-12-24 05:05 UTC: claimed. Next: the brief.

## Result

Done: draft PR 804 (`claude/tls-read-once` 9fb71d88b code, then the line doc) into `claude/release-v0`.
The PEM pair is parsed once, into the `Identity`; the WebSocket's `rustls` config is built from it (the second parse in `websocket.rs` is gone). One helper, `bind_any`, does the `--bind` / `[::]` dual-stack / IPv4 fallback for UDP and TCP and carries the dual-stack flag to both. It was kept because the two binds share their whole fallback order. The banner's `ws_user_timeout_ms=` line, `websocket::user_timeout` and WIRE.md's mention are gone.
Behaviour changed: the TCP side now sets dual-stack explicitly (before, it relied on the kernel's `bindv6only` default) and logs a fallback warning; the WebSocket bind error reads `WebSocket listener (TCP) on <label>, port <n>`; the identity error names both files.
Checked: new `quic_and_the_websocket_present_one_certificate` (mutant: WebSocket served from another key, fails it); new `a_key_file_without_a_key_fails_the_start_naming_it` (mutant: error naming only the cert, fails it); the user-timeout tests pass.
Gate: the full gate stops at its prerequisites in this container (no WASM toolchain, `client/transport/wasm/pkg` missing; nothing installed, per the procedure). Its server steps were run by hand and are green: tests with and without `telemetry`, three feature checks, comment budget (`docs/queue/TLS-READ-ONCE/gate.log`). CI's gate on PR 804 is still to be read by the review.
Fixtures: loopback only, a P-256 self-signed test cert; the IPv4 fallback is not exercised here (this host has IPv6).
For the owner, in plain words: the server used to read its certificate files twice, once for each kind of connection, and had two copies of the "try IPv6, else IPv4" code. It now reads the files once and has one copy. Nothing a reader sees changes, and one banner line nobody read is gone.
