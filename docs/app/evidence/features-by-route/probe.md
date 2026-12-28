# The features probe: the page's not-known cells, used on emulators and simulators

*Protocol pre-registered 2026-12-24 23:18 UTC (`ef73e4623`) by the session that built the probe, before any counted run, from
[`../features-by-route.md`](../features-by-route.md) §3 and §6. The probe is `lab/devices/features-probe/`; the workflow
`.github/workflows/app-features-probe.yml`. Behaviour only: no speed, no memory limit and no hardware decoder is
concluded from it; §6's items 2 (n7), 5 (n15) and 7 (n22) stay owed on a device whatever it shows.*

## Protocol

**The page** (`features.html`) uses each need and reports what happened, one JSON row a load, posted to the run's
server and handed to the app where the app listens (iOS's `result` handler, Android's `probeApp.save`):

| case | need, §6 item | what the page does |
| --- | --- | --- |
| `av1` | n6, item 1 | in a module worker, the client's own `av1-webcodecs.js` `probe` of each layout (`g8`, `g10`: a 16×16 unit and its FNV-1a), and `VideoDecoder.isConfigSupported` of each layout's codec string, `prefer-software` (as the client configures) and `no-preference` |
| `webTransport` | n12, n14, item 3 | one session, one bidirectional stream asking 32 MiB (past 23 MiB) from `wt_server.py`; exact when every byte i is i mod 251 (sampled every 4093 bytes and each read's last); first with `serverCertificateHashes`, then, if that is not ready, by the system's trust; `getStats` where it exists |
| `storage` | n9, item 4 | `estimate`, `persisted`, `persist` |
| `kept` | n20, n31, n8, item 6 | writes a token to `localStorage`, IndexedDB, a cookie and the origin's private file system; the app or browser is ended and launched again on the same URL with `phase=read`, which reads each back |
| `fullscreen` | n25, item 8 | `fullscreenEnabled`, the two request methods, and one request without a gesture |
| `beacon` | n27, item 9 | `sendBeacon` of a 65 535-byte text body to the server, then a `keepalive` `fetch` of the same; the server says how many bytes arrived |
| header | n5, n33, item 10 | `isSecureContext`, `crossOriginIsolated`, `typeof SharedArrayBuffer` |

**Routes.** Android 16 emulator (`android-36;google_apis;x86_64`), the app shell probe opened on the page by its `url`
extra: **A-app** (`https://appassets.androidplatform.net/coop/`, the client's isolation headers) and **A-net** (the
page from the runner over https, the same headers), each on the image's own WebView and on the Chromium snapshot's
(1779747, `viewer-in-app-shell.md`'s fixture), WebView started with `--ignore-certificate-errors`; Chrome for Android
where the image has it, else the runner's own Chrome as the control (desktop, named so). iOS simulators, the newest
iOS 26 and iOS 27 runtimes the runner has: the iOS shell probe as **I-app** (`probe://app/`), **I-app-fullscreen**
(the same with `isElementFullscreenEnabled` set), **I-net** (https, the run's CA trusted), **Safari** (the control);
and the header alone on `probe://`, `tauri://`, `capacitor://` and https, each under `/iso/` with COOP and COEP sent
(Tauri's and Capacitor's iOS schemes served by the probe's own handler: their scheme names, not their frameworks).

**Rounds.** Three, routes in a seeded order a round (seed 20261224 + round). A cell is answered when its three rounds
agree; otherwise it is reported as unsettled, with each round's answer.

**What each cell is expected to show** (*theory* from §3; each line says what refutes it):

| need | Android WebView, A-app and A-net | iOS, I-app and I-net | controls |
| --- | --- | --- | --- |
| n6 | both layouts supported (`prefer-software` too) and exact, both WebViews (Chromium's dav1d) | not supported: AV1 only where hardware exists, and the runner's chip has none (*theory*); a "supported" refutes it | Chrome as Android; Safari as iOS |
| n12 | ready with hashes, 32 MiB exact, both WebViews | iOS ≥ 26.4: ready (MDN 26.4, MDN's mirror of Safari's version, not Apple's word on WKWebView) and exact; whether hashes are taken **not known**; I-app as I-net (**not known**); below 26.4: no `WebTransport` | Chrome as Android; Safari as I-net |
| n14 | `getStats` absent at 133, present at the snapshot (MDN 160) | present from 26.4 | as their engines |
| n9 | `estimate` gives a quota above 0; `persist` a boolean | `estimate` above 0 at I-net; I-app **not known** | as their engines |
| n20, n31, n8 after relaunch | every store kept, both routes | I-net every store kept; I-app **not known** (a cookie on a custom scheme expected not kept, *theory*, weak) | Chrome every store; Safari every store |
| n25 | `fullscreenEnabled` true, both methods present; the request without a gesture refused | I-app and I-net: no element API (MDN `webview_ios: false`); I-app-fullscreen **not known**, the question | Safari on an iPhone: none ("Only available on iPad") |
| n27 | 65 535 bytes arrive by each | I-net arrives; I-app to our https server **not known**, *theory* yes | arrive |
| n5 on schemes | — | `probe://`, `tauri://`, `capacitor://` not isolated (as `ios-shell.md` i1 measured for `probe://`); https isolated (i1b) | — |

A cell answers its §6 item only for the engine version the row names; the emulator's and simulator's processor, GPU
and memory are the runner's, so nothing about a phone's hardware is concluded.

## Protocol, amended 2026-12-24 23:31 UTC after the setup run, before any counted run

Run 51685145620 (`c994f18cd`) is a **setup run**: its Android rows are kept raw in
[`probe/setup-51685145620/`](probe/setup-51685145620/) and count for nothing; its iOS job never started (below). It
found three faults of the tools, not of the engines, each fixed before the counted run:

1. The app shell probe never enabled DOM storage, so WebView gave `localStorage` as `null` (*measured*, both WebViews,
   every round) and the page's store case threw before reaching the other stores. The shell now sets
   `domStorageEnabled`, as any shell that keeps the page must (*derived*: the preset and the usage choices are in
   `localStorage`, n20); the page settles each store apart.
2. The relaunch followed the write within about 2 s, and Chrome then lost `localStorage` and the cookie (*measured*,
   Chrome 133 on the emulator, 3 of 3; the runner's Chrome lost the cookie once in 3): what a store holds after a kill
   seconds after a write is a different question. Each driver now waits **30 s** between the write's row and the stop.
3. The `keepalive` fetch from `appassets.androidplatform.net` arrived whole but its promise was refused, the reply
   lacking `Cross-Origin-Resource-Policy` under the page's COEP; `serve.py` now sends `cross-origin` on its replies.

Added: **A-app-fullscreen**, the A-app page in a shell whose `WebChromeClient` shows the view a page puts full screen
(the setup run's WebView gave `fullscreenEnabled` false and "Fullscreen is not supported" with no such client);
expected: `fullscreenEnabled` true (*theory*, from the platform's `onShowCustomView` contract).

**iOS 27 is not run.** The `macos-26` runner holds Xcode 26.0 to 26.6 and the iOS 26.2, 26.4 and 26.5 simulator
runtimes, no iOS 27 (*measured*, its `simctl list runtimes`); the counted run takes iOS **26.2** (below WebTransport's
26.4 in MDN) and **26.5**. iOS 27's cells stay owed. The image's Chrome for Android is 133; no newer Chrome is
installed, so the Android control is Chrome 133 and the runner's own desktop Chrome (named in each row).

## Results, Android: run 51687240464 (`4e80c0aac`), 2026-12-24

*Measured*, raw rows and the verdict lines in [`probe/51687240464/android/`](probe/51687240464/android/). Fixture: the
Android 16 emulator (`BE2A.250530.026.F3`, x86_64, `swiftshader_indirect`, 4 GiB) on a GitHub `ubuntu-24.04` runner;
WebView **133.0.6943.137** (the image's) and **162.0.8232.0** (the snapshot); the image's Chrome **133** and the
runner's desktop Chrome **158.0.8127.88** (headless) as controls; `serve.py` and `wt_server.py` (aioquic 1.2.0) on the
runner, reached at `10.0.2.2`. Every cell below agrees in **3 of 3** rounds, every route.

| need, §6 item | A-app and A-net, WebView 133 | the same, WebView 162 | Chrome 133 (Android), 158 (desktop) | against the protocol |
| --- | --- | --- | --- | --- |
| n6, 1 | `g8` and `g10` supported (`prefer-software` and `no-preference`) and **exact** by the client's probe | the same | the same | holds |
| n12, 3 | ready with hashes, **32 MiB exact**, from `appassets.androidplatform.net` as from the runner's https | the same | the same | holds |
| n14 | `getStats` absent | present (5 keys) | absent at 133 and 158 | holds (MDN 160) |
| n9, 4 | `estimate` quota above 0; `persist` **false** | the same | the same | holds (a boolean) |
| n20, n31, n8, 6 | `localStorage`, IndexedDB, the cookie and the file all **kept** across a relaunch 30 s after the write | the same | the same | holds |
| n25 | `fullscreenEnabled` **false**, a request refused "Fullscreen is not supported"; with the shell's `WebChromeClient` (A-app-fullscreen) true, a request without a gesture refused "Permissions check failed" | the same | true; the same refusal | **refuted** as written: WebView offers the element API only to an app that shows the view it hands over |
| n27, 9 | 65 535 B arrive by `sendBeacon` and by `keepalive`, cross-origin from the app's origin too | the same | the same | holds |

Seen, not asked: `crossOriginIsolated` false in every WebView load at `/coop/` (the client's three headers, the shell's
allowlist call as for its other loads), true in both Chromes; ~~not reconciled here with `viewer-in-app-shell.md`'s
isolated 162 rows, whose load differs~~ (*corrected 2026-12-25*): as
[`app-shell-emulator.md`](../../../native/evidence/app-shell-emulator.md) I4 measured, COOP and COEP without
`Document-Isolation-Policy` leave both WebViews not isolated; `viewer-in-app-shell.md`'s isolated rows had that header.
The setup run (above) measured the two shell faults: no `domStorageEnabled`
gives `localStorage` as `null`; a kill about 2 s after a write lost Chrome 133's `localStorage` and cookie.
**Replicated** in run 51690580765 (`5b981bd10`, the same fixture; [`probe/51690580765/android/`](probe/51690580765/android/)): every
cell the same but one, A-app on WebView 162, whose `keepalive` fetch failed once in 3 ("Failed to fetch", nothing
arrived); `sendBeacon`, the product's (`telemetry.js`), arrived in 6 of 6 there. **Not run:** §6 item 3's loopback origin (the shell serves no page on the loopback); items 11 to 13, added to §6 after
this protocol was fixed. Scope: behaviour on an x86_64 emulator; nothing about a phone's decoder, memory or speed.

## Protocol, amended between the Android and the iOS counted runs (written 2026-12-25, after the run)

Written after run 51690580765, from its commits; reporting and retries only, no case or expectation changed. Run
51687240464's iOS job ended in round 1 on a simulator timeout: its rows are kept raw as setup in
[`probe/setup-51687240464-ios/`](probe/setup-51687240464-ios/) and count for nothing. Then `5b981bd10`, before run
51690580765: a refused WebTransport's row carries the error's `source`, `streamErrorCode` and the milliseconds from the
constructor; `wt_server.py`'s log is kept as an artifact; a simulator launch or `openurl` that fails is retried up to
three times, 10 s apart.

## Results, iOS: run 51690580765 (`5b981bd10`), 2026-12-25

*Measured*, raw in [`probe/51690580765/ios/`](probe/51690580765/ios/) (rows, verdict lines, the WebTransport server's
log). Fixture: a GitHub `macos-26` runner (arm64), Xcode 26.6, simulator runtimes **iOS 26.2** (23C54, Safari 26.2)
and **iOS 26.5** (23F77, Safari 26.5), device type iPhone 16; the iOS shell probe built at `5b981bd10`; `serve.py` and
`wt_server.py` (aioquic 1.2.0) on the Mac at `probe-host.test`, the run's CA in each simulator's keychain. Every cell
agrees in **3 of 3** rounds (the WebTransport refusals differ only in their milliseconds).

| need, §6 item | I-app (`probe://`) | I-net (https) | Safari (control) | against the protocol |
| --- | --- | --- | --- | --- |
| n6, 1 | `g8`, `g10` **not supported** (either preference), the client's probe not exact | the same | the same | holds (the runner's chip; a phone's is *device*) |
| n12, 3 | 26.2: no `WebTransport`. 26.5: the constructor exists; ~~QUIC and TLS complete (ALPN `h3`, by hashes and by trust), then~~ the session is refused **before its CONNECT** reaches the server (*corrected 2026-12-25*: this run's log shows only the ALPN chosen, which a client refusing the certificate also leaves; TLS completing is shown by run 51702958574, §Results 2 and 3) | the same | the same | 26.2 holds; 26.5 **not answered**: refused by this server, which Chrome and WebView use |
| n14 | no session to read | the same | the same | not answered |
| n9, 4 | `estimate` quota above 0; `persist` **false** | the same | the same | answered: a scheme origin has a quota |
| n20, n31, n8, 6 | `localStorage`, IndexedDB and the file **kept** across a relaunch; the cookie **never set** | all four kept | all four kept | answered; the cookie as predicted (*theory*, weak) |
| n25, 8 | no element API; with `isElementFullscreenEnabled` (I-app-fullscreen): `fullscreenEnabled` true, `requestFullscreen` a function, a request without a gesture refused "Cannot request fullscreen without transient activation" | no element API | no element API (an iPhone) | answered: **the setting gives the page the element API** on an iPhone simulator |
| n27, 9 | 65 535 B arrive by `sendBeacon` and by `keepalive`, from `probe://` to our https server | the same | the same | answered: yes |
| n5 on schemes, 10 | `probe://`, `tauri://`, `capacitor://` at `/iso/` with COOP and COEP: **not isolated** | https `/iso/`: isolated | — | answered for the scheme names (not the frameworks' own handlers) |

The WebTransport refusal on 26.5: the server logged ~~18 completed handshakes~~ 18 ALPN choices (9 loads × 2 tries)
and **no request** (*corrected 2026-12-25*: the line, printed on aioquic's `ProtocolNegotiated`, comes before the
client checks the certificate, and a wrong hash on desktop Chrome leaves the same log; run 51702958574's server, which
also logs the client's Finished and the close, shows TLS completed in 18 of 18, then the request cancelled and the
connection closed with 0x100); the page saw `WebTransportError`, source `session`, an empty message, 39 ms to 12 s
after the constructor. That WebKit wants from the server's SETTINGS something aioquic 1.2.0 (WebTransport draft 02)
does not send is *theory*, not checked (*since measured*: the max-sessions setting, §Results 2 and 3). **iOS 27: not
run** (no runtime on the runner). Scope: behaviour on a simulator; nothing about an iPhone's decoder, memory, GPU or
speed.

## Verdict, with its scope

Of §6's ten items, the emulator and the simulators answer **seven** (1 on both systems; 4, 6, 8, 9 and 10 on iOS; 3 on
Android): AV1 by WebCodecs is exact in Android's WebView 133 and 162 and absent on the iOS simulator's chip;
WebTransport carries 32 MiB exactly in Android's WebView from the app's own https origin; an app scheme on iOS has a
quota, keeps `localStorage`, IndexedDB and the private file system across a relaunch but no cookie, sends
`sendBeacon` to our server, and is never isolated under any of the three scheme names; `isElementFullscreenEnabled`
gives WKWebView's page the element Fullscreen API on an iPhone. Two cells move from the reading: WebView offers the
Fullscreen API only to an app whose `WebChromeClient` shows the view (A-net and A-app as written: no), and an Android
shell must turn DOM storage on. **Open:** item 3 on iOS (WebTransport in WKWebView refused by this stand-in server on
26.5; against the product's server not run), iOS 27 (no runtime), Android's loopback origin; items 2, 5 and 7 stay
*device*; items 11 to 13 were added after this protocol.

## For the owner, in plain words

We put a small test page inside the two test apps, one for Android and one for iPhone, and ran it on Android and
iPhone simulators on GitHub's machines, three times each, with Chrome and Safari as the yardstick. It used each
feature the viewer needs rather than asking whether it exists. On Android everything the viewer needs worked inside
the app's web view, with two things the app itself must switch on: saved settings (off by default) and full screen.
On iPhone most things worked inside the app too: saved settings survive a restart, reports reach our server, and full
screen works once the app allows it; cookies do not stick on the app's own address, which today's viewer does not
use. Two things remain unknown: whether an iPhone app's web view can use our fast connection (it connected to our
test server but then gave up, while Android and Chrome used the same server fine; the next step is to try it against
our real server), and anything on iOS 27, which GitHub's machines do not have yet. Nothing here says how fast a phone
is; that needs a real phone.

## Protocol 2, WebTransport in WKWebView against the product's server: pre-registered 2026-12-25 01:23 UTC

*By the session that builds and runs it, before any counted run; its commit is cited in the result. Behaviour only, as
the first protocol: nothing from it is an iPhone's time.*

**Decides** n12 on iOS (§6 item 3): whether the page's own WebTransport opens and carries a series in WKWebView on
iOS 26.5, from I-app's scheme and from I-net, Safari as the control. If the product's server is refused there too, the
error and the server's log are the result. Each outcome and what it leads to:

* the product's server **ready** and carrying in I-app: n12 answered *yes* on iOS 26.5 for the product (with how many
  frames arrive), and the first run's refusal belongs to the stand-in server;
* the product's server **refused** as the stand-in was: n12 answered *no* on iOS 26.5 with wtransport 0.7.2, and a fix
  row for what the client's SETTINGS (below) show the server lacks is appended with its review;
* I-app and I-net **differ**: the app scheme's origin is the cause, and n12 is *yes* for I-net only.

**Sources** (read 2026-12-25, quoted verbatim). WebKit, `Source/WebKit/NetworkProcess/webtransport/cocoa/
NetworkTransportSessionCocoa.mm` at `WebKit-7624.5.3.10.4` (`0eba3b386945`), read before the run to find the code; the
run records the 26.5 runtime's `WebKit.framework` version and the result re-quotes the tag that matches it. The
session is a Network.framework group, `nw_parameters_create_webtransport_http(configureWebTransport, configureTLS,
configureQUIC, configureTCP)` (258); WebKit sets the client's options only: "nw_webtransport_options_set_is_datagram(options,
true);" (211), "nw_webtransport_options_add_connect_request_header(options, "wt-available-protocols",
protocols.utf8().data());" (219), "nw_quic_set_max_datagram_frame_size(options,
std::numeric_limits<uint16_t>::max());" (253). No SETTINGS identifier is in WebKit: what the client asks of the
server's SETTINGS is decided in Network.framework, closed source (**not readable**).

The drafts (IETF, `draft-ietf-webtrans-http3`). -07 (June 2023) §3.1: "both the client and the server MUST send a
SETTINGS_WEBTRANSPORT_MAX_SESSIONS value greater than "0" in their SETTINGS frame." and "The client MUST NOT send a
WebTransport request until it has received the setting indicating WebTransport support from the server."; its value
"0xc671706a" (-07 to -12). -14 (October 2025): "Clients MUST NOT attempt to establish WebTransport sessions until they
have received the setting indicating WebTransport support from the server.", SETTINGS_WT_MAX_SESSIONS "0x14e9cd29"
(-13, -14). -15 (March 2026): "servers supporting WebTransport over HTTP/3 send: *  A SETTINGS_WT_ENABLED setting with
a value greater than "0"", "0x2c7cf000". The `WT-Available-Protocols` header WebKit sends is named from -12 on (*source*:
0 mentions in -02, -07, -09; 5 or more in -12 to -15).

The servers. aioquic 1.2.0 (`h3/connection.py` 659–667) sends `ENABLE_CONNECT_PROTOCOL: 1` and, with WebTransport on,
"settings[Setting.H3_DATAGRAM] = 1" and "settings[Setting.ENABLE_WEBTRANSPORT] = 1" (0x2B603742, draft -02): no
max-sessions or enabled setting of any draft. wtransport 0.7.2 (`driver/streams/settings.rs` 27–30, the product's)
sends ".enable_connect_protocol()", ".enable_webtransport()", ".enable_h3_datagrams()",
".webtransport_max_sessions(VarInt::from_u32(1))", the last being "0xc671_706a" (`wtransport-proto` 0.7.2
`settings.rs` 248): -07 to -12's identifier, not -13's or -15's.

**Theory.** Network.framework, following the drafts' rule, waits for a setting aioquic never sends and refuses the
session before its CONNECT, which is what run 51690580765 saw. wtransport sends -07's; Safari 27.2 for macOS opened
the product's sessions (`docs/transport/evidence/safari-session.md` §Results, *measured*), which is consistent with
-07's being enough, on macOS's Network.framework, not iOS 26.5's.

**Arms**, three servers on the Mac at `probe-host.test`, each on its own port, one certificate (`certs.sh`):
`aioquic` (`wt_server.py` as in run 51690580765, udp 8444); `aioquic-sessions` (the same, adding
SETTINGS_WEBTRANSPORT_MAX_SESSIONS 0xc671706a = 1, so its SETTINGS carry wtransport's identifiers, udp 8445);
`series-server` (the product, built as `safari-session.md` §The server on macOS, udp 4433, a fixture of 32 frames of
1 MiB, 32 MiB as the first protocol's case). Both aioquic arms log each SETTINGS identifier the client sends (hex) and
every close, with aioquic's own log at INFO.

**Routes** I-app, I-net and Safari on the iOS 26.5 runtime (iPhone 16); no iOS 27 runtime on the runner (§Protocol,
amended). **Rounds**: three; in each, the nine route × arm loads in a seeded order (seed 20261225 + round).

**The case.** On the two aioquic arms, the probe's `webTransport` case as written (with hashes, then by trust if not
ready). On `series-server`, the product's client (`client/transport/ts/dist/session.js`, built at the run's commit):
`TransportSession.connect` with the hash, then by trust if the dial fails; frames 0 to 31 asked one at a time, each
SHA-256 compared with the fixture's; the first error ends the load and is recorded with the frames before it.

**Predictions** (*theory*; each says what refutes it):

| | prediction | refuted by |
| --- | --- | --- |
| P1 | `aioquic`: refused before its CONNECT, every route, as run 51690580765 | a `ready` |
| P2 | the client's SETTINGS carry one WebTransport identifier of -07, -13 or -15; which one names the draft Network.framework speaks (the answer, no prediction of which) | none sent |
| P3 | `aioquic-sessions`: ready and 32 MiB exact if P2's identifier is -07's; refused if it is -13's or -15's | the other |
| P4 | `series-server`: ready, I-app as I-net as Safari; whether all 32 frames arrive is not predicted (macOS 15's Safari stalled after 7 frames, macOS 26's once in 3 after 23) | a refusal |

A load the tools fail (no row, a build fault) is a setup fault, fixed and rerun, its rows kept raw and counted for
nothing, as the first protocol's setup run.

## Protocol 3, the engine under Lockdown Mode in WKWebView (§6 item 12): pre-registered 2026-12-25 01:34 UTC

*By the session that builds and runs it, before any counted run. Behaviour only.*

**Decides** whether WebAssembly and WebGL2, which the viewer needs (n2, the decoders), run in WKWebView with Lockdown
Mode on. If WebGL2 is off, no page that paints with it can serve a reader in Lockdown Mode, whatever the route.

**It can be set on a simulator, for one web view** (*source*, WebKit `WebKit-7624.5.3.10.4`,
`UIProcess/API/Cocoa/WKWebpagePreferences.mm`): `setLockdownModeEnabled:` needs an entitlement only to turn it off,
"On iOS, the web browser entitlement is required to disable lockdown mode." (624), and a web view that sets nothing
takes the system's: "Leaving lockdownModeEnabled unset lets it fall through to lockdownModeEnabledBySystem()." (856).
So the app's own setting stands in for the system switch (*derived*: one policy, `setLockdownModeEnabled`, read by both;
what else the system switch changes outside WebKit is not read). The shell probe takes `--lockdown 1` and sets
`defaultWebpagePreferences.isLockdownModeEnabled`.

**Routes** on the iOS 26.5 runtime: I-app and I-net, each with and without Lockdown (`-lockdown`), and Safari
(system Lockdown off) as the control; three rounds, the five loads in a seeded order (seed 20261226 + round). **The
case** `engine`: `typeof WebAssembly`, a 34-byte module compiled, instantiated and its export run (42 expected);
`getContext("webgl2")` on a canvas and on an `OffscreenCanvas` (on the main thread: the product's is in a worker,
not run here); `typeof` of `WebTransport`, `VideoDecoder`, `indexedDB`.

**Predictions** (*theory*). Without Lockdown: every check present and the module returns 42 (as run 51690580765's
26.5 rows). With it: WebGL2 null on both canvases (`UnifiedWebPreferences.yaml`: `WebGLEnabled` has
"disableInLockdownMode: true"), and `WebTransport` absent (the same for `WebTransportEnabled`), `VideoDecoder`
absent (`WebCodecsVideoEnabled`), `indexedDB` absent (`IndexedDBAPIEnabled`); WebAssembly off (*theory*, from
Apple's description of Lockdown, not read in the source here). A WebGL2 context under Lockdown refutes the first; a
module that runs refutes the last.

**Items 11 and 13, not run in this protocol**, each for a reason found before building: item 13 needs WebView 120 to
123 on an x86_64 emulator, and the public Chromium snapshots for Android x86_64 (`AndroidDesktop_x64/`) start at
revision 1333730 (*measured*, the bucket's listing 2026-12-25), inside Chromium 129 (branch positions: 128 at 1331488,
129 at 1343869, chromiumdash); `Android_x64/` holds none. Item 11 needs the product's viewer and §13's step driver
inside the shell probe, a harness of its own; both go to the follow-up row named in the result.

**Amended 2026-12-25 01:45 UTC, before any counted run.** Run 51701988023 (`40623f45b`) is a setup run: the server did
not build on macOS, `error[E0599]: no method named `set_tcp_user_timeout` found for struct `SockRef<'_>``
(`server/src/transport/websocket.rs:100`, added after `safari-session.md`'s substitution was written). The job now also
drops that one call, the WebSocket listener's TCP_USER_TIMEOUT, which no arm here uses; nothing else changes.
Also before any counted run: `wt_server.py` names its ALPN line for what it is ("alpn chosen") and prints
"handshake completed" when the client's Finished is verified, so a refused certificate (an ALPN line, no completion)
is told from a refusal after TLS (a completion, then the client's SETTINGS or a close).

## Results 2 and 3: run 51702958574 (`1ac5d469f`), 2026-12-25

*Measured*, raw in [`probe/51702958574/`](probe/51702958574/) (rows, verdict lines, each server's log, the runtime's
versions). Fixture: a GitHub `macos-26` runner (arm64), Xcode 26.6, the iOS 26.5 runtime (23F77; `WebKit.framework`
8624.2.5.10.4, `Network.framework` 5812.122.1, Safari 26.5), device type iPhone 16; the four servers on the Mac at
`probe-host.test`, the run's CA in the simulator's keychain; `series-server` built at `1ac5d469f` with the two
substitutions above, a fixture of 32 frames of 1 MiB. Every load gave its row (27 of 27, 15 of 15); every cell agrees
in **3 of 3** rounds (the refusals differ only in their milliseconds). **The pin**: no tag `WebKit-7624.2.5.10.4` is
published; the quotes of §Protocol 2 re-read at the nearest, `WebKit-7624.2.5.10.5` (`7ec8e37dc577`), stand there
word for word at 209, 217, 251 and 256 (they were 211, 219, 253, 258 at the newer tag), and the entitlement line at
624; the "fall through to lockdownModeEnabledBySystem()" comment is the newer tag's only.

| arm | I-app (`probe://`) | I-net (https) | Safari | against the protocol |
| --- | --- | --- | --- | --- |
| `aioquic` | refused, `WebTransportError` source `session`, by hashes and by trust | the same | the same | P1 holds |
| `aioquic-sessions` | ready by hashes, **32 MiB exact**, `getStats` 11 keys | the same | the same | P3: ready, so -07's identifier is enough |
| `series-server` | refused, by hashes and by trust | ready by hashes, **32 frames exact** | the same as I-net | P4 holds for I-net and Safari, **refuted for I-app** |

**The client's SETTINGS** (P2), the same in each of the 27 connections the two aioquic servers logged but for one
reserved identifier of random value: `0x1`, `0x7`, `0x33` (H3_DATAGRAM) = 1, **`0xc671706a` = 1** (-07 to -12's
max-sessions), **`0x14e9cd29` = 1** (-13 and -14's), `0x2b61` = 8388608, `0x2b64` = 100, `0x2b65` = 100; no
`0x2b603742` (draft -02) and no `0x2c7cf000` (-15). So iOS 26.5's Network.framework speaks both -07 and -13/-14 and
accepts a server that sends -07's identifier.

**Why `aioquic` is refused** (*measured*, its log): TLS completed in each of the 18 connections ("handshake completed,
the client's Finished verified", 18 of 18), then the client reset its stream 0 with code 268 (0x10c,
H3_REQUEST_CANCELLED in RFC 9114) and closed the connection with 0x100 (H3_NO_ERROR); no request reached the server.
That is the drafts' "MUST NOT send a WebTransport request until it has received the setting" (*derived*: the setting
missing is the only difference from `aioquic-sessions`, which was ready 9 of 9). The first run's "QUIC and TLS complete"
now holds by the server's own completion line, for this run.

**"By hashes" on iOS** (*added 2026-12-25*): the run's CA was in the simulator's keychain in every arm here and in
run 51706396155, so a session ready on its hashes attempt may have been taken by trust; whether WKWebView takes
`serverCertificateHashes`, the question §Protocol left **not known**, is still not answered (*answered 2026-12-25*,
§Verdict 5: by the hash alone, with no CA trusted).

**Why `series-server` refuses I-app** (*measured*, its log, each of the 3 rounds): "session refused: origin not
allowed origin="probe://app" authority="probe-host.test:4433"". The product admits, with no `--allow-origin`, only a
page whose host is the host it dials (`server/src/transport/origin.rs`, `Origins::SameHost`); WebKit sends the app
scheme's origin, `probe://app`, as the CONNECT's `origin` (the aioquic log's requests, 3 of 3 I-app). A refusal the
page cannot read: `WebTransportError` with an empty message.

**Lockdown Mode** (§Protocol 3), every route, 3 of 3:

| route | WebAssembly | the module run | WebGL2, canvas and offscreen | `WebTransport`, `VideoDecoder`, `indexedDB` |
| --- | --- | --- | --- | --- |
| I-app, I-net, Safari | `object` | 42 | true, true | present |
| I-app-lockdown, I-net-lockdown | **`undefined`** | — | **false, false** | **all absent** |

Every prediction holds, WebAssembly's included (it was *theory*). With the web view's Lockdown on, the page has no
WebAssembly, no WebGL2, no WebTransport, no WebCodecs and no IndexedDB.

## Protocol 2, amended 2026-12-25 02:03 UTC, before its run: the app's origin listed

One arm added, the rest rerun as written (a replication): `series-server-listed`, the product's server started with
`--allow-origin probe://app --allow-origin https://probe-host.test:8443` (udp 4434), the operator's documented way to
admit a page not on the host it dials. **Predicted** (*theory*): ready and 32 frames exact from I-app, I-net and
Safari, the origin being the only cause; refuted by a refusal from I-app.

## Results, the listed origin and a replication: run 51706396155 (`7c4304892`), 2026-12-25

*Measured*, raw in [`probe/51706396155/`](probe/51706396155/); the fixture of run 51702958574 (the same runtime and
framework versions, `versions.txt`). 36 of 36 and 15 of 15 loads gave their row; every cell agrees in 3 of 3 rounds.

* `series-server-listed`: ready by hashes and **32 frames exact** from I-app, I-net and Safari. The prediction holds:
  the origin was the only cause of I-app's refusal.
* Every cell of run 51702958574 **replicated**: `aioquic` refused everywhere (TLS completed, the request cancelled),
  `aioquic-sessions` 32 MiB exact everywhere, `series-server` without the list refusing I-app only ("origin not
  allowed origin="probe://app"", 3 of 3) and carrying 32 frames to I-net and Safari; Lockdown's cells the same.

## Verdict 2 and 3, with their scope

* **n12 on iOS 26.5, answered**: WKWebView's own WebTransport carries a 32 MiB series exactly from our server, ~~by
  `serverCertificateHashes`,~~ on its hashes attempt with the run's CA trusted (*corrected 2026-12-25*: whether the hash
  was taken is not answered, §Results 2 and 3; *answered* the same day, §Verdict 5: it was), from an https page (I-net) and from the app's own scheme (I-app), as Safari does,
  **provided the server lists the app scheme's origin** (`--allow-origin probe://app`): by default it refuses that
  origin, and the page sees only a `WebTransportError` with an empty message. The first run's refusal was the
  stand-in's: aioquic 1.2.0 sends no max-sessions setting, and Network.framework waits for one (it accepts -07's,
  `0xc671706a`, which wtransport 0.7.2 sends; it sends -07's and -13's itself).
* **Lockdown Mode (§6 item 12), answered for the web view's own setting**: no WebAssembly, WebGL2, WebTransport,
  WebCodecs or IndexedDB in WKWebView's page, from either origin. The viewer as built cannot run for a reader in
  Lockdown Mode on any route that keeps the page (*derived*: it needs WebGL2 to paint, n2, and WebAssembly to decode).
  The system-wide switch is taken to act the same through the same policy (*derived* from the source above, not run:
  a simulator has no switch).
* **Scope**: one simulator runtime (iOS 26.5), one device type, loopback-like paths between the simulator and its Mac,
  32 frames asked one at a time, three rounds per cell; nothing about an iPhone's network, speed or memory, nor iOS 27
  (no runtime). The stall Safari for macOS shows after 7 or 23 frames (`safari-session.md`) did not appear within 32
  frames here; a longer series is not run. **Not run**: §6 items 11 and 13 (§Protocol 3's last paragraph), queued. (*Item 11 run 2026-12-25*: Verdict 4.)

## For the owner, in plain words (2026-12-25)

The question left open yesterday was whether an iPhone app's built-in browser can use our fast connection. It can.
Our test server had been missing one small "I support this" flag that iPhones wait for, so they hung up politely;
our real server sends that flag, and an iPhone app's page fetched a full 32-picture series from it, every byte right,
three times out of three, both when the page comes from our website and when it is packaged inside the app. There is
one catch, and it is a setting, not a code change: a page packaged inside an app introduces itself with the app's own
address, which our server turns away unless we list it at start-up. We also checked Lockdown Mode, Apple's
extra-security setting: with it on, the app's built-in browser switches off everything the viewer is built on, so the
viewer cannot work there at all; reaching those readers would take a fully native viewer. All of this is on Apple's
simulator, not a phone, and says nothing about speed.

## Protocol 4, §13's steps in WKWebView (§6 item 11): pre-registered 2026-12-25 02:40 UTC, by the session that runs it

*Decision*: whether WKWebView's view worker on the iOS 26.5 simulator holds about 15 s after a paint, as Safari on
GitHub's macOS runners does (`where-safari-holds-the-asks.md` §5, §13), from the app's own scheme (I-app) and from an
https page (I-net). §6 item 11's bound, unchanged from §13: **"all 7 steps after the restore paint, and the view
worker's longest silence from the first of them is under 2 s"**.

* **Passes**: in every `after-restore` round of I-app and I-net, the 7 steps sent after the restore (or, where no loss
  is shown within 45 s, after the first step's paint: there is then no restore) are painted, and the view worker's
  longest silence from the first of them is under 2 s; and in every `500ms` round its longest silence from the first
  step is under 2 s. Then item 11 passes on this simulator for that route; §11's bitmap hand-off is not owed for it here.
* **Fails**: a view-worker silence of 10 s or more after a step in any round of a route. Then that route holds as
  Safari on the runners do, and §13's rule (§11's hand-off owed on these runners) extends to it on this simulator.
* **Neither**: silences between 2 and 10 s, or rounds of one route that disagree: reported as they are, nothing decided.
* *Theory* prefers no outcome: §10 places the hold below the page on the runners, at a layer not identified; WKWebView
  and Safari share WebKit's GPU process, and on the simulator both run on the same runner's GPU, which this run does not read.

**The run**: workflow `wkwebview-paint-steps`, `lab/devices/features-probe/ios-paint-steps.sh`. The product's viewer
(`client/`, with `lab/redial-after-drop/beats.sh` applied: each worker's beats, §8) copied into the iOS shell probe's
page directory, one module added to its page, `paint-steps.js`, which runs `held_asks.py`'s arms `500ms` and
`after-restore` itself from `?steps=` (the same constants: 500 ms apart, 45 s to see the loss and a draw after it,
30 s watched, 60 s for the last frame) and posts the round's row, in `held_asks.py`'s shape, to `serve.py`. Routes:
I-app (`probe://app/client/viewer/index.html`), I-net (`https://probe-host.test:8443/…`, `serve.py`), and the
simulator's Safari as a control on the same page. 2 arms × 3 routes × 3 rounds, each round's six loads in an order
seeded 1224 + round (§13's seed), a fresh process each load (the app relaunched, Safari terminated). Read by `beat_summary.py` and
`held_summary.py`, as §13's run. The first run in which every load gives its row is counted; any before it is setup,
reported, not counted.

*Fixtures*: §13's series (80 copies of the contract's 16-bit grey frame), `series-server` built for macOS with
`--allow-origin probe://app --allow-origin https://probe-host.test:8443`, the transport with the leaf's hash and the
run's CA in the simulator's keychain; one iPhone 16 simulator, iOS 26.5, on a `macos-26` runner. *Differs from §13*:
no Content-Security-Policy and no cross-origin isolation on either route (the shell probe and `serve.py` send neither;
`server/dev-server.py` sends both); the dial by hash; a simulator, not Safari for macOS. *Limits*: behaviour only; the
simulator's paint is not an iPhone's GPU's, so a pass says nothing of a device (item 11's device check stands); one
runner, one device type, nothing on iOS 27.

## Item 13, an emulator image with WebView 120 to 123: searched 2026-12-25, ~~none~~ two (*corrected 2026-12-25*: the Android 15 preview images)

*Decides* whether the floor's two named costs, the slider not turned upright below 124 (C8) and the bar's place under
the system bars below 135 (C9), show on a real WebView 120 to 123 (`features-by-route.md` §6 item 13, n36). The plan
was to look for an image first and build the swipe-and-screenshot protocol only with one.

*Listing* (*measured*, 02:40 UTC): the Android SDK repository's `sys-img2-3.xml` for `default` (`sys-img/android/`),
`google_apis` and `google_apis_playstore`, every x86_64 package for API 33 to 35, plus a HEAD of `x86_64-<api>_r01`
to `_r20.zip` under each tag for revisions no longer listed but still served: 57 images, in
[`probe/old-webview/listing.txt`](probe/old-webview/listing.txt) and the `-ext` and `ps16k` packages of the XML.
*Corrected 2026-12-25* (its review, *measured* 03:15–03:45 UTC): the listing tried API levels only, not the preview
codenames, which no XML lists but the repository still serves: `google_apis` and `google_apis_playstore`
`x86_64-UpsideDownCake_r01` to `_r05` and `x86_64-VanillaIceCream_r01` to `_r05`, in
[`probe/old-webview/previews.txt`](probe/old-webview/previews.txt); ten more tags (`google_atd`, `aosp_atd`, the tablet and
desktop images), read by the same script, in [`probe/old-webview/review-versions.txt`](probe/old-webview/review-versions.txt).

*Versions* (*measured*, each image downloaded, its `system.img` cut by GPT and the super partition's metadata, the
WebView APK taken from the `product` partition without booting and read by `aapt dump badging`, build-tools r34;
`lab/devices/features-probe/image-webview.sh`; raw lines in [`probe/old-webview/versions.txt`](probe/old-webview/versions.txt)):

| API | images | `ro.build.date` | WebView `versionName` |
| --- | --- | --- | --- |
| 33 | `google_apis` r05 to r13, r15 to r17, `google_apis_playstore` r01, r05 to r07, r09 and ext5, `default` r01, r02 | 2022-06 to 2024-10 | 101.0.4951.61 / .74, 103.0.5060.71, 109.0.5414.123 |
| 34 | `google_apis` r06, r07, r09 to r14, `google_apis_playstore` r06, r07, r09 to r14 and ext8 to ext12, `default` r01 to r04 | 2023-07 to 2024-07 | 113.0.5672.119 / .136 |
| 35 | `google_apis` r06 to r09, ext15, ps16k r05, `google_apis_playstore` r06 to r09, ext14, ext15, ps16k r05, `default` r02 | 2024-06 to 2025-02 | 124.0.6367.219 |
| 15 preview (*added 2026-12-25*) | `google_apis` `VanillaIceCream_r01`, `_r02` | 2024-02-09, 2024-02-20 | **120.0.6099.193** |
| 15 preview (*added 2026-12-25*) | `google_apis` `VanillaIceCream_r03` | 2024-03-12 | **122.0.6225.0** |
| 15 preview (*added 2026-12-25*) | `google_apis` `VanillaIceCream_r04`, `_r05`, `google_apis_playstore` `_r05` | 2024-04-10, 2024-05-13 | 124.0.6355.0, 124.0.6367.82 |
| other tags 33 to 35 (*added 2026-12-25*) | `google_atd`, `aosp_atd`, `google_apis_tablet`, `aosp_tablet`, `google_playstore_tablet`, `android-desktop` | 2022 to 2024 | 101, 103, 113 or 124 |

~~**No image ships WebView 120 to 123**~~: API 34 stays on 113 through its last revision (built 2024-07), API 35 starts at
124~~. With Chromium's public x86_64 snapshots starting inside 129 (§Protocol 3's last paragraph), no emulator route
is left; the brief's part (2) was not built. **C8 stays *theory* until a device** with WebView 120 to 123.~~
(*Corrected 2026-12-25*: the released levels hold none, but the Android 15 preview images do: `VanillaIceCream_r01` and
`_r02` ship 120.0.6099.193, `_r03` 122.0.6225.0. An emulator route exists; §Protocol 6 runs the slider and the insets on
`_r01`. 120.0.6099.193 has a stable release's number and 122.0.6225.0 a development build's, *theory* from Chromium's
version scheme, not checked against a release list. A preview OS, not a released Android.)

*Scope and limits*: x86_64 images only (an arm64 image needs an arm64 host), API 33 to 35 only (*corrected
2026-12-25*: and the 13, 14 and 15 previews by codename), the tags `android` (`default`), `google_apis` and
`google_apis_playstore` (*added 2026-12-25*; ten other tags read by the review; Wear, TV, automotive and XR not read), the image's own WebView
(one updated later through the Play Store is not an image's and was not looked for); a version read from the APK's
manifest, not from a running page's user agent. Theory, not run: API 35's 124 sits below 135, so a stock API 35 image
is a real WebView for C9's half (the insets below 135) but not for C8's (the slider turns upright from 124).

## For the owner, in plain words (item 13)

We wanted to see, on a phone emulator, what our viewer's slice slider looks like on the oldest Android web engine we
still support (versions 120 to 123). We opened every Android emulator image Google still serves for Android 13, 14
and 15, 57 of them, and read which web engine each one carries. Android 14's images carry version 113 and Android
15's carry 124; ~~none carries 120 to 123, and Google's archive of test builds does not reach back that far either. So
this cannot be seen on an emulator: the claim that the slider lies flat on those versions stays a reading of the
documentation until someone checks it on a real phone with such a version.~~ *Corrected 2026-12-25*: we missed Google's
early test builds of Android 15 from February and March 2024, still downloadable under their code name: they carry
versions 120 and 122, so the slider can be checked on an emulator after all, and §Protocol 6 does it on the 120 one.
Nothing in the product changes.

## Protocol 5, `serverCertificateHashes` without trust (n12 by hashes): pre-registered 2026-12-25 03:25 UTC

*By the session that builds and runs it, before any counted run; its commit is cited in the result. Behaviour only.*

**Decides** whether a page on iOS 26.5 dials our server by `serverCertificateHashes` alone, the way the product dials a
pinned host (`client/transport/ts/session.ts`), which §Results 2 and 3 left unanswered (the run's CA was trusted in
every arm). Each outcome and what it leads to:

* **ready without the CA**, a wrong hash refused: the hash alone admits the session; an app on iOS can dial a host with
  a short-lived certificate of its own, no system-trusted certificate needed;
* **refused without the CA**, ready with it: WebKit or Network.framework asks for trust as well; an app on iOS needs a
  certificate the system trusts (or the app's own trust), and the product's pinned dial does not serve iOS;
* **a wrong hash ready** with the CA: the hash is not what decides; the session was taken by trust.

**Source** (read 2026-12-25, quoted verbatim): WebKit `Source/WebKit/NetworkProcess/webtransport/cocoa/
NetworkTransportSessionCocoa.mm` at `WebKit-7624.2.5.10.5` (`7ec8e37dc577`), the tag nearest the 26.5 runtime's
`WebKit.framework` 8624.2.5.10.4 (§Results 2 and 3; the run records it again). The TLS options set
"sec_protocol_options_set_verify_block(securityOptions.get(), makeBlockPtr([" (229), whose block calls
"didReceiveServerTrustChallenge(*connectionToWebProcess, url, hashes, pageID, clientOrigin, trust, completion);" (245);
there, "if (!hashes.isEmpty())" (127) "return completion(leafCertificateMatchesWebTransportHash(trust, hashes));" (128),
which hashes the leaf, "if (!hashMatches)" (101) returns false, and else checks only the validity, "if (validityPeriod <= 0
|| validityPeriod > twoWeeks)" (119). With no hash, the challenge goes to the app:
"protectedAuthenticationManager()->didReceiveAuthenticationChallenge(" (185), the web view's delegate. **Theory**: with a
hash, neither the keychain nor the app's delegate is asked; the hash and a validity of at most 14 days decide.

**Fixture.** The job of §Protocol 2 (a `macos-26` runner, the newest Xcode, the iOS 26.5 runtime, iPhone 16), one
server, `series-server-listed` (the product, udp 4434, 32 frames of 1 MiB, `--allow-origin` for `probe://app`,
`https://probe-host.test:8443` and `http://localhost:8080`), the leaf of `certs.sh` (P-256, 10 days). Two simulators
booted side by side from one runtime: **`bare`**, the CA never added; **`ca`**, the CA added as before (the control).
`trust-store.txt` lists each simulator's `TrustStore.sqlite3` rows (SHA-1) after boot and after the loads: `bare` must
show the CA absent, `ca` present (the check's own control); a `bare` showing it present voids the run.

**Routes**, each on both simulators: **I-app** (the app's own `probe://` page; its row reaches the Mac by the app's native
report if its POST fails); **I-net** (the https page, loaded on `bare` through the app's own trust of the bundled CA,
which the source above says a hashed dial does not consult); **Safari** from `http://localhost:8080`, a page that needs
no trust (*theory*: WebKit counts `localhost` as a secure context; the row records `isSecureContext`, and if it is false
the Safari cell is named not run). **Hashes**: the leaf's (`right`) and a SHA-256 of other bytes (`wrong`). **The
case** `series` with `fallback=0`: `TransportSession.connect` with the hash only, no attempt by trust; frames 0 to 31,
each SHA-256 compared. **Rounds** three; in each, the twelve simulator × route × hash loads in a seeded order (seed
20261227 + round).

**Predictions** (*theory*, the source above; each says what refutes it):

| | prediction | refuted by |
| --- | --- | --- |
| H1 | `bare`, `right`: ready and 32 frames exact, I-app, I-net and Safari | a refusal on any route |
| H2 | `ca`, `right`: the same (the control; §Results 2 and 3's cells) | a refusal |
| H3 | `wrong`, both simulators: refused, `WebTransportError`, no frame | a `ready` |

A load the tools fail (no row, a build fault, the trust store unreadable) is a setup fault, fixed and rerun, its rows
kept raw and counted for nothing.

**Amended 2026-12-25 04:05 UTC, before any counted run.** Run 51715508713 (`ec44bb58b`) is a setup run, raw in
[`probe/setup-51715508713/`](probe/setup-51715508713/), counted for nothing: the trust store was unreadable ("no such
column: sha1", both simulators), so `bare`'s keychain is not shown empty there. The reader now lists every table of each
`TrustStore.sqlite3` with its schema and counts the rows holding the CA's DER, SHA-1 or SHA-256 (raw or hex); `ca`
showing it present stays the check's own control. Also seen there, and kept as written: on `bare`, I-net's https page
does not load (`NSURLErrorDomain` -1202, "The certificate for this server is invalid", 6 of 6) although the app's own
evaluation of the bundled CA returns "ok"; so I-net on `bare` is **named not run** (the brief's rule for a page that
cannot load untrusted), its loads kept in the order and their native rows kept.

## Results 4: run 51711966549 (`87f72df21`), 2026-12-25 02:51–03:16 UTC

*Measured*, raw in [`probe/51711966549/`](probe/51711966549/) (`held.jsonl.gz`, the server's log; `beats.txt` and
`summary.txt` as §13's readers print them, `steps.txt` a line a round by `steps_table.py`). Xcode 26.6, iOS 26.5
(23F77), WebKit 8624.2.5.10.4, macOS 26.7.3 on the runner. 18 of 18 loads gave their row: counted, as pre-registered.

| route | rounds (`500ms`, `after-restore`) | loss shown | steps painted | view worker's longest silence from the steps | the last step's frame |
|---|---|---|---|---|---|
| I-app | 3, 3 | none of 6 | 7/7 in 4 rounds, 5/7 in 2 (orders 2, 6) | 0.11–0.18 s; 0.61 s (order 6), **1.87 s** (order 2, from the first of the seven) | 0.02–0.85 s after the last step |
| I-net | 3, 3 | none of 6 | 7/7 in all 6 | 0.11–0.15 s | 0.03–0.12 s after |
| Safari (control) | 3, 3 | none of 6 | 7/7 in all 6 | 0.12–0.18 s | 0.02–0.09 s after |

* **No hold of about 15 s on any route, 18 of 18 rounds**: no silence of the view worker reached 2 s, and no page
  showed a lost context, so `after-restore`'s seven steps followed the first step's paint after 45 s, with no restore.
* By the bound as pre-registered: **I-net passes**; **I-app is *Neither***: its rounds disagree, two of six leaving
  two steps' frames unshown (the view worker silent 1.87 s and 0.61 s, its slow calls `gl.getUniformLocation` of
  314–320 ms in order 6); **Fails on no route**. (*Corrected in place 2026-12-25*: this said both rounds' unshown
  steps were the next step's frame shown instead. That holds for order 2's two and for order 6's slice 6. Order 6's
  first key, at +0 ms on a picture shown at 454 ms from the store, moved nothing: seven keys moved six slices, `owed`
  `7 / 80` (*measured*, the row). The page had not yet registered its controls, which waited on the dial and the
  pairing (*derived*, `client/viewer/viewer.js`): a viewer defect on any browser, not a simulator time.) Safari on the simulator, the
  control, holds no more than WKWebView, unlike Safari for macOS on the same runner image (§13).
* **Found, a fixture flaw**: the server wrote asks only in each origin's first load (orders 0, 1, 4, and frame 8 of
  orders 3 and 5); every later load's frames came from the viewer's own store of coded frames (OPFS,
  `client/transport/cache.js`), kept between loads on the one simulator, where §13's WebDriver sessions began empty.
  So I-app's `after-restore` steps were never fed from the network, and both of I-app's short silences fell in loads
  fed from the store. The renderer string is "Apple GPU" on every route (WebKit's masked name: it does not tell the
  simulator's paint from software).

## Protocol 4, amended 2026-12-25 03:20 UTC, after run 51711966549 and before the next

One change, the rest as written: before each load the app and Safari are terminated and every `WebsiteData/Default`
and `WebsiteData/Origins` directory under the simulator's data is removed (`ios-paint-steps.sh`, logged in
`cleared.log`), so each load asks the server for every frame, as §13's rounds did. A round with no ask written
(`steps.txt`) is void. **Predicted** (*theory*, from Results 4): no hold of about 15 s on any route; whether I-app's
short silences and unshown steps recur when the frames come from the network is not predicted. Read as before; this
run is counted if every load gives its row, and its verdict joins Results 4's.

## Results 5: run 51716190582 (`1124b0f6c`), 2026-12-25 03:25–03:45 UTC, each origin's storage cleared

*Measured*, raw in [`probe/51716190582/`](probe/51716190582/) (as Results 4's, and `cleared.log`: each line removes the
`WebsiteData/Default` directory the previous load left, none before the first; *corrected in place 2026-12-25*, it
said each was removed before each load). That every round was network-fed is shown by the server's log: 18 sessions,
none with a hit. The same Xcode, runtime and WebKit as Results 4. 18 of 18 loads
gave their row and every round asked the server for each of its frames (7 or 8 asks written, 8 or 9 frames received
exact): counted, none void.

| route | loss shown | steps painted | view worker's longest silence from the steps | the last step's frame |
|---|---|---|---|---|
| I-app | none of 6 | 7/7 in all 6 | 0.12–0.45 s | 0.01–0.03 s after the last step |
| I-net | none of 6 | 7/7 in all 6 | 0.11–0.21 s | 0.01–0.02 s after |
| Safari (control) | none of 6 | 7/7 in 5, 6/7 in order 0 (the first step's ask written 0.52 s after it, the next step's frame shown instead) | 0.11–0.39 s | 0.01–0.05 s after |

**I-app passes and I-net passes**, every round; Fails on no route. Results 4's unshown steps on I-app did not recur
with the frames from the network.

## Verdict 4, with its scope

* **§6 item 11 on the iOS 26.5 simulator: passes, for I-app and I-net.** In 24 WKWebView rounds over two runs (and 12 of
  Safari), no view-worker silence reached 2 s (longest 1.87 s, once) and none came near the 15 s Safari for macOS shows on GitHub's runners;
  no page lost its WebGL2 context, so there was never a restore to repeat it. With every frame from the network (run
  51716190582) every step of every WKWebView round was painted, its last frame within 0.03 s of the step. §13's rule
  does not extend to WKWebView here: on this simulator §11's bitmap hand-off is not owed for the app.
* Safari on the same simulator behaves as WKWebView does, so the hold of §13 is Safari for macOS's on these runners,
  not WebKit's on every Apple platform (*derived*, from this control and §13, on one runner image).
* **Found, and what is done**: in Results 4 two of I-app's five loads fed from the viewer's store left two steps'
  frames unshown, with view-worker silences of 0.61 and 1.87 s, under the bound; not seen with network-fed frames,
  nor on I-net or Safari. Three of the four are a later step's frame shown instead: a simulator's times are not a
  phone's (the file's rules), so they are not chased here; item 11's device check (the owner's, §6) is where a pause a
  reader would notice would show. The fourth, order 6's first key, is the viewer ignoring a reader on a picture painted
  before its dial and pairing settle, on any browser: its fix registers the controls before those waits and keeps the
  reader's slice once they settle, in every preset, a change waiting for review (PR 862, into the release branch).
  (*Corrected in place 2026-12-25*: this bullet said nothing was to be done for all four, then that it was fixed in the
  viewer, before that change was reviewed or merged.)
* **Scope**: behaviour on one iPhone 16 simulator, iOS 26.5 (WebKit 8624.2.5.10.4), on `macos-26` runners; §13's
  80-frame grey series on the runner's own network; no Content-Security-Policy and no cross-origin isolation on either
  route; the dial by hash with the CA trusted. Nothing about an iPhone's GPU or its times: item 11's device cell stays
  *device*. Not run: iOS 27 (no runtime), Lockdown Mode (the viewer does not run there, Verdict 2 and 3).

## For the owner, in plain words (item 11, 2026-12-25)

On a Mac in the cloud, Safari freezes our viewer for about 15 seconds after a picture is drawn, and we wanted to know
whether an iPhone app's built-in browser does the same. On Apple's iPhone simulator it does not: we stepped through a
series 24 times in the app's built-in browser, from the app itself and from our website, and 12 times in the
simulator's own Safari for comparison, and every step showed its picture within a fraction of a second; the longest pause was under
two seconds, once. One press was ignored: the viewer did not yet listen to the keys when the picture came early from
its own store, a fault of ours on every browser, with a fix now waiting for review. The simulator's Safari did not freeze either, so the 15-second freeze looks like something about
Safari on those cloud Macs, not about iPhones. This says how the app behaves, not how fast a real iPhone is: the check
on a real phone that you already have planned (open the viewer, press the right arrow a few times) still decides it.

## Protocol 6, the slice slider and the insets on WebView 120 (§6 item 13): pre-registered 2026-12-25 ~~04:45~~ 04:15 UTC (*corrected 2026-12-25*: the header's time was mistyped; the commit `4ac2b29c1` is 04:15, the run's code `238c4b50a` 04:17), by the session that runs it

*Decision*: whether the floor's two named costs show on a real WebView below 124 and below 135
(`features-by-route.md` C8, C9, n36). If they show, the costs named in §In short stand as written, now *measured* on an
emulator; if the slider drags on 120, C8's cost is withdrawn; if the inset is read below 135, C9's is.

*Arms*, the product's viewer (A-net: `https://10.0.2.2:8443/client/viewer/index.html`, `serve.py`) in the app shell probe:

* `wv120`: the `google_apis` `x86_64-VanillaIceCream_r01` image (Android 15 preview, §Item 13), its own WebView
  (120.0.6099.193 by its APK; the provider's version read by `dumpsys webviewupdate` and the page's user agent first).
* `wv133`: a stock `google_apis` API 36 image, its own WebView (133.0.6943.137 in run 51687240464; read again).
* `wv162`: the same API 36 emulator with the Chromium snapshot 1779747's WebView made the provider (162.0.8232.0 in
  that run; read again). *Differs from the brief*: the brief's control is "a stock API 36 image's WebView (135 or
  later)"; the stock one is 133, which is a control for C8 (≥124) but not for C9 (<135), so the snapshot is the
  control above 135 and the stock one is kept as a third arm, below 135 on a released Android.

*Each load* (a fresh process, the app force-stopped): the page posts its state to `serve.py` at each change, read
every 250 ms (`slider-probe.js`: the slider's box, `value`, `max`, its computed `writing-mode`,
`env(safe-area-inset-bottom)` as a fixed element's height, the bar's box when shown, the last `pointerdown`'s place).
One tap at the screen's centre maps CSS px to the screen's (and shows the bar). Then, by `adb shell input swipe`, 600 ms each:

1. along the slider at its centre line, from 10 % to 90 % of its height: `v90`; then from 10 % to 30 %: `v30`;
2. on the picture at 40 % of its width, from 35 % to 55 % of the view's height: `vp`;
3. a second load in an edge-to-edge shell (the probe's `edge` extra: `setDecorFitsSystemWindows(false)`, the view not
   inset), one tap at the centre: the inset and the bar's bottom against the view's height.

A screenshot before 1, after 1, after 2 and after 3.

*Cells, each decided per arm, all three rounds agreeing* (else **neither**, reported as it is):

* **Slider drags along the series**: `|v90 − v30| ≥ 0.4 × max`. *Theory* (MDN: `writing-mode` turns a range upright
  from 124): fails on `wv120`, passes on `wv133` and `wv162`. Refuted by a pass on `wv120` or a fail on a control.
* **The picture steps the slices**: `|vp − v30| ≥ 5`. *Theory* (`touch.js`, 8 CSS px a slice): passes on all three.
* **The inset is read edge to edge**: the inset > 0 in the edge shell. *Theory* (`viewport-fit` in WebView from 135):
  0 on `wv120` and `wv133`, > 0 on `wv162`; with 0, the bar's bottom sits within 1 CSS px of the view's bottom, under the
  system's navigation (the screenshot shows whether it is). Refuted by > 0 below 135 or 0 on `wv162`.
* The screenshots after 1 are read for the slider's form (upright or horizontal); not a numbered cell.

*The run*: workflow `old-webview-slider` (`lab/devices/slider-probe/`), two emulators booted together on one
`ubuntu-24.04` runner (the preview and API 36); 3 rounds, each round's three arms in an order seeded 20261225 + round;
the provider set before each `wv133` or `wv162` load. The first run in which every load gives its rows is counted;
any before it is setup, reported, not counted. If the emulator refuses the preview image, the run stops with its log
and this section says so.

*Fixtures*: §Protocol 4's series (80 copies of the contract's 16-bit grey frame), `series-server` built for Linux with
`--allow-origin https://10.0.2.2:8443`, the dial by the leaf's hash, the page's TLS taken by
`--ignore-certificate-errors`; a Pixel 6 profile for both emulators. *Limits*: behaviour only (§Rules, *CI machines*);
**a preview OS, not a released Android**: every result here says so; one image for 120, none for 121 to 123
(122.0.6225.0 on `_r03` is not run); an emulator's touch is `input swipe`'s, not a finger's; swiftshader's paint, not a
phone's GPU.

## Results 6: run 51723279595 (`238c4b50a`), 2026-12-25 04:17–04:30 UTC; the protocol pushed at `4ac2b29c1` before it

The first run, counted (every load gave its rows; no setup run before it). The preview image booted from the hand-made AVD
(`probe/old-webview/51723279595/preview-config.ini`); the providers read before each load and the pages' user agents
agree: `wv120` Chrome/120.0.6099.193 (`ro.build.version.codename=VanillaIceCream`, SDK 34), `wv133` 133.0.6943.137 and
`wv162` 162.0.8232.0 (Android 16, SDK 36). *Measured*, all on emulators, 3 rounds each, the arms interleaved:

| arm | slider (CSS px) | value after 10→90 %, after 10→30 % (`max` 79) | slider | after the picture's swipe | picture | inset edge to edge | bar's bottom of the view | inset read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `wv120` | 27 × 827 | 14, 57 · 7, 56 · 14, 56 | **drags** (3/3) | 77, 76, 73 | steps (3/3) | 0 | 915 of 915 | **not read** (3/3) |
| `wv133` | 27 × 802 | 69, 21 · 71, 23 · 70, 23 | drags (3/3) | 41, 43, 43 | steps (3/3) | 0 | 915 of 915 | **not read** (3/3) |
| `wv162` | 27 × 802 | 68, 23 · 71, 8 · 68, 21 | drags (3/3) | 41, 28, 40 | steps (3/3) | 24 | 890.3 of 914 | read (3/3) |

The screenshots (a third of their size, `probe/old-webview/51723279595/*.png`): on every arm the slider is drawn
**upright** at the right edge (`*-2-slider.png`). On `wv120` its direction is **reversed**: slice 0 at the bottom, the
last at the top (the thumb near the top reads 58 / 80 on `wv120-1-2-slider.png`, 22 / 80 on `wv133-1-2-slider.png`; the
values above: a swipe ending at 90 % of the height gives 7 to 14 on 120 and 68 to 71 on 133 and 162). Edge to edge,
`wv120` and `wv133` draw the bar's buttons under the gesture handle, cut by the screen's bottom (`*-4-edge.png`);
`wv162` draws them 24 CSS px above it. Raw: `probe/old-webview/51723279595/loads.jsonl` (one line a load),
`rows.jsonl` (the page's states), `table.md`, `device.txt`, the image's sha256 and `source.properties`.

## Verdict 6, with its scope

* **The slider drags on 120** (the cell's *theory* refuted): on WebView 120.0.6099.193 the slice slider is drawn upright
  and a finger drags it along the series, but **from bottom to top**, the reverse of 124 and later, where slice 0 is
  at the top. MDN's "119–120: Only supported for select and button elements" does not hold for this build's range
  input; why is not known (*theory*, not checked: an older vertical-range path, drawn bottom to top as Chromium's
  `slider-vertical` appearance was). So C8's cost on 120 is a slider that runs the other way from the finger on the
  picture (down on the picture moves its thumb up), not one that cannot be dragged.
* **The picture steps the slices** on all three (as predicted).
* **The inset is not read below 135** (as predicted): 0 on 120 and on 133, and the bar sits under the system's
  navigation when the shell draws edge to edge; read (24 CSS px) on 162. C9 stands as written, now *measured*.
* *Scope*: behaviour on x86_64 emulators, one runner; **120 on an Android 15 preview, not a released Android** (the
  WebView is Chromium's own build, the same on a released OS by *theory*, not checked); 121 to 123 not run (122.0.6225.0
  on `_r03`, a development build, is the next to run if 121–123 matter); `input swipe`, not a finger; a Pixel 6 profile.

*Nothing is to be done in the product* (§Rules of this file, a problem found): the reversed direction costs a reader on
120 to 123 only the slider's sense, every slice still reached by it and by the picture; turning it would need a test of
the engine's version in the page, the kind of flag the 2026-12-23 rule rules out; the floor stays 120 with the cost named
in C8. Whether to accept it or raise the floor to 124 is the owner's (`features-by-route.md` C8).

## For the owner, in plain words (item 13, run)

We ran our viewer on an emulator carrying the old Android web engine 120, from an early Android 15 test build, next to
Android 16 with engines 133 and 162. The slice slider on the right works on 120: it stands upright and a finger can drag
it to any slice, but it runs upside down (the first slice at the bottom instead of the top), so it moves against the
finger on the picture. We had expected it to lie flat and not drag at all; that is better than we feared. The bottom bar
problem is real: in an app drawn to the screen's edge, engines 120 and 133 put our buttons under the phone's gesture bar,
while 162 leaves room. Nothing changes in the product; the question for you is whether an upside-down slider on phones
with an engine from early 2024 is acceptable, or whether the oldest supported engine should move to 124.

## Results of Protocol 5: run 51720677422 (`579c26062`), 2026-12-25 04:23–04:40 UTC

*Measured*, raw in [`probe/51720677422/`](probe/51720677422/) (rows, the app's native reports, the trust stores, the
server's log, the runtime's versions); the protocol at `890228dbf`, amended at `b42f8d288`, both pushed before the run.
Fixture: a GitHub `macos-26` runner (arm64), the iOS 26.5 runtime (`WebKit.framework` 8624.2.5.10.4, `Network.framework`
5812.122.1, Safari 8624.2.5.10.4: the versions of §Results 2 and 3, so the source quoted above stands at its tag), two
iPhone 16 simulators side by side, the product's server at `579c26062` with §Protocol 2's substitutions, 32 frames of
1 MiB, a P-256 leaf of 10 days.

**The trust stores** (`trust-store.txt`, after boot and again after the loads): `bare`'s `TrustStore.sqlite3` has
**0 rows** in `tsettings` (schema `sha256, subj, tset, data, uuid`), the run's CA absent; `ca`'s has 1 row, the CA's,
present. The check's control holds, so `bare` ran with no CA trusted.

**Every load answered**, 36 of 36: 30 with the page's row (I-app on `bare` by the app's native report only: its POST to
the https reporter fails there, as it should with no trust), and I-net on `bare` 6 of 6 `NSURLErrorDomain` -1202 before
the page ran (named not run, §Protocol 5 amended). Every cell agrees in **3 of 3** rounds:

| simulator | hash | I-app (`probe://app`) | I-net (https) | Safari (`http://localhost:8080`) | against the protocol |
| --- | --- | --- | --- | --- | --- |
| `bare` | right | ready, **32 frames exact** | not run (page not loaded) | ready, **32 frames exact** | H1 holds (I-net not run) |
| `ca` | right | ready, 32 frames exact | ready, 32 frames exact | ready, 32 frames exact | H2 holds |
| `bare`, `ca` | wrong | refused, `WebTransportError` source `session`, no frame | the same (`ca`) | the same | H3 holds |

Every page reported `isSecureContext` true, Safari's from `http://localhost` included; no attempt by trust was made
(`fallback=0`: no `byTrust` in any row). **The server's side** (its log, each event matched to its load by the job
log's times, since the log's own load markers were overwritten by the server's writes to the same file): 15 TLS
handshakes ended by the client's alert 46 ("the cryptographic handshake failed: error 46: TLS alert error",
certificate_unknown in RFC 8446), one for each `wrong` load, and 16 sessions that read all 32 frames, one for each
`right` load plus one: Safari's round-1 `bare` load opened twice (`simctl openurl` reported a failure, the script
retried, both pages ran), two rows of that token, both 32 frames exact.

## Verdict 5, with its scope

* **n12 by hashes on iOS 26.5, answered yes**: with no certificate trusted by the system, WKWebView's page from the
  app's own scheme and Safari's page dial our server by `serverCertificateHashes` alone and carry the 32 MiB series
  exactly; a wrong hash is refused at TLS whether the CA is trusted or not, so the hash, not trust, decides, as WebKit's
  source says (*measured* agrees with the *theory* above). The product's pinned dial (`session.ts`) needs no
  system-trusted certificate on iOS; the leaf must last at most 14 days (the source; not varied here).
* **Corrects** §Verdict 2 and 3's open clause: the sessions of runs 51702958574 and 51706396155 were taken by their
  hashes as their rows said; the trusted CA was not needed.
* **Scope**: one runtime (iOS 26.5), one device type, simulators on one Mac, one P-256 leaf of 10 days, three rounds per
  cell; I-net with no trust not run (its https page does not load in this shell without the CA, though the app's own
  evaluation of the bundled CA passes: a shell matter, not traced); nothing about an iPhone, its network, or iOS 27.

## For the owner, in plain words (Protocol 5)

Our viewer connects to a server by checking a fingerprint of the server's certificate, instead of needing a certificate
signed by an authority the phone already trusts. We had seen that work on Apple's simulator, but our test had also told
the simulator to trust our certificate, so we could not tell which of the two let the connection in. This time one
simulator trusted nothing of ours. The app's built-in page and Safari both connected by fingerprint alone and fetched a
whole 32-picture series, every byte right, three times out of three; a wrong fingerprint was turned away every time,
trusted or not. So on iOS 26.5 an app does not need a publicly trusted certificate for our fast connection, only a
short-lived one whose fingerprint the page knows. This is the simulator, not a phone, and says nothing about speed.
