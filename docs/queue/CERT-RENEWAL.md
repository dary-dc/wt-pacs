state: done
started: 2026-12-06 03:37 UTC
heartbeat: 2026-12-06 03:57 UTC
by: 18X6xKRR
outputs: claude/cert-renewal at 7a67fdade (from claude/deploy-plain-http 982ee4ebc: cdc775281 the timer, 975892653 the hook and its test, c6ab2c63a lab/cert-swap, 7a67fdade the README and line doc); draft PR 500 into claude/release-2026-12-07, not merged; PR body and gate log in CERT-RENEWAL/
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
Done. CERT-RENEWAL-REVIEW (already in the table) is next; PR 500 carries PR 498's commits, its base branch.
## Result
1. **Which**: one restart, no new server code. The server reads its certificate once at start; `deploy/renew.sh` (certbot's
   deploy hook, or by hand) copies the renewed pair into `TLS_DIR` whole, restarts the running servers and reloads nginx.
2. **Timer**: `RESTART_AFTER` now applies only to the minted dev certificate (its 14-day hash limit is the timer's only reason,
   README §3); a supplied one runs under `timeout 0`. Both test scripts in the gate; five mutants killed.
3. **Measured** (2026-12-06, one cloud container, loopback, bare release binary, 3-frame grey HTJ2K series, playwright Chromium
   with the test CA in NSS): 10 of 10 page-open swaps stepped exact on the new leaf; server back 108-128 ms after the stop;
   a self-signed mutant leaf failed 2 of 2. Rows `lab/cert-swap/rows/2026-12-06.tsv` on the branch.
4. **Limits**: no container stop/start in the gap (no docker daemon), certbot and nginx's reload not run, no real link.
5. Gate `--quick --no-browser` OK, 48 steps (skips named in the PR body).
6. **For the owner, in plain words**: until now a real certificate was picked up only when the server happened to restart
   every 9 days, and nginx not at all until restarted by hand. Now the renewal tool calls one script that drops the new files
   in and restarts the media server once; each open page loses its connection for about a tenth of a second plus the
   container's restart, re-dials on its own and carries on with the next frame, as it already does after any restart. The
   web server reloads without dropping anyone. A reload with no restart at all is possible but is more code for an event every
   two months; not built. Host step (yours): `ln -s "$PWD/deploy/renew.sh" /etc/letsencrypt/renewal-hooks/deploy/wt-pacs`.
