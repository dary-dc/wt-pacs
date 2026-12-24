state: done
started: 2026-12-24 07:02 UTC
heartbeat: 2026-12-24 07:28 UTC
by: SmpFTfjV
outputs: claude/ws-tunnel-one-address, e572c9760, PR 792

## Resume

2026-12-24 07:25 UTC: waiting on CI gate run 51532499138 (product job running); then done
2026-12-24 07:15 UTC: waiting on CI gate run 51532499138 at e572c9760; then done
2026-12-24 07:05 UTC: local gate cannot run (wasm-pack absent, no install); waiting on CI gate run 51532499138 at e572c9760
2026-12-24 07:05 UTC: e572c9760 pushed to claude/ws-tunnel-one-address and claude/release-ws-tunnel-one-address (CI); local gate --quick running; next: gate log to ledger, CI read, done
2026-12-24 07:04 UTC: n1 labelled at 122b26e39; next: line doc, gate, CI on claude/release-ws-tunnel-one-address
2026-12-24 07:04 UTC: m1 test pushed at 743e8a5b2 (M4 killed: the second dial's TCP closes before TLS); next n1: label theory in deploy/README.md and admission.md with the image's 1024 worker_connections
2026-12-24 07:02 UTC: claimed. Next: the brief.

## Result

Done. On `claude/ws-tunnel-one-address` (PR 792), three commits up to `e572c9760`; nothing else changed.
m1: new test `a_named_reader_takes_no_place_unless_behind_a_proxy` (`server.rs`): two places in all (ten an address),
no `--websocket-behind-proxy`, two dials naming one reader, both admitted. Green as written; M4 redone (the header's
place taken without the flag as well) kills it: the second dial's TCP closes before TLS (measured, loopback, this container).
n1: `deploy/README.md` and `admission.md` label the handshake bound *theory* and name it: `worker_connections 1024`
per worker, `worker_processes auto`, read from the pinned `nginx:1.29-alpine-slim` image's own `/etc/nginx/nginx.conf`
(amd64 layer, fetched by digest), two connections a tunnel, each held at most the 10 s `HANDSHAKE` deadline.
`admission.md` lists the new test. Line doc `docs/lines/transport.md` at 12 288 bytes, within its bound.
Gate: CI run 51532499138 on `claude/release-ws-tunnel-one-address` (the branch already holds `claude/release-v0`'s tip) green,
all five jobs. Local gate not run: `wasm-pack` is absent in this container and is not installed (log in this row's folder).
For the owner: the review's two small points are closed. A server not behind nginx can no longer have a test-passing bug
in which a reader's claimed address also uses up places, and the docs now say plainly that the limit on connections
being set up behind nginx is reasoned, not measured, and what that limit is. The review of this fix is next.
