state: done
started: 2026-12-24 10:29 UTC
heartbeat: 2026-12-24 11:25 UTC
by: 2QiFrhVF
outputs: claude/reports-in-server-build 6280cb2bf (merge 8c14ea0d5), PR 795; CI mirror claude/release-reports-behind-tunnel

## Resume

2026-12-24 11:23 UTC: CI run 51571431711 at 6280cb2bf: deploy, lab, native, parts green; product gate running; result drafted; then ledger done
2026-12-24 11:03 UTC: 6280cb2bf: telemetry-check compares the send to the transport file's reports_url; waiting on CI for 6280cb2bf on claude/release-reports-behind-tunnel
2026-12-24 10:59 UTC: ec4f5da0c pushed and mirrored; CI run 51569088369 on claude/release-reports-behind-tunnel being read; then ledger done
2026-12-24 10:49 UTC: CI mirror run 1 red: notices stale (fixed 61c8100dc) and gate.yml's telemetry step still read nginx's receiver (fixed); next: read CI on claude/release-reports-behind-tunnel, then finish
2026-12-24 10:38 UTC: 8c14ea0d5 pushed (PR 795 branch) and mirrored to claude/release-reports-behind-tunnel for CI's gate; local: server tests 181 ok, deploy/client/dev tests ok; local gate stops at the WASM prerequisite (no wasm-pack here); next: read CI, append the BY-HAND fix row, finish
2026-12-24 10:36 UTC: merge pushed 8c14ea0d5 on claude/reports-in-server-build; next: cargo test -p series-server, scripts/gate.sh --brief, mutants, CI mirror claude/release-reports-behind-tunnel, fix row for BY-HAND
2026-12-24 10:32 UTC: merge of claude/release-gather-6 into claude/reports-in-server-build in progress locally (not pushed): server side resolved by plan (a), new test + 2 mutants killed; next: the 17 deploy/client/docs conflicts, then commit and push
2026-12-24 10:29 UTC: claimed. Next: the brief.

## Result

`claude/release-gather-6` merged into `claude/reports-in-server-build` (no rebase), PR 795 updated: merge `8c14ea0d5`, tip `6280cb2bf`.
Plan (a) built: under `--websocket-behind-proxy` a request's reader is `X-Real-IP` (none: 400) for an upgrade's admission place and a
report's rate alike; `reports_url` already goes through nginx's `/id/` when `WS_URL` is set. New test: behind the proxy two readers'
reports counted apart, 400 with none; it fails with the rate on the socket's peer (mutant), and #792's 503 test fails with the place not
held (mutant). Also: the server's receiver keeps schema 5 (#807's page; at 1..=4 every report would have been dropped: test and mutant);
compose with no exact service, the server behind the proxy keeping reports; entrypoint tests of TLS_ADDR and WS_URL's origin;
nginx's receiver, `visit_kept_test.py` and the dev host's receiver gone. Found by CI and fixed, 795's own: THIRD_PARTY_NOTICES stale
(hyper, hyper-util, time), and gate.yml's telemetry step still read nginx's receiver (now the server's, on a supplied certificate, 443).
Checked: `cargo test -p series-server` 181 ok here; deploy, dev-server and viewer tests ok here; the local gate stops at its WASM
prerequisite (no wasm-pack in this container); CI on the mirror `claude/release-reports-behind-tunnel` at `6280cb2bf` green, every job (run 51571431711).
Appended BY-HAND-REPORTS and its review: `deploy/BY-HAND.md` and `by-hand.yml` still install nginx's removed receiver.
Fixtures: loopback tests on this container; CI's standard Linux runner, one compose host; no real reader network, no host run.
In plain words: behind nginx each reader's reports and connections are now counted at its own address, not nginx's.
Owner: with `WEB_HOST_NETWORK=1` the server's TCP is reachable directly, so it cannot trust nginx's header and every tunnelled reader
still counts as one address there; keep that as a named limit, or have the server trust `X-Real-IP` only from nginx's address.
