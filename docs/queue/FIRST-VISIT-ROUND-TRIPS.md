state: done
started: 2026-12-23 01:34 UTC
heartbeat: 2026-12-23 02:02 UTC
by: bf76HNsT
outputs: claude/first-visit-round-trips faf356631, PR 698

## Resume

2026-12-23 02:01 UTC: Results, verdict, diffs, line doc pushed c5b17138a. Running gate --quick --brief; next: follow-up rows appended to the queue file, draft PR, done.
2026-12-23 01:57 UTC: Counted run done, rows pushed 7a9d8d5c5. Finding: h3 page -1 RT to the page but +1 by config: nginx QUIC slow start vs the TCP plane relayed above TCP (no slow start). Next: exploratory h3-host (quic-go) check, results into page, follow-up row on the TUN plane, PR.
2026-12-23 01:51 UTC: Counted run in progress (started ~01:53, ~25 min). deploy.diff pushed fa9fabac6. Next: results into the page, nginx -t on the diff, line doc, PR.
2026-12-23 01:49 UTC: Page pre-registered at c787b01ad (docs/transport/evidence/first-visit-round-trips.md). Counted run started 01:5x: HOST=dns NGINX_ROOTFS=<scratchpad>/img/rootfs RTTS=40,80,160 ROWS=lab/page-open/rows/first-visit-2026-12-23.json node lab/page-open/run.mjs 7 (needs nginx rootfs unpacked by digest sha256:3bcf852a, fixtures via gen_htj2k_fixtures.sh c512, fetch_openjph.sh). Next: results into the page, deploy diff, line doc, PR.
2026-12-23 01:38 UTC: Rig pushed 5818b4205 (run.mjs NGINX=rootfs of nginx:1.29-alpine by the release digest, amd64 sha256:3bcf852a, unpacked in scratchpad). nginx -V: 1.29.8, --with-http_v3_module, OpenSSL 3.5.5. Next: smoke (uncounted), then the page lab/page-open/README.md §first visit + push, then counted run: sudo HOST=dns NGINX=<rootfs> RTTS=40,80,160 node lab/page-open/run.mjs 7
2026-12-23 01:34 UTC: Claimed 01:34. Branch claude/first-visit-round-trips from claude/release-v0 2e57ee97a (not yet pushed). Next: step (1) sourced reading of deploy/ (nginx quic, Alt-Svc, HTTPS record, UDP 443 sharing), page at docs/queue/FIRST-VISIT-ROUND-TRIPS/ ... no: page on the output branch lab/page-open/; no docker daemon here, so the cell runs on a CI runner.
2026-12-23 01:34 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. `claude/first-visit-round-trips` faf356631, draft PR 698 into `claude/release-v0`. The page is `docs/transport/evidence/first-visit-round-trips.md`, pre-registered at c787b01ad.
Fixtures: S40's rig (HOST=dns: stub resolver, link_impair relays), with the release web image's nginx 1.29.8 (http_v3, OpenSSL 3.5.5) unpacked by digest, and the release's series-server (debug). Downloader page, cold. 40/80/160 ms, 7 rounds, Williams order. 13 of 126 visits VOID. One container, loopback, no loss.
- Measured: the transport on the page's own name at UDP 443 takes −1.03 RT off the dial and −1.02 off the session, with no nginx change. The prediction held at 40 and 80 ms. At 160 ms only 3 rounds paired, and all 3 won.
- Measured: the HTTPS record + HTTP/3 page take −1 RT off the TLS handshake and the page. The config then lands +0.95 RT after today's, so prediction 2 is refuted: a module waits behind the 300 KB WASM preload on nginx.
- Exploratory: quic-go keeps the −1 RT on the same rig. The TCP plane pays no slow start, so HTTP/2 is flattered here.
- Alt-Svc alone: ties. A second name at 443 pays a lookup. The dns-prefetch hint removes it (−1.00).
- Diffs on the branch, not applied: deploy-udp-443.diff (recommended), deploy-h3-held.diff (held; nginx -t syntax ok).
- Not run here: scripts/gate.sh. It stopped at its prerequisites (no WASM client; the wasm32 target is not installed). The log is in docs/queue/FIRST-VISIT-ROUND-TRIPS/gate.log. CI's gate does not fire for a PR into claude/release-v0. No new tests (lab-only options).
- Action: FIRST-VISIT-H3-FAIR and its review appended, to decide the held diff on a fair TCP plane.
For the owner: moving the picture connection to UDP 443 on the page's name saves one round trip on a first visit. HTTP/3 for the page is not yet a win on our nginx, and a fairer re-run is queued. Nothing to decide yet.
