# REPORTS-IN-SERVER-DESIGN-FIX-REVIEW: PR 783, `claude/reports-in-server` `316903e9e`

Blind review, 2026-12-24, of the fix `6654ffa76..316903e9e` (`docs/adr/telemetry-in-production.md` §10, one line of
`docs/lines/release.md`) against `docs/queue/REPORTS-IN-SERVER-DESIGN-REVIEW/findings.md` B1, B2, m1 to m3 and the fix row's plan.
`claude/release-v0` at `f893d7743` is an ancestor, so the merged tree is the branch's. Docs only; nothing built or run but the checks below.

## B1: closed

* §10.1 (3) is now judged at its best: (1)'s server code with the beacon to `/id/` on the page's origin through nginx's tunnel, no new
  `location`. Read at `316903e9e`: `websocket.conf` proxies `/id/` with `proxy_set_header Host $host`, so `Origins::SameHost` passes the
  beacon; `compose.host.yml` gives web `WS_UPSTREAM: ""` and the server `--bind ${PUBLISH_ADDR} --websocket` on 4433.
* H2 and H3 are named as `UDP-PORT-REACH.md`'s host-mode table counts them (rows H2, H3, read on `claude/work-ledger`), and the page's
  server flag is rightly dropped: that flag was for a server on `--port 443`, and the deployment's host-network server keeps 4433 with
  UDP 443 redirected to it (`host-setup.sh:22-24`, read). ufw: `host-setup.sh:47` allows 443/tcp and 4433/tcp (read), so the page's n3
  ("in H2 web's TCP 443 and 8765 need rules too") is met for 443, and 8765 is on loopback when TLS is served (`entrypoint.sh:18`, read).
* "Whether a proxying hop meets 'nginx serves files only'" is answered, and left to the owner; §10.6 now asks (a) host mode as now with
  the loss, or (b) H2. The tunnel's one-address cost (`websocket.rs:116` admits `peer.ip()`, read) is stated and has its row
  (WS-TUNNEL-ONE-ADDRESS), as the queue's same-day rule asks.

## B2: closed

* The "19 against 29" claim is withdrawn in place and labelled. Today's handshake from `let mut url` to the deadline is 23 lines
  (`websocket.rs:141-163`, counted). tungstenite 0.28.0's `create_response_with_body` calls `create_parts`, which refuses a method other
  than `GET`, a version below HTTP/1.1, no `Connection` token `Upgrade`, no `Upgrade: websocket`, a `Sec-WebSocket-Version` other than
  `13`, and a missing key (source: the 0.28.0 crate from crates.io, `src/handshake/server.rs`, read 2026-12-24): as the ADR says.
* The config (`MAX_FOD_LEN` for message and frame), the origin check, the deadline and those checks are named as owed in §10.4 step 1.

## m1 to m3: closed

m1: 20 + 18 + 6 = 44, and line 109 is `${VISIT_REPORT}`, line 2 names `VISIT_REPORT` (read). m2: one form, `POST` on any path, the start
names `/visit-report`. m3: `from` absent kept in any schema; `telemetry.js:111` sends `from` (read).

## Nothing else changed

The diff touches §10's diagram line, the (3) column of the frame, 10.1 (3), 10.2, 10.3's row, 10.4 step 1, 10.6, and the release line
doc's one line: each inside B1, B2 or m1 to m3. `check_links.py`: 3 unresolved before and after, none in a changed file. Line docs within
12 288 bytes (`release.md` 12 274). No CI ran (not a `claude/release-*` branch; docs only). Comment budget: no code changed.

## No blocker. Minors (for the gathering row)

* n1. H2's "about 4 lines": the `listen 443 ssl` that takes `PUBLISH_ADDR` is in `entrypoint.sh`'s `TLS_LISTEN` (line 19), not the
  template, and web then needs `PUBLISH_ADDR` in its `environment` (one more compose line); `TLS_PORT`'s remap no longer applies on the
  host's network. "About" still covers it.
* n2. §10.4 steps 2 and 4 give `reports_url`'s `/id/` form for published mode only; under (b) host mode writes it too. One clause.
* n3. The sketch's 19 lines include the spawned echo loop (lines 64-70), which today's 23 do not; the verdict "about equal" holds either way.

ready to merge: claude/reports-in-server, 316903e9e
