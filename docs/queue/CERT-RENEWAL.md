state: started
started: 2026-12-06 03:37 UTC
heartbeat: 2026-12-06 03:48 UTC
by: 18X6xKRR
outputs: claude/cert-renewal, from claude/deploy-plain-http (in progress)
## Resume
Read: the server loads its identity once at start (`server/src/transport/server.rs` run_server, `websocket.rs` tls_acceptor);
`deploy/server-start.sh` runs it under `timeout $RESTART_AFTER` whatever the certificate; README §3 names the dev certificate's
14-day hash limit as the timer's reason. Plan (one restart, no new server code): the timer only for the minted certificate
(`server_start_test.sh` checks it, a stub `timeout`); `deploy/renew.sh`, the hook: copy the pair in whole, restart the running
servers, `nginx -s reload` in web; test with two supplied certificates from a test CA swapped across `check.mjs --restart` on the
release binary (building in /home/user/cert, branch claude/cert-renewal from claude/deploy-plain-http 982ee4ebc).
Done (claude/cert-renewal): `cdc775281` the timer only for the minted certificate, `server_start_test.sh` with a stub `timeout`
(mutant killed); `975892653` `deploy/renew.sh` and `renew_test.sh` in the gate (four mutants killed). Next: the swap test (two
certificates from a test CA, the release binary, `check.mjs --url http://127.0.0.1:<p>/ --fill 0 --restart CMD`), then README §Renewal.
Then: `c6ab2c63a` lab/cert-swap (10 of 10 swaps stepped exact, the bare server back in 108-128 ms; self-signed mutant 2 of 2 failed),
`7a67fdade` deploy/README.md §Why each step *Renewal* and its run, docs/lines/release.md. Next: `scripts/gate.sh --quick --no-browser`
(running; wasm-pack installed to build the WASM client), the draft PR into claude/release-2026-12-07, the review row, done.
