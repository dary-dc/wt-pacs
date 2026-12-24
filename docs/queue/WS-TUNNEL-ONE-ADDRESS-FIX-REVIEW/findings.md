# WS-TUNNEL-ONE-ADDRESS-FIX-REVIEW: findings (2026-12-24, blind)

Reviewed: PR 792, `claude/ws-tunnel-one-address` `ef73c46ce..e572c9760` (three commits), against the brief
(`docs/queue-measure-2026-12-22.md` §WS-TUNNEL-ONE-ADDRESS-FIX) and §Reviews. The reviewer wrote none of the work.

## Claims rerun

* CI run 51532499138 on `e572c9760` (`claude/release-ws-tunnel-one-address`, the same commit): deploy, parts, gate
  (product, lab, native) all success.
* Locally (this cloud container, loopback, `cargo test --release --lib named_reader`): the new
  `a_named_reader_takes_no_place_unless_behind_a_proxy`, `a_named_reader_is_ignored_unless_behind_a_proxy` and
  `behind_a_proxy_each_named_reader_is_bounded_by_its_own_address` pass. The full gate was not run here; CI's is read.
* n1's named default, re-read: the pinned index `sha256:c9366b8c…` → amd64 manifest `sha256:04a92789…`, layer
  `sha256:82736a35…`, `/etc/nginx/nginx.conf`: `worker_processes  auto;`, `worker_connections  1024;`. `deploy/nginx/`
  sets neither and the entrypoint writes only `conf.d/default.conf`, so the default holds. `HANDSHAKE` (10 s,
  `websocket.rs:39`) covers TLS and the upgrade (`websocket.rs:171-180`), as the sentence says.

## Mutant redone

| mutant | result |
| --- | --- |
| M4 without the flag, the header's place taken as well as the socket's (`websocket.rs:160`: `\|\| header("x-real-ip").is_some()`) | killed by the new test; the other two stay green |

## Findings

No blocker. m1 and n1 are closed as the brief planned; nothing else changed (the line doc's one row is the status).

* **n1 (note, no action).** Under M4 the new test fails by a panic in its helper `ws_tls` ("TLS with the QUIC
  certificate", `server.rs:1528`): the first dial holds both places, so the second dial's TCP is closed before TLS. The
  test's own assert message is reached only by a mutant that refuses after TLS. It is red either way; a wording matter.
* **Simpler form looked for.** One test of six lines and two labelled sentences; nothing simpler gives the claim.

Not merged (the row's output). ready to merge: claude/ws-tunnel-one-address, e572c9760df5cd31a1f1bdd7dcaec69ad1352746
