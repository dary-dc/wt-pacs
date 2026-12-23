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

## Results

(Counted run below this line, after the commit that pushed this page.)
