state: done
started: 2026-12-07 13:18 UTC
heartbeat: 2026-12-07 13:21 UTC
by: GwRU9gMj
outputs: this file (findings; nothing built); UDP-PORT-REACH-FIX and UDP-PORT-REACH-FIX-REVIEW appended to `docs/queue-2026-12-05.md` (the fix loop); `docs/queue/V0-INVENTORY.md` §1's ports line points here
## Resume
Done 2026-12-07 13:21 UTC. Nothing owed by this row; the fix loop is UDP-PORT-REACH-FIX, then its review.
## Result (2026-12-07 13:21 UTC)

Blind review of `docs/queue/UDP-PORT-REACH.md` (at `ddf9ba1a8`). Every source was re-read on 2026-12-07 and every deploy claim was
read at `claude/release-2026-12-04` (`abc59e2c7`); `claude/release-2026-12-07` (`972b5fe3b`) changes neither `deploy/compose*.yml`,
`server/` nor `client/transport/`. **Two blockers** (B1 the deploy change, B2 "443 is never worse"), four nits. The sources are sound.

**Quotes: all verbatim, at the sections named** (checked by exact string match on the fetched texts, whitespace folded):

* S1 RFC 9308 §2 and §8, RFC 9312 §3.1, §4.5 and §4.6, RFC 8952 §1.2: every quoted string found, in the section cited.
* S2 SIGCOMM 2017 §7.2: all three quotes verbatim (the paper prints "path’s" with a typographic apostrophe).
* S3 arXiv:1612.07816v1 (ETH TIK report 366, 2016-12-22), the authors as named: all four quotes verbatim.
* S4 blink-dev *Intent to Ship: WebTransport reliability attributes*, 2026-10-07: both fragments verbatim.
* S5 Fetch §2.9: the step verbatim; the bad-port table lists neither 443, 4433 nor 4434 (re-read).
* S6 nginx *WebSocket proxying* and S7 kernel `ip-sysctl` (`ip_unprivileged_port_start`): verbatim.
* "4 004 ms" and "2 ms": `docs/ARCHITECTURE.md` §The TCP fallback, as quoted (*measured* there, headless Chromium, 6 rounds).

**The deploy as read: correct.** WebTransport on UDP 4433, the pair's exact server on 4434 (`compose.yml`); nginx publishes TCP 443
only and has no `quic` listener, so UDP 443 is free; `--websocket` is passed only by `compose.host.yml`; `EVERY_SERIES` writes
`wt_url` as `$WT_URL/id/<hex>` (`scripts/series-root.sh:24`); `entrypoint.sh` derives `https://` and `wss://` origins from `WT_URL`.

**B1 (blocker): the deploy change is incomplete, and "no server change" does not hold for host mode.**
* The server's WebSocket listener binds TCP on the *transport's own port*: `websocket::bind(config.bind, config.wt_port, ...)`
  (`server/src/transport/server.rs:85`); the client says so too ("The server's TCP listener shares its QUIC port's number",
  `client/transport/ts/ws-session.ts:20`). Host mode with `--port 443 --websocket` therefore binds **TCP 443** on `PUBLISH_ADDR`,
  the address web already publishes `${TLS_PORT:-443}:443` on: one of the two fails to start (*derived* from the code, not run).
  Host mode with the WebSocket behind nginx needs either a WebSocket port apart from the transport's (a server change) or the
  WebSocket dropped there.
* Published mode runs no `--websocket` (`compose.yml` gives the server no `command`), so the change must add it there; the list omits it.
* The server's WebSocket listener speaks TLS (it is bound with `cert_pem` and `key_pem`), so nginx's `location /id/` must be
  `proxy_pass https://…` with the upgrade headers, not a plain upstream; and in host mode web (bridge network) reaches the host's
  server only through a host-gateway address. Neither is in the list.
* What the fix writes: the change per mode (published, host), each line it touches, and whether a server change is needed.

**B2 (blocker): "443 is never worse except on a network that blocks UDP 443 alone (*theory*, rare)" is not supported, and "costs
nothing" in the owner's paragraph rests on it.** Firewall documentation publishes exactly that rule as practice: "traffic must be
blocked by a manually created rule … in order to force … client browsers to use TCP instead of QUIC on UDP port 443", the rule a
"Deny" on "the service object for UDP 443" (a network firewall's admin guide, *How to Block UDP Port 443*, read 2026-12-07 at
documentation.campus.barracuda.com/wiki/spaces/SEP/pages/54428382; a web search returns the same advice from several other firewall
and inspection-proxy vendors, not quoted here). On such a network with outbound UDP otherwise open, WebTransport on UDP 4433 passes
today and on UDP 443 it would not; and since the page does not fall back by itself (T6), the move turns a working session into
four seconds of blank viewer there. So the honest statement is a trade, both sides *theory*: 443 wins on default-deny networks
that open HTTP/3, 4433 wins on default-allow networks that deny UDP 443 to force inspection; no source gives their shares. The fix
states it so, says whether the move should wait for the page's own fallback (T6) or for a measurement (HOSTNET-CHECK,
MOBILE-ROUND-RUN), and corrects the owner's paragraph in place.

**The derived steps otherwise hold.** "A default-deny firewall that opens HTTP/3 opens UDP 443 and not 4433" follows from RFC
9308 §8 and RFC 9312 §3.1 and §4.6. "TCP 443 through nginx for the WebSocket" holds and gains one point the row did not make: behind
nginx the WebSocket presents nginx's certificate, which the browser verifies, where on TCP 4433 it presents the server's (a
self-signed one is pinned by hash for WebTransport only; a WebSocket has no hash pinning).

**Nits.** n1: "4.4 % of clients could not use QUIC **on UDP 443**": S2 never names the port; drop the port or source it. n2:
S2's 4.4 % counts clients and S1's 3–5 % counts networks; say which in the owner's paragraph. n3: `ufw allow 443/udp` matters in host
mode only; a published port goes around ufw (`deploy/README.md` §Run it, line 52). n4: once the transport holds UDP 443, nginx must
never get `listen 443 quic` on that address, and a DNS HTTPS record advertising `h3` would send the page's HTTP/3 attempts to the
series server; one README rule.

Fixtures: none; sources and the repository's code only. Nothing run.

**For the owner, in plain words.** The study that suggested moving our transport to port 443 quoted its sources correctly, and
its reading of today's setup is right. Two things in it need correcting before anyone builds it. First, the server today opens its
backup connection (the WebSocket) on the same port number as its main one, so putting the main one on 443 in the host-network
setup would collide with the web server, which already holds 443 for the page; the plan needs either a small server change or a
different shape, and a few more lines of web-server configuration than it listed. Second, it said 443 "costs nothing", but some
company firewalls deliberately block UDP 443, and only 443, to force browsers onto inspectable TCP; on such a network our
transport works today on 4433 and would stop working on 443, and the page does not yet switch to the backup by itself. So 443 is a
trade, not a free win: better on strict networks that only open the usual web ports, worse on networks that single out 443. The
fix row rewrites the recommendation that way and says what should come first.
