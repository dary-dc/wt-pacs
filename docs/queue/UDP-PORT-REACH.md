state: done
started: 2026-12-06 11:46 UTC
heartbeat: 2026-12-06 11:49 UTC
by: 5VbHSGaK
outputs: this file (findings and the recommendation; the brief names no branch, nothing built); `docs/queue/V0-INVENTORY.md` §1's ports gap points here
## Result (2026-12-06 11:49 UTC)

1. **Who drops UDP** (*sourced*, §Sources): 3 to 5 % of networks block all UDP (RFC 9308 §2); in Google's 2016 video data 4.4 % of
   clients could not use QUIC ~~on UDP 443~~ (*corrected 2026-12-07*: S2 names no port, §Correction n1), "commonly found in corporate networks", 0.3 % more rate-limited, no whole ISP blocking (S2);
   "UDP impairment is especially concentrated in enterprise networks" (S3); one mobile operator says it rate-limits UDP (S3). No
   published measurement of hospitals or of captive Wi-Fi was found: hospitals are read as enterprise networks (*derived*), a captive
   portal blocks everything until its conditions are met (RFC 8952), so the port does not matter there before login.
2. **443 against 4433/4434** (*derived* from sources; no source compares the ports directly): a default-deny firewall that opens HTTP/3
   opens UDP 443 and not 4433; a firewall that blocks QUIC by name blocks UDP 443 and, being default-deny, 4433 too; RFC 9312 §4.6
   expects "an increased need to allow UDP traffic on ports used for QUIC", and HTTP/3 is UDP 443 "by convention" (§3.1). RFC 9308 §8
   advises the UDP port matching the TCP one. ~~So 443 is never worse except on a network that blocks UDP 443 alone (*theory*, rare);~~ **Retracted 2026-12-07**: a trade, and
   a firewall that blocks UDP 443 alone ships as a default (§Correction B2);
   an unregistered port "might lead to blocking" (RFC 9308 §8). The one PlanetLab table that splits ports is confounded for 443 by
   the testbed's own binding rules, its authors say (S3): no number is taken from it.
3. **Chrome with UDP blocked** (*sourced* and *measured here*): no TCP path for WebTransport: "Chromium does not currently support
   HTTP/2 fallback" (Chromium intent to ship, 2026-10-07, S4). The dial fails after 4 004 ms when the datagrams are swallowed, 2 ms on
   an ICMP refusal (*measured*, `docs/ARCHITECTURE.md` §The TCP fallback, headless Chromium). The product page does not fall back by
   itself: `?client=ws` is a hand-typed link, the race is the lab's (`docs/CLIENTS.md`). 4433 and 4434 are not Fetch "bad ports" (S5).
4. **The deploy today** (*read*, `claude/release-2026-12-04`): WebTransport on UDP 4433, the WebSocket on TCP 4433 (host mode only,
   `--websocket`), the pair's exact series on 4434; nginx holds TCP 443 and speaks no HTTP/3, so **UDP 443 is free**.
   `EVERY_SERIES=1` already serves a series and its AV1 view's exact and level series from one server and one port; only the
   optimal-quality pair (`--profile pair`) needs 4434.

**Recommendation (provisional until a real network is tried; the owner's: the host).** (a) The transport on **UDP 443**, one port:
`EVERY_SERIES` for every deploy, 4434 kept only while the optimal-quality pair is served (folding it into the one server is a
build row's question, not checked here). (b) The WebSocket fallback reached on **TCP 443 through nginx** (its tunnel mode, S6), since
the networks that drop UDP are the fallback's whole audience and a default-deny firewall that drops UDP still passes TCP 443; TCP 4433
is the least likely port to pass there (*derived*). (c) The page falling back by itself (race or a timed retry) is T6, the owner's.
**What the deploy changes** (*theory*, nothing run; **incomplete, and "no server change" does not hold for host mode**: §Correction
B1 replaces this list): compose publishes host `443/udp` to the container's 4433 (published mode, no
server change); host mode (`compose.host.yml`) runs `--port 443`, which uid 10001 can bind only with `CAP_NET_BIND_SERVICE` or
the host's `net.ipv4.ip_unprivileged_port_start` at 443 or below (kernel doc, S7: per namespace, and host mode shares the host's);
rootless podman's publish of 443 needs the same sysctl on the host (*derived*); `WT_URL=https://$DOMAIN/` (web's policy follows it:
`entrypoint.sh` derives the origins from `WT_URL`); a `location /id/` in nginx tunnelling the upgrade to the server's TCP port
(the WebSocket dials the transport file's host, port and path: with `EVERY_SERIES` the path is `/id/<hex>`, which nginx does
not use today; single-series `/` collides with the page and would need the WebSocket URL apart, a client change); README's `ufw allow
443/udp` and its checks' 4433 lines. **Removes**: TCP 4433 and, with the pair folded, port 4434. **Adds**: one nginx location and a
capability or sysctl. Fixtures: none; every number is a published source's or a run already in `docs/`.

No owner decision is asked by this row; the port change is a deploy change for the release after, and the host is the owner's (T1,
T6, T7, T8, T11 wait for it). Owed: a build row (deploy, nginx, README checks), then HOSTNET-CHECK or MOBILE-ROUND-RUN tries UDP 443
and TCP 443 from a guest or corporate Wi-Fi and a cellular link.

**For the owner, in plain words.** Our transport (WebTransport) rides on UDP, and some networks, mostly company and institutional
ones, drop UDP; published counts put that at 3 to 5 % of networks. When that happens, Chrome has no plan B for WebTransport: the
viewer sits blank for about four seconds and fails. Today we use port 4433 (and 4434 for a second server). Firewalls that let any
UDP out almost always let UDP 443 out first, because that is where every browser's HTTP/3 traffic goes; a firewall that allows
only the usual web ports never opens 4433. ~~So moving the transport to UDP 443 costs nothing and reaches more networks;~~ (**retracted 2026-12-07**: a trade; the
corrected paragraph is §Correction, *For the owner*) the web page
already uses TCP 443 and nothing uses UDP 443 on our host, so it is free. For the networks that drop UDP entirely, our backup
(the WebSocket, over TCP) should also live on 443, behind the web server, rather than on 4433, which such networks are the most
likely to close. One server and one port is enough for everything but the optimal-quality pair. None of this was tried on a real
restrictive network; it is reasoning from published measurements, to be checked on a real hospital-like or guest Wi-Fi.

## Sources (read 2026-12-06)

* S1 RFC 9308 (QUIC applicability). §2: "Measurement studies have shown between 3% [Trammell16] and 5% [Swett16] of networks block
  all UDP traffic"; §8: "there are no requirements that servers use a particular UDP port for QUIC"; "it is usually appropriate to
  register (if necessary) and use the UDP port number corresponding to the TCP port"; "the use of ports that cannot easily be mapped
  to a registered service name might lead to blocking". RFC 9312 (QUIC manageability) §3.1: "HTTP/3 uses UDP port 443 by convention
  but various methods can be used to specify alternate port numbers."; §4.6: "therefore, some networks block UDP traffic."; "there is
  also an increased need to allow UDP traffic on ports used for QUIC."; §4.5: "QUIC applications are encouraged to fall back to TCP if
  early packets do not arrive at their destination".
* S2 Langley et al., *The QUIC Transport Protocol: Design and Internet-Scale Deployment*, SIGCOMM 2017, §7.2: "4.4% of clients are
  unable to use QUIC, meaning that QUIC or UDP is blocked or the path's MTU is too small. Manual inspection showed that these users are
  commonly found in corporate networks, and are likely behind enterprise firewalls. We have not seen an entire ISP blocking QUIC or
  UDP."; "The remaining 0.3% of users are in networks that seem to rate limit QUIC and/or UDP traffic."
* S3 Edeline, Kühlewind, Trammell, Aben, Donnet, *Using UDP for Internet Transport Evolution*, arXiv:1612.07816, 2016: "we see evidence
  of complete blocking of UDP in between about 2% and 4% of terrestrial access networks"; "UDP impairment is especially concentrated in
  enterprise networks and networks in geographic regions with otherwise- challenged connectivity"; "implicit first-party claims by at
  least one major mobile operator that it rate-limits UDP traffic"; "The absence of UDP connections for port 443 (QUIC) is mainly due to
  PlanetLab port binding restrictions on nodes without any connectivity problem."
* S4 Chromium blink-dev, *Intent to Ship: WebTransport reliability attributes* (2026-10-07): "Since Chromium does not currently support
  HTTP/2 fallback,"; "Chromium currently implements WebTransport over HTTP/3 with unreliable datagram support,".
* S5 Fetch Standard §2.9 Port blocking: "If url's scheme is an HTTP(S) scheme and url's port is a bad port, then return blocked."; the
  table lists neither 443, 4433 nor 4434.
* S6 nginx, *WebSocket proxying*: "Since version 1.3.13, nginx implements special mode of operation that allows setting up a tunnel
  between a client and proxied server if the proxied server returned a response with the code 101 (Switching Protocols)".
* S7 Linux kernel, ip-sysctl, `ip_unprivileged_port_start`: "This is a per-namespace sysctl."; "Privileged ports require root or
  CAP_NET_BIND_SERVICE in order to bind to them."; "Default: 1024". RFC 8952 §1.2: a captive portal "limits the communication of
  attached devices to restricted hosts until the user has satisfied Captive Portal Conditions".

## Resume
Claimed 2026-12-06 11:46 UTC. Done 2026-12-06 11:49 UTC: sources read, the release branch's deploy read, findings written. Nothing left.

## Coordinator (2026-12-07 13:10 UTC)

Its review is queued as UDP-PORT-REACH-REVIEW (`docs/queue-2026-12-05.md`). The build row waits for that review and for the
release after V0, because the port change is a deploy change.

## Correction (2026-12-07, UDP-PORT-REACH-FIX)

Closes `docs/queue/UDP-PORT-REACH-REVIEW.md` B1, B2 and n1-n4. Code read at `claude/release-2026-12-07` (`972b5fe3b`, whose
`deploy/`, `server/src/transport/` and `client/transport/` are the 12-04 release's). Each claim is *read* (the line named), *sourced*
(§Sources added) or *derived*. **Nothing was run.** Fixtures: none.

### B1: the deploy change, per mode

**Why host mode needs a server change** (*read*). The WebSocket listener binds TCP on the transport's own port:
`websocket::bind(config.bind, config.wt_port, …)` (`server/src/transport/server.rs:85`), "Binds TCP on the QUIC endpoint's port
number" (`server/src/transport/websocket.rs:71`). Host mode runs `--bind PUBLISH_ADDR --websocket` (`deploy/compose.host.yml:7`), so
`--port 443` binds TCP `PUBLISH_ADDR:443`, which web already publishes (`deploy/compose.yml:72`): whichever starts second fails
(*derived*). Published mode has no collision: the server keeps container port 4433; only the host side moves.

**Published mode** (`compose.yml` alone; no server change, no client change):

| file:line | today | change |
| --- | --- | --- |
| `compose.yml:25` | `${PUBLISH_ADDR}:4433:4433/udp` | `${PUBLISH_ADDR}:443:4433/udp` |
| `compose.yml:26` | `${PUBLISH_ADDR}:4433:4433/tcp` | removed: nginx reaches `server:4433` on the compose network |
| `compose.yml`, `server` | no `command`, so no `--websocket` (README:133-134) | `command: ["--websocket"]` |
| `nginx/wt-pacs.conf.template`, before :101 | — | the location below, upstream `server:4433` |
| `nginx/entrypoint.sh:2`, `:25` | five names substituted | a sixth, the WebSocket's upstream |
| `.env` (README:30) | `WT_URL=https://$DOMAIN:4433/` | `WT_URL=https://$DOMAIN/`, `EVERY_SERIES=1` |

```
location /id/ {
    proxy_pass         https://${WS_UPSTREAM};
    proxy_http_version 1.1;
    proxy_set_header   Upgrade $http_upgrade;
    proxy_set_header   Connection "upgrade";
    proxy_read_timeout 1h;
    proxy_send_timeout 1h;
}
```

* **`https://`**: the listener speaks TLS (`websocket.rs:138`, ALPN `http/1.1` at `:98`). nginx does not verify an upstream's
  certificate by default (S9), so the development certificate and a supplied one both serve; a second TLS handshake per session
  inside the host (*derived*, not timed).
* **No URI after the upstream**: the request URI passes "in the same form as sent by a client" (S8), so `/id/<hex>?ask=…` reaches
  `store_for` and the opening ask unchanged (`websocket.rs:150`, `:160`).
* **`proxy_http_version 1.1`** is written although it is the default "Since 1.29.7" (S8): the image pins `nginx:1.29-alpine` by
  digest (`deploy/Containerfile:84`), its patch level not read.
* **The timeouts** (a point the review did not make): nginx closes the tunnel when "the proxied server does not transmit any data
  within 60 seconds" (S6). The server sends no ping, it only answers one (`websocket.rs:192-193`), and TCP keep-alive carries no data
  (*derived*). A series delivered whole and then read for a minute would be cut at 60 s. 1 h is a placeholder; the build row sets it,
  or the server pings (a server change).
* **The page's policy** needs nothing: `connect-src 'self'` covers `wss://$DOMAIN`.
* **Single-series** stays as written above: `wss://$DOMAIN/` is the page's `location = /` (template :64), so behind nginx a series
  needs `EVERY_SERIES` and its `/id/<hex>` path (`scripts/series-root.sh:24`).

**Host mode** (`compose.host.yml`, the README's documented run, README:36): three shapes, none in the original list.

| shape | server | web | costs |
| --- | --- | --- | --- |
| H1, no WebSocket | `--port 443`, `--websocket` dropped (`compose.host.yml:7`) | unchanged | no server change; host mode loses the fallback, `?client=ws` fails there |
| H2, web on the host network | `--port 443` and a new flag for the WebSocket's TCP port (4433), bound on `PUBLISH_ADDR` as today | `network_mode: host`, `ports: !reset []`; `listen ${PUBLISH_ADDR}:8765` and `:443 ssl` (template :30, `entrypoint.sh:17`); upstream `${PUBLISH_ADDR}:4433` | a server flag (`ServeConfig`, `server.rs:59-61` and `:85`); the one-line contracts at `websocket.rs:71` and `client/transport/ts/ws-session.ts:20` reworded (the *edge's* TCP port matches the QUIC one); web's ports then fall under ufw |
| H3, web stays published | the same server flag | upstream the host from the bridge: `host-gateway` (S10) or `PUBLISH_ADDR` | with `PUBLISH_ADDR=127.0.0.1`, the default, the container's loopback is its own: unreachable; the bridge's traffic is input to the host's firewall, so a ufw rule for it is owed (*derived*) |

**UDP 443 as uid 10001** (`Containerfile:54`), every host shape: below 1024 needs `CAP_NET_BIND_SERVICE` (S7, S11). `cap_add` alone may
not reach a non-root process: after `execve`, "P'(permitted) = (P(inheritable) & F(inheritable)) | (F(permitted) & P(bounding)) |
P'(ambient)" (S11), empty with no file capability and no ambient set (*derived*; what the engine sets for a non-root `USER` is not
read here). Two forms that hold: `setcap cap_net_bind_service=+ep` on `series-server` in the image, or the host's
`net.ipv4.ip_unprivileged_port_start=443`, host-wide in host mode (S7). The build row runs the one it picks.

**For the build row** (*derived*): published mode first (three compose lines, one location, one entrypoint name). Host mode: H2 if
the fallback stays there (one small server flag, nothing crosses the bridge), H1 if not, H3 only with a bridge rule tried. The pair
(`exact`, 4434) is untouched: its single-series URL cannot sit behind nginx, so its WebSocket stays direct on TCP 4434 (published
mode then needs `--websocket` on `exact` too, README:135).

### B2: 443 against 4433 is a trade

"443 is never worse except on a network that blocks UDP 443 alone (*theory*, rare)" is retracted. The firewall page the review cites
makes that block a **default**: "rule BOX-BLOCK-UDP443 blocks UDP port 443 (QUIC) per default in order to force browsers to use TCP"
(S12). What it does with UDP 4433 by default is not on the page.

| network | UDP 443 | UDP 4433 | basis |
| --- | --- | --- | --- |
| default-deny, HTTP/3 opened | passes | blocked | RFC 9308 §8, RFC 9312 §3.1 and §4.6 (*derived*) |
| default-allow, UDP 443 denied to force inspection | blocked | passes | S12 (*sourced*: one firewall's default; the review saw others advise it) |
| all UDP blocked | blocked | blocked | RFC 9308 §2: 3-5 % of networks |

No source gives the first two rows' shares: neither port is shown better (*theory*). What decides the cost is the page's own fallback
(T6). Without it, a network of the second row that works today on 4433 gets a blank viewer and a failed dial after 4 004 ms on 443
(*measured* dial timeout, `docs/ARCHITECTURE.md` §The TCP fallback); with it, either port's loser costs one dial timeout and then the
WebSocket serves.

**What comes first** (*derived*): (1) the WebSocket behind nginx on TCP 443 (B1), which adds a path and moves nothing off UDP (how a
TLS-inspecting proxy treats the upgrade is not sourced either way: the trial tries it); (2) T6, the page's fallback; (3) the UDP port
moved only after (2), or after HOSTNET-CHECK or MOBILE-ROUND-RUN tries both ports on a guest or corporate Wi-Fi and a cellular link.
A published deploy can take both UDP ports to the container's 4433 at no server cost, but the transport file names one URL, so
trying the second is a client change, T6's.

### The nits

* **n1**: S2 names no port; "on UDP 443" struck in Result 1.
* **n2**: S2's 4.4 % counts **clients** (one service's, 2016), S1's 3-5 % counts **networks**; the paragraph below says which.
* **n3**: `ufw allow` matters in host mode only, a published port going around ufw (README:52-54); README:26's line becomes
  `ufw allow 443/udp` there, and in H2 web's TCP 443 and 8765 need rules too.
* **n4**, one README rule for the build row: with the transport on UDP 443, nginx never gets `listen 443 quic` on that address and no
  DNS HTTPS record advertises `h3` for `$DOMAIN`; either would send the page's HTTP/3 attempts to the series server.

**Removes and adds, corrected.** Published: removes host TCP 4433; adds `--websocket`, one nginx location, one substituted name; no
server or client change. Host: H1 removes the fallback; H2 and H3 add a server flag and reword two one-line contracts. Every mode: the
capability or sysctl (host), the README's run, its checks (README:78-81: `:4433` dropped, the WebSocket check on
`https://$DOMAIN/id/<hex>`, a 502 meaning the server's listener is off) and its diagnosis (README:93).

### For the owner, in plain words (replaces the paragraph above)

Our transport rides on UDP, and some networks, mostly company and institutional ones, drop it: published counts say 3 to 5 % of
networks block all UDP, and in a 2016 study 4.4 % of one video service's users could not use QUIC. When that happens Chrome has no
plan B for WebTransport: the viewer sits blank about four seconds and fails. Moving from our port 4433 to 443 is a trade, not a free
win. A strict firewall that opens only the usual web ports opens UDP 443 for HTTP/3 and never 4433, so 443 gets through it. But some
firewalls block UDP 443, and only 443, on purpose, to push browsers onto TCP where they can inspect it; one firewall does it by
default. There 4433 works today and 443 would not. Nobody publishes how common each kind is. So the safe order is: first put our
backup connection (the WebSocket, over TCP) behind the web server on 443, which adds a way in and removes none; then teach the page to
switch to that backup by itself; then try both ports on a real guest or company network and a phone link before moving the main
connection. The backup behind the web server is a few lines of setup in the standard deploy; in the host-network deploy, the one the
README runs, it also needs a small server change, because the server opens its backup on the same port number as its main
connection and 443 already belongs to the web server. None of this was run.

### Sources added (read 2026-12-07)

* S6 re-read, nginx *WebSocket proxying*: "By default, the connection will be closed if the proxied server does not transmit any data
  within 60 seconds. This timeout can be increased with the proxy_read_timeout directive. Alternatively, the proxied server can be
  configured to periodically send WebSocket ping frames to reset the timeout and check if the connection is still alive."
* S8 nginx `ngx_http_proxy_module`: "If proxy_pass is specified without a URI, the request URI is passed to the server in the same form
  as sent by a client when the original request is processed"; "Since 1.29.7, version 1.1 is used by default. Before 1.29.7, version
  1.0 was used by default."; "Default: proxy_read_timeout 60s"; "Default: proxy_send_timeout 60s".
* S9 the same: "Default: proxy_ssl_verify off;"; "Enables or disables verification of the proxied HTTPS server certificate."
* S10 Docker CLI reference, `docker container run`: "The `--add-host` flag supports a special `host-gateway` value that resolves to
  the internal IP address of the host. This is useful when you want containers to connect to services running on the host machine."
* S11 capabilities(7): "CAP_NET_BIND_SERVICE Bind a socket to Internet domain privileged ports (port numbers less than 1024)."; the
  transformation quoted in B1; ambient: "a set of capabilities that are preserved across an execve(2) of a program that is not
  privileged."
* S12 the firewall admin guide `UDP-PORT-REACH-REVIEW.md` B2 cites (*How to Block UDP Port 443*), re-read: its first sentence, quoted
  in B2 above.
