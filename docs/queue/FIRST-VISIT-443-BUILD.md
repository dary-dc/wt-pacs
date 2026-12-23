state: done
started: 2026-12-23 08:24 UTC
heartbeat: 2026-12-23 08:34 UTC
by: oFUS8Yb2
outputs: claude/first-visit-443, b53baacb0, PR 727

## Resume

2026-12-23 08:32 UTC: 6ead45724: README §The transport on UDP 443, redirect.py run in a netns (443 reaches 4433, answer from 443; off: nothing). Next: docs/transport/evidence/udp-443.md (sources, which takes the port, networks, verdict), design.md's gap line, release line doc, gate, draft PR into claude/release-v0, FIRST-VISIT-PORT-HINT row + review appended.
2026-12-23 08:30 UTC: 519a05481 on claude/first-visit-443: WT_PORT in host-setup.sh (nat redirect 443->4433, ufw and iptables, reversible), deploy.sh's checks, tests mutated. Next: deploy/README.md §The transport on UDP 443, the evidence section in docs/transport/evidence/first-visit-round-trips.md (not on release-v0: a new evidence file first-visit-udp-443.md), line doc, gate, draft PR.
2026-12-23 08:27 UTC: Read the brief, the diff on claude/first-visit-round-trips and the deploy. Finding: deploy.sh runs compose.host.yml, where the server is not published, so the diff's publish line does nothing in the real deploy. Next: on claude/first-visit-443 (from release-v0 d38be878b) WT_PORT in host-setup.sh (a nat rule 443->4433 for the host-network server), compose.yml's publish, deploy.sh's checks, README, tests; then the evidence page section.
2026-12-23 08:24 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. `claude/first-visit-443` at b53baacb0, draft PR 727 into `claude/release-v0`. The page is `docs/transport/evidence/udp-443.md`.
Found (read): `deploy-udp-443.diff` changed the server's published port, but `deploy.sh` runs `compose.host.yml`, which empties those ports, so the diff would have moved nothing in the deploy.
Built instead: `WT_PORT=443 deploy/host-setup.sh` writes `WT_URL=https://$DOMAIN/` and one nat rule, UDP 443 on PUBLISH_ADDR to the server's 4433 (DNAT; REDIRECT for 0.0.0.0), in ufw's before.rules or in iptables live and saved. WT_PORT=4433 takes it out. The default is 4433, and the server does not move.
deploy.sh now checks the transport file against .env's WT_URL. With the transport on 443, it refuses a page that offers Alt-Svc h3. deploy/README.md §The transport on UDP 443 holds the rules and the four-network table.
Tests: new cases in host-setup_test.sh and deploy_test.sh. 8 mutants, all killed.
Measured (behaviour only): the saved rules.v4 was loaded into a network namespace and a datagram sent through a tun device. With the rule it reached 4433 and the answer left from 443; without it nothing arrived (iptables 1.8.10 nf_tables, Linux 6.18). No Docker, ufw, browser or real host.
Sharing (sourced, derived): nginx's HTTP/3 and the transport cannot share UDP 443 on one address. The HTTPS record must not say h3 while the transport holds 443 (theory). The page falls back to TCP by itself (RFC 9460 §3, §7.1.1); the transport does not.
Which takes the port (derived, provisional): the page's HTTP/3. Its gain was measured on the product viewer (page and config each −1 round trip, 7/7). The transport's gain is one DNS lookup, measured only on a loopback rig, and moving it trades one kind of firewall for another.
Action: FIRST-VISIT-PORT-HINT and its review appended. They test whether a dns-prefetch hint wins the lookup back with the transport kept on 4433.
Gate: stops at its WASM-client prerequisite here (log on the ledger). The deploy tests, links, comment budget and line-doc size all pass.
For the owner: the picture connection can be moved to the web's usual port with one setting at host setup, and moved back the same way; it is off. If you turn on HTTP/3 for the page, leave it off: the page is the better user of that port. The default is yours.
