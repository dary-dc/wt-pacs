state: done
started: 2026-12-24 00:46 UTC
heartbeat: 2026-12-24 00:50 UTC
by: PfqLCM46
outputs: claude/reports-in-server, 316903e9e, PR 783

## Resume

2026-12-24 00:50 UTC: Done: B1,B2,m1-m3 in 316903e9e on claude/reports-in-server (PR 783); WS-TUNNEL-ONE-ADDRESS + review appended (ed6031f85); next: ledger.py done
2026-12-24 00:47 UTC: Read findings B1,B2,m1-m3, ADR §10, UDP-PORT-REACH H2/H3, tungstenite 0.28 create_parts; next: edit §10.1 (3), §10.2 upgrade count, §10.3 m1, §10.4 step 1, §10.6 on claude/reports-in-server, push
2026-12-24 00:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `docs/adr/telemetry-in-production.md` §10 corrected in place on `claude/reports-in-server` `316903e9e` (PR 783); nothing built.
B1: §10.1 (3) judged at its best: (1)'s server code with the beacon to `/id/` on the page's origin through nginx's tunnel, unread, no new
location; host mode's H2 (web on the host's network: about 4 lines of compose and setup, one entrypoint name, no ufw change, web loses the
bridge's isolation) and H3 (bridge route, ufw rule possibly owed) named, with no server flag needed since the server keeps 4433 (derived).
A proxying hop meets "user data received and controlled by our server", not the words "files only" (nginx already proxies the WebSocket).
B2: the "19 against 29 lines" claim withdrawn; counted like for like (derived): about 28 against today's 23, one parser being the reason
for hyper; tungstenite 0.28's `create_response_with_body` checks quoted from source; the config, origin check and deadline owed in §10.4 step 1.
m1 (18 lines, the line-2 comment), m2 (`POST` on any path, the start names `/visit-report`), m3 (`from` absent kept in any schema) closed.
Found: behind the tunnel every peer is nginx, so the 16-an-address WebSocket bound is host-wide in published mode (derived, not run):
WS-TUNNEL-ONE-ADDRESS and its review appended. Checked: links (3 unresolved, as before), comment budget, line doc 12 274 bytes; no gate run (docs only).
For the owner, in plain words: the report can move into our server either way; the open part is whether, on the host-network deployment,
readers whose network only lets the usual web port through should still have their reports (and the WebSocket) reach us, which costs
putting nginx on the host's network.
Owner: move the report's door into the server, yes or no; if yes, (a) host mode as now, losing those readers' reports, or (b) web on the host's network (H2)?
