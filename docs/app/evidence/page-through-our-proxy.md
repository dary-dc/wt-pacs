# Can the page stay untouched while our own connection carries its bytes?

*Opened 2026-12-25 by the queue's worker session, at the app-routes session's brief. Sources read 2026-12-25 at the
tags named. Protocol below pushed before the first counted run (its commit is cited in §Results). Behaviour only: the
hosts are an Android emulator and an iOS simulator on GitHub's runners; no time from them is a phone's.*

## The decision

Both systems let an app name a proxy for its web view (a29 of [`ways-into-an-app.md`](ways-into-an-app.md), never
tried). The idea: the page is today's, from its real `https` address, on its WebSocket; the app's proxy takes that TCP
stream inside the phone and carries it over **our** QUIC connection to a small end at the server, which hands it to the
server's own port. The page's connection then ends inside the phone, and a network change reaches only our connection.

| outcome | what it leads to |
| --- | --- |
| **P1** the viewer runs exact through the proxy and keeps its socket across a network change | a route with nothing of ours in the page; its price is §4's |
| **P2** it does not: WebTransport or the socket goes round the proxy, the web view refuses, or the socket dies at the change | the line that stops it, quoted |

## 1. What each engine sends through an app's proxy (*source*)

**Android WebView** (androidx.webkit at `androidx-main` `81a15b38f0c7`; Chromium at tag `162.0.8239.1`).
`ProxyController.setProxyOverride`: "Sets `ProxyConfig` which will be used by all WebViews in the app. URLs that match
patterns in the bypass list will not be directed to any proxy." A rule is "`[scheme://]host[:port]`", the scheme `http`,
`https` or SOCKS (`ProxyConfig.Builder.addProxyRule`). Each kind of request, in Chromium's network stack:

* **WebTransport refuses a proxy.** `DedicatedWebTransportHttp3Client::DoCheckProxyComplete`:
  "`// If a proxy is configured, we fail the connection.` `if (!proxy_info_.is_direct()) return ERR_TUNNEL_CONNECTION_FAILED;`"
  It neither goes round the proxy nor through it: the dial fails, unless a bypass rule names the host.
* **HTTP/3 is not spoken to a TCP proxy.** `HttpStreamFactory::Job::DoInitConnectionImpl`: "QUIC can not be spoken to
  non-QUIC proxies. This error should not be user visible, because the non-alternative Job should be resumed." The
  page's `fetch` falls to HTTP/2 or 1.1 inside the proxy's tunnel.
* **The WebSocket goes through it**: the job controller resolves a proxy for every stream, WebSockets included, and
  the WebSocket over HTTP/3 only "`proxy_info_.is_direct()`" (`http_stream_factory_job_controller.cc`).
* **At a network change** Chromium closes the pool's *idle* sockets and pending connects
  (`TransportClientSocketPool::FlushWithError`: `CancelAllConnectJobs(); CloseIdleSockets(...)`), and on Android
  HTTP/2 sessions are made "going away" rather than closed (`spdy_go_away_on_ip_change = true` under `IS_ANDROID`):
  a socket in use, as the WebSocket's is, is left open (*derived* from those lines).

**iOS WKWebView** (WebKit at `d8e21fca1191590f19ad135448892b63e175a221`). `WKWebsiteDataStore.proxyConfigurations`
reaches the network process as `nw_proxy_config_t`s (`NetworkSessionCocoa::setProxyConfigData`), and
`SessionWrapper::initialize` applies them to every `NSURLSession` the store makes:
"`networkSession.applyProxyConfigurationToSessionConfiguration(configuration);`" — loads and WebSockets alike, since
`createWebSocketTask` makes its task from that session (`[sessionWrapper->session webSocketTaskWithRequest:...]`).

* **WebTransport refuses a TCP proxy.** `NetworkTransportSession::create`: "`if (... sessionCocoa->proxyConfigurationRequiresTCPProtocols()) return nullptr;`",
  true when every configuration is one of `http`, `https`, `socksv4`, `socksv5`, `shoes`, `http_connect`,
  `https_transparent`, `http_connect_over_tls` (`isProxyTypeTCPOnly`). Any other kind (a relay, *theory*: MASQUE's)
  is added to WebTransport's own parameters (`applyProxyConfigurationToNWParametersForWebTransport`).

So on both systems an HTTP CONNECT proxy carries the page's loads and its WebSocket and **refuses its WebTransport**;
the product's page then takes its WebSocket, as it does after any dial that never reached the server
([`../../transport/design.md`](../../transport/design.md) §Decided, the fallback).

## 2. The trial

**The relay** ([`lab/page-relay`](../../../lab/page-relay/src/main.rs), Rust, quinn 0.11): the phone's end is an HTTP
CONNECT proxy on `127.0.0.1:8118`; a `CONNECT` naming an origin it serves (one on Android, two on iOS; *corrected 2026-12-26*: "the one origin it serves") opens one bidirectional stream on one
QUIC connection to the server's end; any other target is answered `403`. The server's end opens, for each stream, a TCP
connection to the target the stream's first byte numbers among those it was started with (one on Android, two on iOS):
an index crosses the wire, never an address, so it cannot be asked for a host it was not started with (*corrected
2026-12-25*: this said "the one address it was started with: no address crosses the wire"; the index came with the iOS
run's second target).
The QUIC certificate is pinned by its SHA-256. The page's own TLS runs inside, end to end with the server.

**Android** ([`lab/page-through-our-proxy/`](../../../lab/page-through-our-proxy/README.md)): an app of one
`WebView` that sets the override (or not) and loads `about:blank`; the driver navigates it to the release's page over
DevTools. The phone's end runs as a process on the emulator (`adb shell`), not inside the app: the page's socket reaches
it on loopback as it would in the app (*theory*); the release's images from `deploy/compose.yml` on the runner; the
server's end beside them, its target the web container's port 443.

Arms, interleaved in a seeded order, three rounds: **direct** (no override: the page's own WebTransport) and
**proxied** (override to `http://127.0.0.1:8118`). Visits: **open** (a cold open of preset `nearby`, its fill to the end)
and **wifi** (the same, Wi-Fi off 8 s after the first picture during the scroll, on at 20 s, off at 32 s, on at 44 s,
the schedule of [`release-on-an-android-emulator.md`](../../client/evidence/release-on-an-android-emulator.md)). Per visit:
first picture, every frame received exact by the page's digests, the fill's end, the server's WebSocket upgrades
(nginx's `101` lines) and WebTransport sessions, the relay's tunnels and its connection's moves.

**iOS**: the same page in a `WKWebView` whose data store names the proxy, on the simulator, against `series-server`
built for macOS; open visits only (a simulator's network cannot be switched apart from the Mac's).

Mutants, once each: **alter** (the phone's end flips one byte of each tunnel's downstream at offset 100 000) must end
in an error the page shows, never a frame shown as exact; **unused** (the relay running, the override not set) must be
caught by the check that the relay carried the page's bytes.

## 3. Predictions (*theory*)

* proxied, open: first picture and every frame exact; 0 WebTransport sessions at the server, 1 WebSocket upgrade or
  more, all through the relay (its tunnels ≥ 1). **Refuted** if a WebTransport session reaches the server, or no tunnel
  opens.
* proxied, wifi: **one** WebSocket upgrade for the visit (the socket kept), the relay's connection moved or kept, every
  frame exact. **Refuted** if the page opens a second WebSocket during the switches.
* direct, wifi: the page's WebTransport session is lost or migrated by quinn; its count is recorded, not predicted.
* alter: a TLS error in the page (a bad record MAC), the page re-dials, no inexact frame shown. unused: tunnels = 0.

## 4. The price (*theory* until §Results moves a line)

* **Copies**: the page's bytes go from the server's TLS to the server end's TCP, into its QUIC, out of the phone's
  QUIC, into the phone end's TCP on loopback, out to the web view: two kernel crossings more each way than the page's
  own socket, and encryption twice (the page's TLS inside our QUIC's).
* **One ordered stream inside another transport**: the page's WebSocket is one TCP stream, so a jump's ask waits
  behind the fill's bytes already sent on it; QUIC under it removes the TCP's own head-of-line loss but not the
  WebSocket's order.
* **Limits**: the relay's flow-control windows sit between the page's TCP and the server: a stalled page reader
  backs up into the relay's buffers, then into our QUIC's credit.
* **The server's end**: a process beside the server that accepts any QUIC client with the ALPN and opens only the
  targets it was started with. No client is authenticated: the pinned certificate protects the phone from a false
  server, not the server from a stranger, so every target is open to anyone who reaches the end's UDP port, and a target
  served on loopback only is widened to it (on Android `127.0.0.1:443`, which `deploy/compose.yml` publishes on loopback,
  behind `0.0.0.0:4434`). What would keep it safe (*theory*): a token or a client certificate each phone end presents,
  and public targets only. The server sees every reader at the end's address, so admission by the reader's address
  needs the end to pass it on, as nginx does with `X-Real-IP` (*corrected 2026-12-25*: this said "its exposure is the
  port's own").
* **The phone's end on Android** listens on a loopback port any app on the device can dial (*theory*), and through it
  reach the server's end as the page does.

## Protocol amendment, 2026-12-25 18:04 (pushed before its run)

The first iOS run (§Results, iOS) showed WebTransport going round the proxy. An arm is added on iOS alone:
**proxied-ws**, the same proxy with the page told to take its WebSocket (`?client=ws`, a parameter the product page
honours). Three rounds of direct, proxied and proxied-ws interleaved by `SEED`, then both mutants on proxied-ws.
*Prediction:* proxied-ws exact, every WebSocket tunnel through the relay, 0 WebTransport sessions. **Refuted** if the
socket reaches the server with no tunnel. The simulator's WebKit build is recorded.

## Results

Protocol at `950087f4f`, pushed before every counted run. Fixtures: the release's page (this branch, from
`claude/app-docs-gather` `aa62b4f8d`) and its images; Android: a series of 160 distinct 1024² frames coded HTJ2K
lossless with their digests, preset `nearby`, the emulator `android-36` `google_apis` x86_64 on `ubuntu-24.04`, WebView
133.0.6943.137 (the image's own, older than the Chromium tag read in §1), the relay's phone end a process on the emulator;
iOS: 80 copies of the contract's frame grey-16, which `ios.sh` copies into the series at run time, `series-server` and `dev-server.py` on the Mac, the iOS 26.5
simulator, Xcode 26.6, `macos-26`, the phone end a process on the Mac. Behaviour only; nothing is timed.

**Android** (run 51819730736 at `ac01d9dc7`; rows: [`lab/page-through-our-proxy/rows/android-51819730736`](../../../lab/page-through-our-proxy/rows/android-51819730736/rows.jsonl)), **measured**:

| arm, visit | first picture, 160 of 160 exact, fill ended | server: WebSocket upgrades, WebTransport sessions | relay: tunnels, moves of its connection |
| --- | --- | --- | --- |
| direct, open | 3 of 3 | 0, 1 each | 0, 0 |
| direct, wifi | 3 of 3 | 0, 2 each | 0, 0 |
| proxied, open | 3 of 3 | 1, 0 each | 2, 0 each |
| proxied, wifi | 3 of 3 | **1**, 0 each | 2, **4** each |

* Through the proxy the page's WebTransport never reached the server and the page took its WebSocket, through the relay,
  as §1 reads. Two tunnels a visit: the page's loads (≈205 kB down) and the WebSocket (103 038 580–103 038 624 B down).
* Across four Wi-Fi switches the page kept **one** WebSocket and every frame exact; the relay's QUIC connection moved
  at each switch (the server end saw the peer's address change 4 times) and kept its streams. **P1 on the emulator.**
  The direct page's WebTransport ended once in the same schedule and was dialled again (2 sessions a visit).
* Mutants: **alter** (one byte flipped a tunnel) — the page showed no frame, received 0, its TLS refused the tunnel;
  never a frame shown as exact. It broke the page's loads before its WebSocket opened (nginx saw no upgrade; the
  tunnels carried 192 kB, 108 kB and 6 kB down), so on Android it did not exercise the frames' path; on iOS it did
  (§4, as measured). **unused** (no override) — exact over its own WebTransport, and caught by the relay's
  tunnel count (0). The server end opens only its one target: a `CONNECT` to another `host:port` is answered `403` by
  the phone end (checked on the container with `curl`, not in a counted run).

**iOS, first run** (run 51820499212 at `bc1af8d55`; rows: [`lab/page-through-our-proxy/rows/ios-51820499212`](../../../lab/page-through-our-proxy/rows/ios-51820499212/rows.jsonl)), **measured**:
WKWebView sent every load through the proxy (71 tunnels a visit to the page's origin; `dev-server.py` is HTTP/1.1), but
**its WebTransport went round it**: one session a visit reached the server straight, no tunnel to the socket's port,
80 of 80 exact, 3 of 3. So on the iOS 26.5 simulator the frames do not cross our connection unless the page takes its
WebSocket. This contradicts §1's reading of WebKit `main`, whose `NetworkTransportSession::create` refuses WebTransport
under a TCP proxy: the shipping WebKit predates that line (*derived*; its build is recorded from the amended run). Mutants:
alter caught (0 received); unused caught by the check.

**iOS, amended** (run 51828565565 at `8282abbf4`, WebKit 8624.2.5.10.4; rows: [`lab/page-through-our-proxy/rows/ios-51828565565`](../../../lab/page-through-our-proxy/rows/ios-51828565565/rows.jsonl)), **measured**:

| arm | 80 of 80 exact, fill ended | WebTransport sessions at the server | tunnels: to the page's port, to the socket's |
| --- | --- | --- | --- |
| direct | 3 of 3 | 1 each | 0, 0 |
| proxied | 3 of 3 | 1 each (round the proxy) | 71, 0 each |
| proxied-ws | 3 of 3 | 0 | 71, **1** each |

The first run's finding repeats on this build (3 of 3), and the page told to take its WebSocket runs exact with the
socket through the relay (3 MB a visit through its one tunnel). Mutants on proxied-ws: alter caught (0 received),
unused caught (no tunnel). The run before it (51826314250) ended at a script defect before its first unit and has no rows. 51818354763
(iOS at `40331ea8b`) ran one unit (`proxied`, open), whose page load timed out (`NSURLErrorDomain Code=-1001`), then stopped at a
script defect (`proxy[@]: unbound variable`) as the second began; no rows kept (*corrected 2026-12-26*, from its job
log: this said it too "ended at a script defect before its first unit", "the page server not up").

## Verdict

**P1 on the Android emulator** (WebView 133): the release's page, untouched, runs exact through an app's proxy and keeps
its socket across four Wi-Fi switches while our connection moves under it. **On the iOS 26.5 simulator, P2 for the page
as it is**: WKWebView's WebTransport goes round an HTTP CONNECT proxy, so the frames would not cross our connection;
**P1 once the page takes its WebSocket** (a query parameter today; in an app, its transport file), exact, through the
relay. Not run: a network change on iOS (a simulator's network is the Mac's), the relay inside an app (it ran as a
process beside the web view), any phone, any time. Scope: one emulator image, one simulator runtime, loopback links.

## 4, as measured

* **The page's own choice moves the route on iOS**: `main`'s WebKit refuses WebTransport under such a proxy (§1), the
  shipping build sends it round. An app must name the WebSocket to the page on iOS, and on Android may (its WebTransport
  fails at once there; whether that first failed dial costs time is not measured).
* **Tunnels**: on Android two a visit (the loads share one, the WebSocket the other); on iOS against `dev-server.py`
  (HTTP/1.1) 71 a visit. Each is a QUIC stream on one connection: no new handshake, but each the relay must open.
* **What crosses**: the page's TLS bytes, unchanged (a flipped one is refused by the page's TLS, the alter mutant);
  our QUIC's own overhead on top is not counted here.
* **Which address the server saw**: nginx logged `172.18.0.1`, the compose bridge's gateway, for the direct page and
  the relay alike, so on Android the address cannot tell the arms apart. Time and bytes do: each of nginx's six `101`
  lines (102 485 817–821 B sent) closes in the same second as one of the relay server end's six WebSocket streams
  (103 038 580–624 B down), and the relay carried no stream in a direct visit. On iOS the alter mutant's four
  WebSocket tunnels end in the same second as series-server's four refused WebSocket ends (`BadRecordMac`): the server
  saw the altered bytes arrive through the relay. That admission by address would count the relay stays *theory*
  (*corrected 2026-12-25*: this said "saw every reader at its own address (127.0.0.1); admission by address would count
  the relay"; `127.0.0.1` was the emulator's address at the relay's end, not a reader's at the server).
* The copies, the order of one stream inside another, and the limits stay *theory* (§4).

## For the owner

An app can leave our web page exactly as it is and still carry its traffic over our own connection: the app tells
its web view "send everything through this proxy", the proxy lives inside the app, and it forwards the page's
connection over our QUIC link to a small relay next to the server. The page never sees the network change, because
its connection ends inside the phone; only our link has to cope, and on the Android emulator it did, moving to the new
network four times while the page kept one WebSocket and showed every frame exact.

The catch is that the page then uses its WebSocket, not WebTransport: both engines refuse to send WebTransport
through this kind of proxy, and on the iPhone's current engine it even slips past the proxy and goes direct, so on iOS
the app has to tell the page to use its WebSocket. The price, not yet measured: the bytes are encrypted twice and
copied through the app, a jump can wait behind a fill already on the one stream, and the server sees every reader
as the relay unless the relay passes the reader's address on. Nothing here ran on a phone, on an iPhone's network
change, or with the relay inside a real app; those are the next trials if this route is wanted.
