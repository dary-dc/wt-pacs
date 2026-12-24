# TLS-READ-ONCE-REVIEW: findings

Blind review of PR 804, `claude/tls-read-once` at `b3fcee06d` (merge base = `claude/release-v0` tip `8d8f81d40`, so the merged tree is the branch's tree). 2026-12-24.

## Scope
Seven files, all inside the brief: `server/src/transport/{server,websocket,banner}.rs`, `docs/WIRE.md` (the banner line's mention), `docs/defaults.md`, `docs/merge-readiness.md`, `docs/lines/transport.md`. No reader of `ws_user_timeout_ms=` remains (`git grep`, server, lab, scripts, docs).

## The form
One parse: `Identity::load_pemfiles` in `run_server`; the WebSocket's `rustls` config is derived from that `Identity` (chain and key DER), not from the files. This reaches the brief's "parsed once into a chain and key" with one parse fewer than parsing to rustls and converting to `Identity`. `bind_any` holds the fallback order (`--bind`, else `[::]` dual-stack, else `0.0.0.0`) for both; the two binds did share their whole order, so the helper is in, per the brief's rule. The TCP side's socket matches tokio's `TcpListener::bind` (SO_REUSEADDR, backlog 1024) and now sets dual-stack explicitly. No simpler form found.

## Claims rerun (this container, loopback; P-256 self-signed test certs)
* `cargo test -p series-server`: 166 passed, 4 ignored; with `--features telemetry`: 172 passed, 4 ignored.
* `cargo check -p series-server --no-default-features --all-targets` and `--features cert-compression --all-targets`: green.
* `scripts/comment_budget.sh` ok; every line doc within 12 288 bytes (`transport.md` 12 273); `check_links.py`: 3 unresolved, the same 3 as on `8d8f81d40`.
* `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no `client/transport/wasm/pkg`; nothing installed): `gate.log`.
* CI: `gate.yml` runs on pushes to `claude/release-*` and on PRs into other branches only, so no CI gate exists for PR 804; it runs on the merge push. `claude/release-v0` at `8d8f81d40`: gate and image green.

## Mutants (each applied alone, the named test run, reverted)
| mutant | test | outcome |
| --- | --- | --- |
| WebSocket given a second identity parsed from a different pair of files (the brief's mutant) | `quic_and_the_websocket_present_one_certificate` | killed (WebSocket TLS rejects) |
| identity error names only the cert | `a_key_file_without_a_key_fails_the_start_naming_it` | killed |
| no `TCP_USER_TIMEOUT` on the listener | `an_accepted_websocket_socket_carries_the_user_timeout` | killed |
| WebSocket re-parses the same two files | `quic_and_the_websocket_present_one_certificate` | survives: behaviourally identical, expected; the shape is held by the code, not a test |
| a UDP socket on the port bound before the identity is read | `a_key_file_without_a_key_fails_the_start_naming_it` | survives (m1) |
| `[::]` set v6-only | `a_server_that_cannot_listen_fails_with_its_own_error` | survives (m3): no test reaches a default bind over IPv4 |

## Blockers
None.

## Minors (for the end-of-file gathering row; no fix row)
* m1. `a_key_file_without_a_key_fails_the_start_naming_it`'s last assertion ("QUIC bound before the key was read") cannot fail: any socket `run_server` bound is dropped by its error return before the check runs. Drop it, or say the order is held by `build_endpoint` needing the identity.
* m2. `docs/merge-readiness.md`'s row keeps the old locations `server.rs:242-273; websocket.rs:63-75` and the verdict "keep: two libraries" beside its correction; the location cell could name `bind_any`.
* m3. The TCP side now sets dual-stack explicitly (a fix on a host with `bindv6only=1`, theory); no test shows an IPv4 client reaching the default `[::]` bind on either listener.

ready to merge: claude/tls-read-once, b3fcee06d
