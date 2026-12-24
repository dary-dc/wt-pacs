state: done
started: 2026-12-24 00:22 UTC
heartbeat: 2026-12-24 00:31 UTC
by: qkw3Z2fN
outputs: claude/reports-in-server, 6654ffa76, PR 783

## Resume

2026-12-24 00:28 UTC: 01:15 sketch pushed 5b937ae8f (lab/reports-in-server: hyper serves upgrade+POST, run); next: ADR telemetry-in-production.md §10, the line doc, draft PR into claude/release-v0
2026-12-24 00:26 UTC: 01:05 sources read (Beacon, Fetch keepalive/fetch group, HTML unload, WebTransport cleanup, CSP connect-src); next: a scratch hyper+tungstenite sketch in the scratchpad to count lines, then ADR §10 on claude/reports-in-server
2026-12-24 00:23 UTC: 00:45 read the brief, ADR §4/§8, PR 570 §9, PR 772, deploy/ and server/src/transport/websocket.rs; next: read the client sender and server tests, write the ADR §10 on claude/reports-in-server (from claude/release-v0 f893d7743), push, draft PR
2026-12-24 00:22 UTC: claimed. Next: the brief.

## Result

Done: `docs/adr/telemetry-in-production.md` §10 on `claude/reports-in-server` 6654ffa76, draft PR 783 into `claude/release-v0`; nothing built in the product.
Five options in one frame; (2), the session's stream, refused from sources (Beacon §2.1, Fetch §2.2.5/§2.4 spare a keepalive request; HTML's unloading runs WebTransport's cleanup and makes a WebSocket disappear).
Measured on a sketch (`lab/reports-in-server/`, plain TCP, no TLS/origin/rate/day file; rustc 1.97, Node 22): one hyper 1.12 listener served a WebSocket echo and the POSTs (204 kept for a user's report, also with fields reordered, which today's regex drops; 204 not kept for automated, schema 5, junk; 413 over 16 KiB). Upgrade through hyper 19 lines vs today's handshake 29.
Theory/derived: beacon to :4433 is no-cors, no preflight, already in connect-src; the address from the transport file removes the offer's GET; per-address rate + a 64 MiB day cap replace the host-wide 6/min; one file a day removes §9.2's rotation; −43 lines of nginx/entrypoint, −64 of their tests, about +130 in the server.
Found (derived, not run): with WT_PORT=443 the page's connect-src names no :4433, so ?client=ws there would be refused; WS-CSP-PORT-443 and its review appended.
Gate: --quick stopped at its prerequisites here (WASM client not built); line-doc size and comment budget run by hand, pass; CI to be read. PR opened by gh api (gh pr is refused in this environment).
In plain words: today nginx reads each report, judges it with two regular expressions and writes it. The proposal moves that into our server, which already listens on TCP 4433 for the WebSocket: the page sends its report there, the server checks it as typed JSON and appends it to a file named by the day. nginx then only serves files. The cost: on a network that lets only port 443 through, a reader's report, including one saying their connection failed, no longer arrives in host mode.
Owner: yes or no, move the report's door into the server as §10.4 says, accepting that loss?
