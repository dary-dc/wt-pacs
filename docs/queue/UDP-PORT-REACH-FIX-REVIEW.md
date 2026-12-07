state: done
started: 2026-12-07 14:09 UTC
heartbeat: 2026-12-07 14:09 UTC
by: VH8859ti
outputs: findings in this file; nothing built, nothing merged (the work ledger)
## Resume
Done 2026-12-07 14:09 UTC. Nothing owed by this row; the fix loop closes here (second round, no blocker). No line doc owns the subject on this
branch (`docs/lines/` has no transport or deploy line), so none was touched.
## Result (2026-12-07 14:09 UTC)

Second round of the fix loop, by a session that wrote neither `UDP-PORT-REACH.md` nor its fix. Read: `UDP-PORT-REACH-REVIEW.md`,
the fix's diff (`4d551c56a..0164c9118`), and every line it cites at `claude/release-2026-12-07` (`972b5fe3b`). Sources re-fetched
2026-12-07 and checked by exact string match. **B1 and B2 closed; no blocker; nothing else changed** (the diff touches only
`UDP-PORT-REACH.md`, struck in place plus a dated §Correction, and V0-INVENTORY's pointer). Fixtures: none; nothing run.

* **B1 closed** (*read* against the code). The collision holds: `websocket::bind(config.bind, config.wt_port, …)` at
  `server.rs:85`; `compose.host.yml:7` passes `--websocket`; web publishes `${TLS_PORT:-443}:443` at `compose.yml:72`. Published
  mode: `server-start.sh:26,31` pass `"$@"` and no `--port`, so `command: ["--websocket"]` keeps container port 4433 and the
  three compose lines are right; TLS on the listener (`websocket.rs:138`, ALPN `:98`), the URI kept (`:134`, `:150`, `:159`), no
  server ping (`:192-193`), `entrypoint.sh:2,25` substituting five names, template `:30`, `:64`, `:101`, `Containerfile:54,84`: all
  as stated. H1-H3 cover host mode; the new idle-timeout point is sound.
* **B2 closed.** The firewall page holds both sentences verbatim: "rule BOX-BLOCK-UDP443 blocks UDP port 443 (QUIC) per default in
  order to force browsers to use TCP" (S12, the fix) and "traffic must be blocked by a manually created rule…" (the review, said of
  that vendor's remote-access clients). The trade table, "no shares published" and the order (WebSocket behind nginx, then T6,
  then the port after a trial) follow; the owner's paragraph is replaced and the old one struck, not dropped.
* **Sources S6, S8-S11**: every quoted string found verbatim (nginx proxy and WebSocket pages, capabilities(7), Docker's run
  reference, which prints `host-gateway` in code style).
* **Nits, none blocking** (for the build row): m1 `websocket.rs:71` is a blank line; the contract is `:72`. m2 published mode's
  `location /id/` answers on TCP 443 only when `TLS_DIR` holds a certificate (`entrypoint.sh:16-17`); a run without one has no
  443 listener, so say it beside the change. m3 H2: web's healthcheck dials `127.0.0.1:8765` (`compose.yml:76`), which fails once
  nginx listens on a non-loopback `PUBLISH_ADDR` only. m4 "whichever starts second fails" assumes docker's userland proxy (the
  default) holds the host port; without it the server binds and gets nothing from outside: broken either way, verdict unchanged.

**For the owner, in plain words.** The corrected port study now says the right thing. Putting our backup connection (the
WebSocket) behind the web server on port 443 is a few lines of setup in the standard deploy, and in the host-network deploy it needs
a small server option or the backup dropped there, because the server opens its backup on the same number as its main port. Moving
the main connection to UDP 443 is a trade: one firewall product blocks UDP 443 by default to force browsers onto TCP, while strict
firewalls that open only the usual web ports would let 443 through and not 4433, and nobody publishes which is more common. So the
backup moves first, the page learns to switch to it by itself, and the main port moves only after a try on a real network. I
checked every quote and code line again; four small notes are left for whoever builds it. No decision is asked of you now.
