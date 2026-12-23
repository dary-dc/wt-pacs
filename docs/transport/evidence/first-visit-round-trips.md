# How many round trips does a first visit save with the page on HTTP/3, an HTTPS record, and the transport on 443?

Asked 2026-12-22, pre-registered 2026-12-23 before the first counted visit. Labels: **source**, **theory**, **derived**,
**measured**. Earlier evidence: `docs/ARCHITECTURE.md` §The static plane (S40, 2026-09-26, on a Go stand-in for the static
host); this file re-points that rig at the release's own nginx and server.

## The decision

Whether the next release (a) serves the page over HTTP/3, (b) publishes an HTTPS DNS record with `alpn=h3`, and (c) moves
the transport off a port of its own onto UDP 443 — and which of these to take together, since (a) and (c) both want UDP
443.

| outcome | leads to |
| --- | --- |
| the record takes ~1 round trip off every milestone on nginx as it did on the stand-in | take (a)+(b): `listen … quic`, `Alt-Svc`, UDP 443 published for the web container, one DNS record |
| HTTP/3 without the record saves nothing on a first visit | (a) alone is not worth taking; it is only the precondition of (b) |
| the transport on the page's own name and UDP 443 removes the dial's lookup (~1 round trip) | (c) is worth its reachability trade on round trips too, but it excludes (a) on one address |
| the transport on a second name at 443 costs the lookup S40 found for a second name, and the hint removes it | with (a)+(b), (c) needs a second address and the hint; or the transport stays on its port with the hint |

## Step 1: what each step needs (read from the release `claude/release-v0` at `2e57ee97a`)

* **The image's nginx has HTTP/3** (**measured**): the web stage is `nginx:1.29-alpine@sha256:5616878…` (`deploy/Containerfile`);
  its amd64 image (`sha256:3bcf852a…`) unpacked and run with `nginx -V` prints `nginx version: nginx/1.29.8`, `built with
  OpenSSL 3.5.5 27 Jan 2026 (running with OpenSSL 3.5.6 7 Apr 2026)` and `--with-http_v3_module`.
* **Today** (**read**): `deploy/nginx/entrypoint.sh` renders `listen 443 ssl; http2 on;` — TCP only; `deploy/compose.yml`
  publishes the web container's `443` (TCP) and the server's UDP `4433`.
* **nginx's HTTP/3** (**source**, <https://nginx.org/en/docs/http/ngx_http_v3_module.html>, fetched 2026-12-23): "# for better
  compatibility it's recommended / # to use the same port for http/3 and https / listen 8443 quic reuseport; / listen 8443 ssl;"
  and "# used to advertise the availability of HTTP/3 / add_header Alt-Svc 'h3=\":8443\"; ma=86400';". From
  <https://nginx.org/en/docs/quic.html>: "The OpenSSL library version 3.5.1 or higher is recommended to build nginx with QUIC
  support." The image's 3.5.5 qualifies.
* **The HTTPS record** (**source**, RFC 9460 §9.1, <https://www.rfc-editor.org/rfc/rfc9460.txt>): "if the scheme is \"https\" and
  the port is 443, then the client's original QNAME is equal to the service name (i.e., the origin's hostname), without any
  prefix labels." §7.2: "If this key is not present, clients SHALL use the authority endpoint's port number." So one record
  `<page host> HTTPS 1 . alpn=h3` (alpn per §7.1) serves the page; a transport on another port is asked for under
  `_<port>._https.<host>` (S40's finding, now sourced).
* **UDP 443 on one address** (**source**, socket(7), <https://man7.org/linux/man-pages/man7/socket.7.html>): `SO_REUSEPORT`
  "Permits multiple AF_INET or AF_INET6 sockets to be bound to an identical socket address. This option must be set on each
  socket (including the first socket) prior to calling bind(2) on the socket." and, for UDP, it serves "better distribution of
  incoming datagrams to multiple processes". **Derived:** without the option on both sockets the second bind fails; with it on
  both, the kernel spreads datagrams between nginx and the server by hash, not by which connection they belong to, so a
  QUIC connection's packets can reach the wrong process. nginx's HTTP/3 and the transport cannot share UDP 443 on one
  address: the transport on 443 needs a second address (and name), or the server answering the page itself (not built).
* **A transport on a second name** (**read**, `server/src/transport/server.rs`): `--allow-origin` "None: a page on the host it
  dials", so the page's origin must be listed, and a list replaces the default.

The cost of each, **derived**: (a) one listen line, one header, `443:443/udp` published for the web container; (b) one DNS
record at the zone's operator; (c) on the page's name, UDP 443 moved from nginx to the server, which excludes (a); on a second
name, a second public address, its A record and certificate name, and `--allow-origin`.

## Protocol (pre-registered)

**Rig.** `lab/page-open/run.mjs`, `HOST=dns` (S40), with `NGINX_ROOTFS=<the image unpacked>`: the page is served by the
release image's own nginx binary on the release's `deploy/nginx/wt-pacs.conf.template` rendered as `entrypoint.sh` renders it
with TLS, three server blocks by name; the transport is the release's `series-server` (debug build, as S40). Every name sits
behind `stub_dns.py`, one round trip per query; every plane behind `link_impair.py` at half the round trip each way. The
downloader page (`lab/page-open/downloader.html`), cold profile, 12-frame colour series. Full Chromium 1243 (Playwright's).

| arm | page | its protocol | transport |
| --- | --- | --- | --- |
| `today` | `static.test` | HTTP/2, no Alt-Svc, no record | same name, its own port |
| `h3-alt-svc` | `alt.test` | HTTP/2 + `Alt-Svc: h3=":443"`, no record | same name, its own port |
| `h3-record` | `h3.test` | Alt-Svc + HTTPS record `alpn=h3` | same name, its own port |
| `h3-record+wt-443` | `h3.test` | as above | `wt.test`, a second address, UDP 443 |
| `h3-record+wt-443+hint` | `h3.test` | as above, `dns-prefetch` to `https://wt.test:443` | as above |
| `today+wt-443` | `static.test` | HTTP/2 | the page's own name and address, UDP 443 (nginx on TCP only) |

Delays 40, 80, 160 ms; 7 rounds; arms in `lab/order.mjs`'s Williams order per round (fixed, balanced for predecessor, the
order S40 ran). Milestones as S40 reads them: `tls`, `config`, `session`, `dial` (config → session), `frame`, in round trips
by the slope over the three delays. A visit is VOID when a relay was late; voids and failures are reported, not rerun.

```bash
HOST=dns NGINX_ROOTFS=<dir> RTTS=40,80,160 ROWS=<rows.json> NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7
```

**Predictions** (**theory**: S40 and the sources above), in round trips against `today`, ±0.25 counting as a tie:

1. `h3-alt-svc` ties `today` on every milestone: a cold browser learns Alt-Svc only from the page's first answer.
2. `h3-record`: −1 on `config`, `session` and `frame`; `dial` ties.
3. `h3-record+wt-443`: `dial` ties `h3-record` (a new name pays one lookup, as S40's second hostname did).
4. `h3-record+wt-443+hint`: −1 on `dial` against `h3-record+wt-443`, so −2 on `session` against `today`.
5. `today+wt-443`: −1 on `dial` (the page's name at 443 is in the host cache and its HTTPS query is the page's own).

Each is refuted by a slope outside its ±0.25 band, or by the arm beating (or losing to) `today` in fewer than 6 of 7 rounds
at any delay.

**Disclosed before counting:** the rig was brought up with uncounted one-round runs at 40 and 160 ms; their numbers were
seen before these predictions were written, and agree in direction with 2, 4 and 5.

**Limits.** One container, loopback; a stand-in resolver with a fixed delay and no real caching resolver; the downloader page,
not the product viewer (the reader's own wait is not claimed); no loss, no rate limit; nginx without the image's
Content-Security-Policy, which forbids the downloader's inline script (it does not change round trips); the container's times
are compared only between interleaved arms.

## Results (2026-12-23, branch at `c787b01ad`, the page pushed before the first counted visit)

**Fixtures and limits:** as in the protocol; one 4-core cloud container; 126 visits, **13 VOID** (a relay late, listed
in [`run-2026-12-23.err.txt`](first-visit-round-trips/run-2026-12-23.err.txt)), no failure. Raw rows:
`lab/page-open/rows/first-visit-2026-12-23.json`; the report: [`run-2026-12-23.txt`](first-visit-round-trips/run-2026-12-23.txt).
Round trips are slopes over 40 / 80 / 160 ms (**measured**); "won" counts the rounds an arm beat `today` in the same round.

| arm | tls | page | config | dial | session | frame | document |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `today` | 1.98 | 3.98 | 6.97 | 6.01 | 12.98 | 16.04 | h2 20/20 |
| `h3-alt-svc` | 1.96 | 3.97 | 6.94 | 6.07 | 13.01 | 16.22 | h2 20/20 |
| `h3-record` | **0.97** | **2.95** | **7.92** | 6.02 | **13.94** | 17.24 | h3 18/18 |
| `h3-record+wt-443` | 0.97 | 2.98 | 7.94 | 6.02 | 13.96 | 17.16 | h3 19/19 |
| `h3-record+wt-443+hint` | 0.96 | 2.98 | 7.99 | **5.02** | 13.01 | 17.58 | h3 19/19 |
| `today+wt-443` | 1.97 | 3.96 | 6.98 | **4.98** | **11.96** | **15.59** | h2 17/17 |

`dial` is `session` − `config`. Against the predictions:

1. **Held.** `h3-alt-svc` ties `today` everywhere; every document was HTTP/2: Alt-Svc does nothing for a first visit.
2. **Refuted.** The record takes one round trip off the handshake and the page (won 6/6, 5/5, 6/7 by delay), and then
   **loses two by the config**: +0.95 on `config` and `session`, +1.2 on `frame` (lost every round at every delay on
   `session`). The rows show where: at 160 ms the page's preloads are asked together at 510 ms; on HTTP/3 the WASM decoder
   (300 KB) lands at 1 156 and `clock.js`, asked at 677, lands with it at 1 156; on HTTP/2 everything lands one round trip
   after it is asked. **Exploratory, not pre-registered** (4 rounds at 40 and 160 ms, 3 VOID,
   `lab/page-open/rows/first-visit-2026-12-23-h3-host.json`): S40's quic-go host on the same rig keeps the round trip,
   `config` 5.92 → 4.92 and `session` 13.98 → 12.99, `clock.js` landing one round trip after it is asked (675 → 847).
   **Corrected 2026-12-23 (§Re-run): on a plane where TCP pays its window HTTP/2 on nginx waits the same way, so what follows
   is a window's, not HTTP/3's.** **Derived:** nginx 1.29.8's HTTP/3 sends a later small response behind an earlier large one within its congestion
   window where quic-go does not; whether by its scheduling or its window is not isolated. Its directives
   (ngx_http_v3_module, above) offer no control of either. **Rig bias:** the relay's TCP plane is relayed above TCP and pays
   no slow start (`docs/rig-limits.md` §3, the `--tcp-rate` row), so every HTTP/2 arm here is flattered past the page; the
   loss is not the reader's number, and the sign on a real network is not known.
3. **Held.** `h3-record+wt-443` ties `h3-record` on the dial (6.02 both): a second name pays a lookup at 443 as at a port.
4. **Held.** The hint removes it: −1.00 on the dial against `h3-record+wt-443`, won 6/6, 7/7, 6/6 against `today`.
5. **Held at 40 and 80 ms; short of the criterion at 160 ms.** `today+wt-443`: −1.03 on the dial, −1.02 on `session`, −0.45
   on `frame`; won the dial 7/7 and 6/6. At 160 ms three of its visits were VOID and only 3 rounds pair with `today`: it won
   all 3, its four dials 839–844 ms against `today`'s 998–1011, but "6 of 7 rounds" as written cannot be met there.

## Verdict (scope: this rig, the downloader page, loopback, no loss)

* **The transport on the page's own name at UDP 443 saves one round trip on the dial**, with no nginx change: the server's
  publish port moves ([`deploy-udp-443.diff`](first-visit-round-trips/deploy-udp-443.diff), not applied). It is the trade
  `docs/queue/UDP-PORT-REACH-FIX.md` already weighed for reach; S40's `dns-prefetch` hint saves the same round trip with the
  transport where it is.
* **Superseded 2026-12-23 by §Re-run's verdict: take it.** **HTTP/3 for the page with its record is not taken on this nginx yet.** It saves the round trip S40 found up to the page and
  gives back two by the config here; the rig flatters HTTP/2, so the real sign waits on a fair TCP plane. The change is ready
  ([`deploy-h3-held.diff`](first-visit-round-trips/deploy-h3-held.diff), `nginx -t`: "syntax is ok"), held.
* **Alt-Svc alone buys nothing on a first visit.**
* (a) and (c) on one address exclude each other (socket(7), derived); with HTTP/3 the transport at 443 needs a second address
  and the hint, which ties the transport on its own port with the hint.

## Re-run where TCP pays its own slow start (pre-registered 2026-12-23, before the first counted visit)

**Why.** The run above relayed TCP above TCP, which pays no slow start (`docs/rig-limits.md` §3), so every HTTP/2 arm was
flattered past the page while HTTP/3 paid nginx's real window. This re-run puts the browser, the release's nginx and its
server on one packet path, `link_impair.py --tun`, where both protocols' packets share one queue and one clock.

**Decision** (the held [`deploy-h3-held.diff`](first-visit-round-trips/deploy-h3-held.diff)):

| outcome on `config` and `session`, `h3-record` against `today` | leads to |
| --- | --- |
| (1) wins by ≥ 0.75 round trips with the page as it is | apply the held diff; the reader's gain is the `session` difference |
| (1) ties or loses, (2) wins by ≥ 0.75 without the decoder WASM preload | apply it only with a page that does not preload the decoder WASM; the product viewer already preloads none (`client/viewer/index.html`, read at this branch), so its own cold open (option 3) is checked first |
| ties or loses on both | drop the held diff: nginx 1.29.8's HTTP/3 does not pay for itself on a first visit |

"Wins" is the slope difference past −0.75 **and** beating `today` (or `today-no-wasm-preload`) in at least 6 of the
rounds paired at every delay.

**Rig.** As the protocol above, with `TUN=1` (`lab/page-open/run.mjs` at `ea9e2faf7`): the whole run inside `unshare -n`; the
browser in the relay's namespace (10.77.0.1), and per visit a fresh relay with the release image's nginx and the release's
`series-server` started in its server namespace (10.77.0.2), every IPv4 packet crossing the relay. Link: half the round
trip each way, `--rate-kbit 20000` both ways (the TUN plane needs a rate, rig-limits §3; under its 100 Mbit ceiling),
a 300-packet tail-drop queue (180 ms at 20 Mbit, above the 160 ms round trip's 400 KB). nginx's TCP is **CUBIC**, Linux's
default, set on its listening sockets by `lab/stream-shape/tcp_cc.c` built for musl (the namespace's sysctl refuses a
change: "Operation not permitted"; checked on a busybox listener under the same musl loader and shim: `ss -tin` in the server namespace reads `cubic`). nginx's QUIC runs its own
controller. Every name resolves to 10.77.0.2 through `stub_dns.py` beside the browser, one round trip per query, as before;
only `h3.test` has the HTTPS record. Each visit's tally (`overflowed` is the queue's drop, `unread` the rig's) goes to the
run's stderr.

| arm | page | its protocol | the page's preloads |
| --- | --- | --- | --- |
| `today` | `static.test` | HTTP/2, no record | `downloader.html` as is, the decoder's 300 KB WASM among them |
| `h3-record` | `h3.test` | Alt-Svc + HTTPS record `alpn=h3` | as is |
| `today-no-wasm-preload` | `static.test` | HTTP/2 | `downloader.html` without the decoder WASM's preload line, written per run |
| `h3-record-no-wasm-preload` | `h3.test` | HTTP/3 | as the line above |

The transport on its own port and the page's name in every arm. Delays 40, 80, 160 ms; 7 rounds; arms in `lab/order.mjs`'s
Williams order per round. A VOID visit is reported, not rerun.

```bash
unshare -n sh -c "ip link set lo up && HOST=dns TUN=1 NGINX_ROOTFS=<dir> RELAY_ARGS='--rate-kbit 20000 --queue-pkts 300' \
  RTTS=40,80,160 ROWS=lab/page-open/rows/first-visit-tun-2026-12-23.json NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7"
```

Needs `iproute2` and `musl-tools`; `<dir>` is the web image's amd64 manifest (`sha256:3bcf852a…`) unpacked from the
registry by digest, each layer's sha256 checked against its digest, `nginx -V`: `nginx/1.29.8`.

**Predictions** (**theory**: the loss above was the rig's flattery of HTTP/2; ±0.25 round trips a tie):

1. `tls` ties across arms: on a real TCP the handshake's round trip falls before `secureConnectionStart`, so the
   measure no longer holds it.
2. `page`: `h3-record` −1 against `today` (the TCP handshake's round trip), as is `h3-record-no-wasm-preload` against
   `today-no-wasm-preload`.
3. `config` and `session`: `h3-record` −1 against `today`; `h3-record-no-wasm-preload` −1 against `today-no-wasm-preload`.
4. `today`'s `config` slope rises above the flattered rig's 6.97: HTTP/2 now pays its window.
5. Dropping the preload does not delay `session` in either protocol (the decoder WASM is not on the dial's path).

Each is refuted by a slope outside its band, or for 2 and 3 by fewer than 6 paired wins at any delay.

**Disclosed before counting:** two uncounted bring-up runs (one round at 40 and 160 ms, all four arms; one round at 40 ms,
two arms) were seen before these predictions were written. In the first, `today` against `h3-record` was `page` 3.91 /
2.99, `config` 8.75 / 7.94, `session` 14.54 / 13.89, and without the preload `config` 7.01 / 6.52: in direction with 2, 3
and 4, and not inside 3's band. No queue drop and no unread packet in the second's two tallies.

**Limits.** One 4-core container; a userspace relay at 20 Mbit with no loss but its queue's; a stand-in resolver; the
downloader page, not the product viewer (the reader's own wait is not claimed); fresh server processes every visit (their
start is in the fixed ms, not the slope); nginx without the image's Content-Security-Policy, as above; the browser's own TCP
on the container's BBR (it sends only requests); times compared only between interleaved arms.

### Results (2026-12-23, `run.mjs` at `ea9e2faf7`, the protocol pushed at `9eb0a2e65` before the first counted visit)

**Fixtures and limits:** as the re-run's protocol; one 4-core cloud container; 84 visits, **1 VOID** (`h3-record`, 40 ms,
round 1: a relay late), no failure; every tally `overflowed 0`, `unread 0 0`, so no packet was dropped by the queue or the
rig. Raw rows: `lab/page-open/rows/first-visit-tun-2026-12-23.json`; the report and the tallies:
[`run-tun-2026-12-23.txt`](first-visit-round-trips/run-tun-2026-12-23.txt),
[`run-tun-2026-12-23.err.txt`](first-visit-round-trips/run-tun-2026-12-23.err.txt). Slopes in round trips over 40 / 80 / 160 ms
(**measured**); "won" is the rounds an arm beat its HTTP/2 pair in the same round, per delay.

| arm | tls | page | config | session | frame | document |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `today` | 1.00 | 4.01 | 9.04 | 15.08 | 17.45 | h2 21/21 |
| `h3-record` | 0.99 | **3.00** | **7.98** | **14.00** | 16.29 | h3 20/20 |
| `today-no-wasm-preload` | 1.01 | 4.03 | 7.00 | 13.04 | 15.59 | h2 21/21 |
| `h3-record-no-wasm-preload` | 1.00 | **3.00** | 6.49 | 12.50 | 14.50 | h3 21/21 |

| pair (HTTP/3 − HTTP/2, same round), median ms and won at 40 / 80 / 160 ms | config | session |
| --- | --- | --- |
| `h3-record` − `today` | −34 6/6, −73 7/7, −162 7/7 | −34 6/6, −70 7/7, −160 7/7 |
| `h3-record-no-wasm-preload` − `today-no-wasm-preload` | −8 5/7, −11 7/7, −66 7/7 | −8 5/7, −14 7/7, −67 7/7 |

Against the predictions:

1. **Held.** `tls` is 1.00 ± 0.01 in every arm.
2. **Held.** `page` −1.01 and −1.03, won 6/6 and 7/7 at every delay.
3. **Held with the preload, refuted without it.** `h3-record` −1.06 on `config` and −1.08 on `session` against `today`; the
   pair without the preload −0.51 and −0.54, outside the band, and won 5 of 7 at 40 ms. Where the half round trip goes is
   not isolated: without the preload the HTTP/3 page's config lands 3.5 round trips after the page, HTTP/2's 3.0.
4. **Held.** `today`'s `config` is 9.04 against the flattered rig's 6.97: HTTP/2 now pays its window.
5. **Held, and more:** dropping the preload delays nothing and **takes 2.0 round trips off `session` on HTTP/2 and 1.5 on
   HTTP/3**, won 7/7 at every delay (6/6 at 40 ms on HTTP/3). The rows show why: at 160 ms `clock.js`, asked at 847 ms, lands
   at 1 333 with the decoder WASM on HTTP/2 as on HTTP/3 (679 → 1 165). Above, that wait was read as nginx's HTTP/3 alone;
   on a fair plane HTTP/2 pays it too, so the earlier "**derived:** nginx 1.29.8's HTTP/3 sends a later small response behind
   an earlier large one where quic-go does not" holds for HTTP/2 on nginx as well, and it is a window, not HTTP/3.

**Found beside the question (measured):** the downloader asks `/wt/dev-transport.json` twice, its `as="fetch"` preload with
no `crossorigin` and then `fetch()`, the second a full round trip later (at 160 ms: 666 → 827, then 1 336 → 1 499 in
`today`). The milestone `config` is the second. It is the lab page's, in every arm alike, so no comparison above moves.

### Verdict (scope: this TUN plane at 20 Mbit, no loss, the downloader page, one container)

* **Take the held diff** ([`deploy-h3-held.diff`](first-visit-round-trips/deploy-h3-held.diff), HTTP/3 for the page and its
  HTTPS record): the pre-registered first row is met. With TCP paying its own slow start, HTTP/3 with the record keeps the
  round trip it saves to the page through the config and the session, won in every paired round at every delay.
* **The reader's gain is between half a round trip and one, not yet measured on the viewer.** One round trip on the page
  that preloads the decoder WASM; about half (8, 14, 67 ms at 40, 80, 160) on the page without that preload, which is the
  product viewer's shape (`client/viewer/index.html` preloads no WASM). The viewer's own cold open decides it (option 3,
  queued).
* **The earlier loss of two round trips was the rig's**, not nginx's HTTP/3: §Results above is superseded on that point;
  its other findings (Alt-Svc alone, the second name, the hint, UDP 443 on the page's name) were not re-run here.

## On the product viewer (pre-registered 2026-12-23, before the first counted visit)

**Why.** The fair re-run's verdict left the reader's gain between half a round trip and one, measured on the downloader page;
the rule of the real thing asks for the product viewer (`client/viewer/index.html`, at `4e85ab1d3`).

**Decision** (the held [`deploy-h3-held.diff`](first-visit-round-trips/deploy-h3-held.diff)), on the `reader` pair's `frame`
(frame 0 painted, ms from navigation), `reader-h3-record` against `reader-today`:

| outcome | leads to |
| --- | --- |
| slope difference ≤ −0.75 round trips, won ≥ 6 of the rounds paired at every delay | the held diff is confirmed; the reader's first picture comes one round trip sooner |
| between −0.25 and −0.75, won ≥ 6 at 80 and 160 ms | confirmed, narrowed: the reader gains about half a round trip |
| above −0.25, or fewer wins | narrowed to the page alone: the reader's first picture does not move on this plane; the diff rests on the page's own round trip |

**Rig.** The fair re-run's TUN plane as it is (same link, queue, CUBIC, nginx image, stand-in resolver), with `VIEWER=1`
(`lab/page-open/run.mjs` at `4e85ab1d3`): the viewer at `/` of `static.test` (`today`, HTTP/2) or `h3.test` (`h3-record`,
Alt-Svc and the HTTPS record), its metadata the 12-frame series' `/series/metadata` (the template's alias pointed at the run's
file), the transport file as before. Four arms:

| arm | page | how it reports |
| --- | --- | --- |
| `viewer-today`, `viewer-h3-record` | `/?opts={}&post=…&origin=navigation` | the brief's cell: the viewer's lab hook (`lab/viewer/levers.js`, served by nginx from `/lab/`) posts frame 0 and the fill |
| `reader-today`, `reader-h3-record` | `/`, no lab parameter | `config` from Resource Timing; `frame` when the bar first reads "1 / 12" without " · …" and `fill` when the status line first names the fill, from a `MutationObserver` the harness adds before the page loads |

**Why both.** In bring-up the lab hook was found on the path: `head.js` fetches the metadata and the transport file only after
`levers.js` and its imports load, three serial fetches (`levers.js`; `hooks.js`, `trace.js`, `busy.js`; `check-page.js`) a
reader's page never makes, which also moves the config out from under the page's preloads, where the fair re-run found HTTP/3's
half round trip spent. The `reader` pair is the reader's page; the `viewer` pair is the brief's cell, reported beside it.
**Measured in bring-up:** the bar's mark falls 87 to 96 ms after the hook's frame 0 (the hook reads the frame's own time, the
mark the page's next DOM update), so the two pairs' `frame` are not compared with each other, only within a pair.

Delays 40, 80, 160 ms; 7 rounds; the four arms in `lab/order.mjs`'s Williams order per round; cold profile; full Chromium
(Playwright's). A VOID visit is reported, not rerun; each visit's queue tally goes to the run's stderr.

```bash
unshare -n sh -c "ip link set lo up && HOST=dns TUN=1 VIEWER=1 NGINX_ROOTFS=<dir> RELAY_ARGS='--rate-kbit 20000 --queue-pkts 300' \
  RTTS=40,80,160 ROWS=lab/page-open/rows/first-visit-viewer-2026-12-23.json NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7"
```

`<dir>` as the fair re-run's (the amd64 manifest `sha256:3bcf852a…` unpacked by digest, every layer's sha256 checked,
`nginx/1.29.8`).

**Predictions** (**theory**: the fair re-run's rows; ±0.25 round trips a tie):

1. `tls` ties in both pairs.
2. `page`: `h3-record` −1 in both pairs (the TCP handshake's round trip).
3. `reader` `config`: −1. The viewer asks the config from `head.js`, a classic script after its 18 preloads, whose 175 KB (55 KB gzipped, **measured** at `4e85ab1d3`)
   do not fill either window ahead of it.
4. `reader` `frame`: −0.5 to −1. The dial runs on its own connection whatever the page's protocol, so the config's gain
   carries unless the decoder's WASM, asked by `head.js` once the metadata lands, now queues behind the modules on HTTP/3.
5. `viewer` `config` and `frame`: −1 each (the hook's fetches come after the preloads have landed).
6. `viewer` `config` later than `reader` `config` by 3 ± 0.5 round trips in each protocol (the hook's three serial fetches).
7. `fill` is not decision-bearing: it is a 20 Mbit transfer of the series over its own connection; reported with its drops.

Each is refuted by a slope outside its band, or (2 to 5) by fewer than 6 paired wins at any delay.

**Disclosed before counting:** three uncounted bring-up runs (one round at 40 ms; one at 40 and 160 ms; one at 40 ms) were seen
before these predictions were written. `reader` `config`, `h3-record` − `today`: −28 ms at 40, −168 at 160; `reader` `frame`
−35 ms at 40 (the only bring-up with the bar's mark); `viewer` `frame` +29 at 40, −362 at 160. The link's queue dropped
packets in 6 of 8 visits of the second run at 160 ms (and one at 40 ms), during the fill: the series is ~5 MB here where
the downloader's visits ended at frame 0. The plane is kept as the brief names it, and every tally is reported.

**Also checked** (the fair re-run's finding beside the question): the downloader's config preload now asks with `crossorigin`,
as its `fetch()` does (`lab/page-open/downloader.html`; the same line in `lab/harness/cell.html`); checked by one uncounted
round of the fair plane's `today` showing one `/wt/dev-transport.json` entry per visit.

**Limits.** One 4-core container; the userspace relay at 20 Mbit, its queue's drops only; a stand-in resolver; the viewer
with a 12-frame synthetic HTJ2K series (`lab/fixtures/decode_c512`, no digests), not a study; headless, software WebGPU or
canvas; nginx without the image's Content-Security-Policy (as both runs above); fresh server processes every visit; times
compared only between interleaved arms.

### Results (2026-12-23, `run.mjs` at `4e85ab1d3`, the protocol pushed at `d83294345` before the first counted visit)

**Fixtures and limits:** as the protocol above; one 4-core cloud container; 84 visits, **1 VOID** (`viewer-h3-record`, 80 ms,
round 6: a relay late), no failure; `unread 0 0` in every tally, so the rig lost nothing, but **the link's queue dropped packets
in every visit at 80 and 160 ms** (all four arms, median 1 290 to 2 578 server-to-client packets a visit) and in 1 of 28 at
40 ms: the fill of ~3 900 packets overruns the 300-packet queue past its 40 ms. The 42 hooked visits' frames are bit-exact to
the first's; the `reader` arms' pixels are not read (no hook). Raw rows:
`lab/page-open/rows/first-visit-viewer-2026-12-23.json`; the report and the tallies:
[`run-viewer-2026-12-23.txt`](first-visit-round-trips/run-viewer-2026-12-23.txt),
[`run-viewer-2026-12-23.err.txt`](first-visit-round-trips/run-viewer-2026-12-23.err.txt). Slopes in round trips over
40 / 80 / 160 ms (**measured**).

| arm | tls | page | config | frame | fill | document |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `reader-today` | 1.00 | 4.00 | 8.00 | 18.29 | 19.47 | h2 21/21 |
| `reader-h3-record` | 1.01 | **3.01** | **6.99** | **17.13** | 18.21 | h3 21/21 |
| `viewer-today` | 1.01 | 4.00 | 11.03 | 21.57 | 22.61 | h2 21/21 |
| `viewer-h3-record` | 1.00 | **3.01** | **10.05** | 18.45 | 20.30 | h3 20/20 |

| pair (HTTP/3 − HTTP/2, same round), median ms and won at 40 / 80 / 160 ms | page | config | frame | fill |
| --- | --- | --- | --- | --- |
| `reader` | −41 7/7, −81 7/7, −159 7/7 | −38 7/7, −78 7/7, −158 7/7 | −12 7/7, −60 7/7, **−140 5/7** | −18 7/7, −75 6/7, −164 6/7 |
| `viewer` (the hook) | −40 7/7, −80 6/6, −162 7/7 | −36 7/7, −70 6/6, −159 7/7 | −30 6/7, −40 4/6, −386 5/7 | −25 6/7, +45 3/6, −290 6/7 |

Against the predictions:

1. **Held.** `tls` 1.00 ± 0.01 in every arm.
2. **Held.** `page` −0.99 in both pairs, won in every paired round.
3. **Held.** The reader's `config` −1.01, won 7/7 at every delay: on the viewer the config is not queued behind the preloads.
4. **Refuted by its win count, not its slope.** The reader's `frame` −1.16, inside the band, but won 5 of 7 at 160 ms. There
   each arm's frame 0 falls in two clusters about 230 ms apart (`today` 2 921–2 969 and 3 154–3 178 ms, `h3-record` 2 728–2 746
   and 2 990–3 038) while its config spreads 11 to 14 ms; the two losses (+24, +50) pair a low `today` with a high `h3-record`,
   the two largest wins (−448, −430) the reverse. The spread comes after the config, in the dial and the first frame, and every
   visit at 160 ms lost packets at the queue; which of the two makes the clusters is not isolated.
5. **Held on `config` (−0.98, 7/7, 6/6, 7/7), refuted on `frame`** (−3.12, won 6/7, 4/6, 5/7): the hooked pair's frame 0 spreads
   by up to 474 ms at 160 ms, above the gap it would measure.
6. **Held.** The hook's `config` is 3.03 round trips after the reader's on HTTP/2 and 3.06 on HTTP/3.
7. `fill`: the reader's −1.26, won 7/7, 6/7, 6/7; with the queue's drops in every visit at 80 and 160 ms.

**The downloader's config preload** (the fair re-run's finding): with `crossorigin` Chrome's net log at 160 ms shows one
`/wt/dev-transport.json` request in a `today` visit; the line put back as it was (the mutant) shows two, 346 ms apart (net log
`URL_REQUEST_START_JOB` events, one uncounted visit each). Neither visit reached frame 0: this container has no
`client/decode/wasm/vendor/openjph/` (a build product the fair re-run's container had), so the downloader's decoder failed
after the config; the count does not depend on it.

### Verdict (scope: this TUN plane at 20 Mbit with its 300-packet queue, the viewer with a 12-frame synthetic series, one container)

* **By the pre-registered rule, the third row: narrowed to the page and the config.** HTTP/3 with the record takes one round
  trip off the viewer's page and its config, won in every paired round at every delay. The reader's first picture is
  **1.16 round trips sooner by slope** (12, 60, 140 ms at 40, 80, 160), but it won 5 of 7 rounds at 160 ms, below the 6 the
  rule asks: the gain on frame 0 is not established past the queue's drops, which every visit at 80 and 160 ms met.
* **The held diff stands as the fair re-run took it** (one round trip to the page, kept through the config on the product
  viewer as well); what this plane cannot say is whether a reader sees all of it at frame 0 when the link drops.
* **The viewer's half round trip** that the downloader without its WASM preload lost is not the viewer's: its config, asked
  from `head.js`, keeps the full round trip.
* **The lab hook costs three round trips before the config** on either protocol: a cold open measured through it is late by
  that much, and its frame 0 spreads too far here to decide a one-round-trip question.

## The port's lookup (pre-registered 2026-12-23, before the first counted visit)

**Why.** `udp-443.md` (on `claude/first-visit-443`, PR 727) gives UDP 443 to the page's HTTP/3 and leaves the transport on
4433, where its dial asks a name the page never asked: `_4433._https.<page host>` (RFC 9460 §2.3, §9.1; *derived* there). Whether
a hint in the viewer's HTML asks it early is neither sourced nor measured.

**Decision.** Whether the viewer's HTML carries `<link rel="dns-prefetch" href="https://<host>:4433">`, its origin rendered
from `WT_URL` by nginx's entrypoint. On `dial` (`session` − `config`), `reader-hint` against `reader-today` and `reader-wt-443`:

| outcome | leads to |
| --- | --- |
| `reader-hint` ≤ −0.75 round trips against `today` and within ±0.25 of `wt-443`, won ≥ 6 of 7 paired rounds at every delay | a build row puts the hint in the viewer's HTML; the transport keeps 4433 and the lookup is no reason to move it |
| between −0.25 and −0.75 | the hint wins part; the build row still, and the rest named as the port's remaining case |
| above −0.25, or fewer wins | `preconnect` (option 2) is the next cell; until then the port's lookup stays the transport's cost |

**Rig.** §On the product viewer's TUN plane as it is, with `VIEWER=port` (`lab/page-open/run.mjs` on this branch): the reader's
page (`/`, no lab parameter) on `static.test`, HTTP/2, so only the dial varies; nginx with no UDP listener, as the release's
`TLS_LISTEN`. Three arms:

| arm | the transport | the page |
| --- | --- | --- |
| `reader-today` | `static.test:4433` | `client/viewer/index.html` |
| `reader-hint` | `static.test:4433` | the same with the hint after `<title>`, served at `/` |
| `reader-wt-443` | `static.test:443`, the server bound on UDP 443 | `client/viewer/index.html` |

`dialed` and `session` are read in the downloader's worker (a `WebTransport` wrapper the harness puts in each worker as it
starts: the constructor, then `ready`); a visit whose wrapper missed the dial has none and is reported. Each visit's resolver
questions with their times go to the row (`looked`). Delays 40, 80, 160 ms; 7 rounds; `lab/order.mjs`'s order; cold profile.

```bash
unshare -n sh -c "ip link set lo up && HOST=dns TUN=1 VIEWER=port PORT_BASE=4432 NGINX_ROOTFS=<dir> \
  RELAY_ARGS='--rate-kbit 20000 --queue-pkts 300' RTTS=40,80,160 ROWS=lab/page-open/rows/port-hint-2026-12-23.json \
  NODE_PATH=$(npm root -g) node lab/page-open/run.mjs 7"
```

`<dir>`: the amd64 manifest `sha256:3bcf852a…` of `deploy/Containerfile`'s nginx, unpacked by digest, every layer's sha256
checked, `nginx/1.29.8`.

**Predictions** (**theory** unless marked; ±0.25 round trips a tie):

1. `page` and `config` tie across the three (the page is the same bytes but for one line).
2. `dial`: `wt-443` −1 against `today` (no new name to ask); `reader-hint` ties `wt-443`.
3. `looked`: `today` asks `_4433._https.static.test` (type 65) when it dials; `reader-hint` asks it within one round trip
   after `page`, before `config`; `wt-443` never asks it.
4. `session`: as `dial`.
5. `frame`: ties across the three. **Not theory:** the bring-up below showed it; the reason is not isolated.

Each is refuted by a slope outside its band, or (2, 4) by fewer than 6 paired wins at any delay.

**Disclosed before counting:** two uncounted bring-up runs (one round at 40 ms; one at 40 and 160 ms) were seen before these
predictions were written. At 160 ms, `session` − `dialed` was 492 ms in `today`, 332 in `reader-hint` and 332 in `wt-443`;
`reader-hint` asked `_4433._https.static.test` 25 ms after its page landed (679 against 654); `wt-443` asked no new name;
frame 0 at 3 078, 3 060, 3 080 ms. In the first run `dialed` was missing: the downloader dials from its worker, where a page's
init script does not run; the wrapper moved into the worker.

**Limits.** As §On the product viewer's: one 4-core container, the userspace relay at 20 Mbit with its 300-packet queue, the
viewer with a 12-frame synthetic series (`lab/fixtures/decode_c512`), headless Chromium, fresh server processes every visit.
The stand-in resolver answers a question with no record by an empty answer without an SOA, so how long a real resolver's
negative answer is kept is not tried; it answers after one round trip, never from a cache nearer the reader.

### Results (2026-12-23, `run.mjs` at `46da47888`, the protocol pushed at `46da47888` before the first counted visit)

**Fixtures and limits:** as the protocol above; one 4-core cloud container; 63 visits, no VOID, no failure, `dialed` read in
every one; `unread 0 0` in every tally, but **the link's queue dropped packets in 41 visits**: 20 of 21 at 80 ms and every one
at 160 ms, none at 40 ms (the fill overruns the 300-packet queue, as §On the product viewer found). Pixels not read (no
hook). Raw rows: `lab/page-open/rows/port-hint-2026-12-23.json`; the report and the tallies:
[`run-port-2026-12-23.txt`](first-visit-round-trips/run-port-2026-12-23.txt),
[`run-port-2026-12-23.err.txt`](first-visit-round-trips/run-port-2026-12-23.err.txt). Slopes in round trips over 40 / 80 / 160 ms
(**measured**; `shake` is `session` − `dialed`, the dial alone).

| arm | page | config | dialed | dial | shake | session | frame | fill |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `reader-today` | 4.01 | 8.06 | 12.10 | 7.05 | 3.01 | 15.12 | 18.06 | 19.18 |
| `reader-hint` | 4.00 | 8.04 | 12.09 | **6.07** | **2.00** | **14.09** | **16.48** | 18.06 |
| `reader-wt-443` | 4.00 | 8.05 | 12.10 | **6.04** | **2.01** | **14.11** | **16.67** | 18.22 |

| pair, median ms and won at 40 / 80 / 160 ms | dial | session | frame | fill |
| --- | --- | --- | --- | --- |
| `hint` − `today` | −43 7/7, −76 7/7, −158 7/7 | −40 7/7, −80 7/7, −152 7/7 | −25 6/7, −94 7/7, −227 6/7 | −41 6/7, −119 7/7, −169 5/7 |
| `wt-443` − `today` | −41 7/7, −81 7/7, −154 7/7 | −37 7/7, −85 7/7, −155 7/7 | −34 6/7, −89 6/7, −145 6/7 | −37 6/7, −92 6/7, −177 5/7 |
| `hint` − `wt-443` | −2 4/7, +5 2/7, −5 5/7 | 0 3/7, +6 3/7, −2 5/7 | +5 3/7, −6 4/7, −49 4/7 | 0 3/7, −35 5/7, −23 4/7 |

The resolver's questions (`looked`, ms from navigation, median [range]): `today` asked `_4433._https.static.test` (type 65) in
7/7 visits at every delay, at its dial (597, 1 103, 2 054 ms; `dialed` 597, 1 102, 2 053); `reader-hint` in 7/7, 29, 36 and 34 ms
after its page landed and before its config in every visit (203 [200–213], 373 [361–382], 689 [683–702]); `wt-443` never.

Against the predictions:

1. **Held.** `page` and `config` within 0.02 round trips across the three.
2. **Held.** `dial`: `wt-443` −1.01 against `today`, `reader-hint` −0.98 and +0.03 against `wt-443`; the hint won 7/7 at every
   delay against `today`.
3. **Held.** As above: the hint asks the port's name while the page's scripts load; `wt-443` asks no name past the page's.
4. **Held.** `session`: `reader-hint` −1.03, `wt-443` −1.01, both won 7/7 at every delay.
5. **Refuted.** `frame` does move: `reader-hint` −1.58, `wt-443` −1.39 against `today` by slope (won 6/7, 7/7, 6/7 and 6/7, 6/7,
   6/7); the bring-up's one round at 160 ms showed none. Between `reader-hint` and `wt-443` frame 0 ties within 0.25 at 40 and
   80 ms and spreads at 160 ms (won 4/7), where every visit dropped packets.

### Verdict (scope: this TUN plane at 20 Mbit with its 300-packet queue, a stand-in resolver one round trip away, the viewer with a 12-frame synthetic series, one container)

* **By the pre-registered rule, the first row: the hint wins the lookup back.** One `dns-prefetch` line to the transport's
  origin in the viewer's HTML makes the dial on 4433 as short as the dial on UDP 443 of the page's name: −0.98 round trips
  against today, +0.03 against 443, won in every paired round. The resolver shows why: the port's name is asked while the
  page's scripts load, about 8 round trips before the dial needs it.
* **The lookup is no reason to move the transport to UDP 443.** With the hint, 4433 and 443 tie on the dial and the session;
  the port's remaining case is reach (`udp-443.md`), not round trips.
* **Frame 0 comes about 1.4 to 1.6 round trips sooner** with either, won 6 of 7 or better at every delay; past the dial's one
  round trip the plane does not isolate where the rest comes from, and at 80 and 160 ms every visit met the queue's drops.
* **Not tried:** a real resolver (its negative answer's lifetime, a cache nearer the reader), a hint that names an origin
  other than the page's host, `preconnect` (option 2, not needed by this rule), another browser.
* Build row appended to the queue: the hint in the viewer's HTML, its origin rendered from `WT_URL` by nginx's entrypoint.

## For the owner, in plain words

Putting the picture connection on the web's usual port (UDP 443), under the page's own name, makes a first visit's
connection one network round trip faster. It needs only a different published port, no web-server change. Turning on HTTP/3
for the page with a DNS record gets the page itself one round trip sooner. The first test said the scripts after the page then
arrived later and ate that gain, but that test bench gave ordinary HTTPS an unfair head start. On a fair bench, where both
kinds of connection ramp up their speed the same way, HTTP/3 with the record keeps its round trip on the test page: the
picture connection starts about one round trip sooner, at every delay tried. So the recommendation is now to turn it on. The
test page without its early decoder file suggested the real viewer would gain only half of that; on the real viewer, run the
way a reader opens it, the page and its connection settings both arrive one round trip sooner in every paired visit, so that
half was the test page's, not the viewer's. The first picture arrives about one round trip sooner on average too (12, 60 and
140 ms at round trips of 40, 80 and 160 ms), but at 160 ms it lost 2 of 7 paired visits, where the simulated link was
dropping packets during the series' transfer; by the rule set before the run, that falls short of proving the picture gain. The fair bench also showed that preloading the large decoder file early costs about two round
trips on either protocol; the real viewer already does not do that. The two changes still compete for the same port on one
address. Nothing is applied: both changes are on the branch as diffs.

One more line in the viewer's page, a hint that tells the browser to look up the picture connection's address early, wins
back the one name lookup that kept the picture connection's port apart from the web's usual one. Measured on the real
viewer, the picture connection with the hint is ready exactly as soon as it is on the usual port, one round trip sooner
than today, in every paired visit, and the first picture about one and a half round trips sooner. So the picture
connection can stay on its own port, leave the usual port to the page's HTTP/3, and lose nothing on a first visit; the
only reason left to move it is networks that block its port. Adding the hint to the page is queued as its own change.
