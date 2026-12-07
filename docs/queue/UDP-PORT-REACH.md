state: done
started: 2026-12-06 11:46 UTC
heartbeat: 2026-12-06 11:49 UTC
by: 5VbHSGaK
outputs: this file (findings and the recommendation; the brief names no branch, nothing built); `docs/queue/V0-INVENTORY.md` §1's ports gap points here
## Result (2026-12-06 11:49 UTC)

1. **Who drops UDP** (*sourced*, §Sources): 3 to 5 % of networks block all UDP (RFC 9308 §2); in Google's 2016 video data 4.4 % of
   clients could not use QUIC on UDP 443, "commonly found in corporate networks", 0.3 % more rate-limited, no whole ISP blocking (S2);
   "UDP impairment is especially concentrated in enterprise networks" (S3); one mobile operator says it rate-limits UDP (S3). No
   published measurement of hospitals or of captive Wi-Fi was found: hospitals are read as enterprise networks (*derived*), a captive
   portal blocks everything until its conditions are met (RFC 8952), so the port does not matter there before login.
2. **443 against 4433/4434** (*derived* from sources; no source compares the ports directly): a default-deny firewall that opens HTTP/3
   opens UDP 443 and not 4433; a firewall that blocks QUIC by name blocks UDP 443 and, being default-deny, 4433 too; RFC 9312 §4.6
   expects "an increased need to allow UDP traffic on ports used for QUIC", and HTTP/3 is UDP 443 "by convention" (§3.1). RFC 9308 §8
   advises the UDP port matching the TCP one. So 443 is never worse except on a network that blocks UDP 443 alone (*theory*, rare);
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
**What the deploy changes** (*theory*, nothing run): compose publishes host `443/udp` to the container's 4433 (published mode, no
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
only the usual web ports never opens 4433. So moving the transport to UDP 443 costs nothing and reaches more networks; the web page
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
