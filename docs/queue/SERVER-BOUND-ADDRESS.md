state: done
started: 2026-12-24 13:05 UTC
heartbeat: 2026-12-24 13:17 UTC
by: Y3s7jyAu
outputs: claude/server-bound-address, 7145fc00b, PR 817

## Resume

2026-12-24 13:11 UTC: c2 pushed: probe.rs reads the port from the banner (mutant: banner prints asked port -> 3 probe tests fail). native 17/17, switch-client 25/25 pass. Next: gate, line doc, fix row for server.rs test fixture's own probes, PR.
2026-12-24 13:09 UTC: c1 pushed: BoundServer::bind/local_addr/serve, port 0 test mutated (2 mutants fail). Next: client/native + lab/switch-client tests, probe.rs via banner, server test fixture probes, gate, PR.
2026-12-24 13:05 UTC: claimed. Next: the brief.

## Result

Done: draft PR 817 (`claude/server-bound-address` 7145fc00b into `claude/release-v0`).
`BoundServer::bind` binds and prints the banner, `local_addr` reads the address back, and `serve(stop)` accepts. `run_server` is the two in sequence, so `main.rs` and the existing tests are unchanged. `--port 0` is accepted. Under `--websocket` with port 0, TCP binds the QUIC endpoint's port. The banner's `wt_url`/`ws_url` name the bound port.
Probes removed: `client/native` `serve_with` and `lab/switch-client` `serve` bind port 0 and dial the address they read back. `server/tests/probe.rs`'s child server starts on `--port 0` and its port is read from the banner's `wt_url=` line, so that probe is gone too.
Measured (behaviour only, loopback, cloud container): the new port-0 test fails under two mutants, the address not read back and the WebSocket on the asked port. A banner naming the asked port fails 3 of probe.rs's 5 tests (`docs/queue/SERVER-BOUND-ADDRESS/mutants.txt`). series-server tests pass as is (169) and with telemetry (175); native-client 17, switch-client 25. `gate.sh --quick --no-browser --parts lab,native` is green (`gate.log`).
Not run: the gate's product part, which needs the built WASM client that this container lacks the tools to build, and the browser steps. CI's gate on the PR covers both.
Found: the server's own test fixture (`free_port_for_both`, `until_bound`, the dial retries) still probes. SERVER-TEST-PORTS and its review are appended to fix that.
For the owner, in plain words: test servers used to pick a port by briefly opening and closing one, then hoping it stayed free. Sometimes another program took it, and the test failed for no reason of its own. The server can now be asked for any free port and report which one it got, so those tests no longer guess. Running the server for real works exactly as before.
