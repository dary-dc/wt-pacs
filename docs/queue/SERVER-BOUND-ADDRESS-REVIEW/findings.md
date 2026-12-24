# SERVER-BOUND-ADDRESS-REVIEW: findings (2026-12-24)

Reviewed: PR 817, `claude/server-bound-address` at `7145fc00b` (three commits on `claude/release-v0` `26b25aeed`, which it contains).
Fixtures: a cloud container, loopback only, the `us_cine_smoke` series; behaviour only, no time quoted.

## Checked (measured, this container)

* Files touched: `server/src/transport/{server,banner,mod}.rs`, `server/src/lib.rs`, `server/tests/probe.rs`,
  `client/native/src/transport.rs`, `lab/switch-client/src/run.rs`, `docs/lines/native.md`. Nothing outside the brief.
* Tests rerun: series-server 169 lib + 7 + 1 + 5 (probe.rs) pass; native-client 17 pass (1 ignored); switch-client 25 pass.
* Mutants redone (`mutants.txt`): the address read back as the asked port 0 fails the new test; `--websocket` binding
  the asked port fails it; the banner naming the asked port fails all 5 of probe.rs's tests (the author recorded 3 of 5:
  a count, not a claim, difference).
* `main.rs`'s behaviour: the binary at the base and at the PR, `--bind 127.0.0.1 --port 47433`, with and without
  `--websocket`: stdout banners byte-identical but for log timestamps (`b-old.txt`, `b-new.txt`, the last pair run).
  `--port 0 --websocket`: the PR's banner names the bound port for both `wt_url` and `ws_url`; the base's names port 0.
* `--websocket` with port 0: TCP binds the QUIC endpoint's port (`server.rs` `BoundServer::bind`). If that TCP port is
  taken, `bind` fails with the bind error; it does not retry. Stated in the PR; acceptable for a test-only port 0.
* Probes: the only in-process callers of the server (`client/native` `serve_with`, `lab/switch-client` `serve`) no longer
  probe. Remaining `bind("127.0.0.1:0")` hits outside `server.rs` are relays, control sockets and clients kept bound, not
  probes. The server's own fixture (`free_port_for_both`, `until_bound`) is SERVER-TEST-PORTS's, already queued.
* Form: one type, `BoundServer { bind, local_addr, serve }`, with `run_server` kept as `bind` then `serve`, so `main.rs`
  is untouched. A free function returning `(SocketAddr, impl Future)` was looked for: it needs the same state captured
  in the future and reads no simpler. No simpler form found.
* Line doc on the merged tree: `docs/lines/native.md` 11 543 bytes, under 12 288. Comment budget ok.
* CI: no gate had run on `7145fc00b` (a PR into `claude/release-v0` runs none; the author's "CI's gate on the PR covers
  both" did not hold). Pushed as `claude/release-server-bound-address` per §Merges: gate run 51594217656 green on `7145fc00b`, every job (parts, deploy, gate native, product, lab), product and browser steps included.

## Minors (no fix row)

* m1: `server/README.md`'s flow still names `run_server` as the box that binds and prints the banner; it could name
  `BoundServer::bind` and `serve`. Still true through `run_server`.
* m2: `run_server`'s and `serve`'s doc comments repeat the same sentence about `STOPPING` and 250 ms.
