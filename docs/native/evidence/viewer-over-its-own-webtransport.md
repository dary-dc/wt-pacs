# Does the shipped viewer run in a phone's web view over its own WebTransport, with nothing added?

*Protocol written 2026-12-23 by one session, before any counted run, and pushed first (its commit is cited in §Results).
Labels as in `CLAUDE.md`: **source** (quoted verbatim), **theory**, **derived**, **measured** (behaviour on a simulator or
an emulator only), **not found**.*

## The decision

The ways into an app ([`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md)
§4.1 f, on `claude/app-options`) name one way with no link, no native part and no frame door: the app is only a shell,
and the page dials the server itself, as it does in a browser. It is the way with the least new code, and no trial has
run it. This runs it: the viewer as `19b9465fa` (`claude/release-next`) has it, in the shells of
[`lab/viewer-shell`](../../../lab/viewer-shell/README.md), with the visits and passes of
[`viewer-without-socket.md`](viewer-without-socket.md).

| outcome, per web view | leads to |
| --- | --- |
| `WebTransport` exposed, the page dials it, every pass holds | the way stands on that web view: the app is a shell, the page is the product's |
| `WebTransport` exposed but the dial fails | the cause named (the origin, the certificate, the engine); the page is on its WebSocket fallback there |
| `WebTransport` absent | that is the result, with the engine's own words; the page runs on its WebSocket fallback, whose passes this also runs |
| a pass fails on either carrier | the cause named: ours is fixed (a fix row), the platform's is the way's cost |

## Theory, before any run

**Is `WebTransport` exposed?**

* **Android's WebView (Blink).** The interface: `Exposed=(Window,Worker), SecureContext` and its constructor
  `[CallWith=ScriptState, RaisesException, MeasureAs=WebTransport] constructor(USVString url, optional WebTransportOptions
  options = {});`, with `RuntimeEnabled` only on members (S1). WebView's own feature overrides (S2) and its features
  (S3) name no WebTransport feature; they name QUIC twice (`kCloseQuicSessionsOnPreFreeze` disabled
  "DISABLED_TEMPORARY", `kWebViewAddQuicHints` "Kill switch for Profile.addQuicHints"). *Theory:* exposed in WebView
  wherever the page is a secure context, as in Chrome; the 133 and 162 WebViews both.
* **WKWebView.** WebKit's interface: `EnabledBySetting=WebTransportEnabled, Exposed=(Window,Worker), SecureContext` (S4).
  The setting: `default: false` and `WebKit: WebKit::defaultWebTransportEnabled()` (S5), which returns `true` under
  `HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)` and, under `HAVE(WEBTRANSPORT)`, only if the Network framework's WebTransport
  functions load: "WebTransport implementations before the availability of all these functions were experimental and
  so incomplete that we shouldn't expose them to the web" (S6). `HAVE_WEBTRANSPORT` is defined for iOS from
  `__IPHONE_OS_VERSION_MIN_REQUIRED >= 260000`, `HAVE_WEBTRANSPORT_WITHOUT_SOFT_LINKING` from `>= 270000` (S7). Safari's
  notes: "Added support for WebTransport." in Safari 26.4 (S8), and no WebTransport line in 26.2's, 27's, 27.1's or
  27.2's (S8). *Theory* (trunk, not the shipped tags): absent on iOS 26.0–26.3, present on 26.4 and up and on 27. That
  the shipped WKWebView follows Safari's setting is theory: Safari and the web view share WebKit, and the setting has no
  per-app value (S5).

**On which origin may the page dial?**

* **Secure context.** Android's page is `http://127.0.0.1:47200` (the shell's server), loopback, so potentially
  trustworthy. iOS's is `viewer://app/`; WebKit counts a scheme the app handles as potentially trustworthy:
  `if (LegacySchemeRegistry::schemeIsHandledBySchemeHandler(protocol)) return true;` (S9). *Theory:* both secure.
* **The server's door.** The server admits a page whose host is the host dialled, else only `--allow-origin` values
  (`server/src/transport/origin.rs`; `docs/WIRE.md` §Which pages may dial). Neither page's host is the server's
  (`10.0.2.2` on Android, `127.0.0.1` on iOS against `app`), so the server is started with `--allow-origin` naming each
  page's origin, `http://127.0.0.1:47200` and `viewer://app`. A deployment's app shell needs the same: *derived*. Whether
  WebKit sends `viewer://app` or `null` as the `Origin` is **not found**; the server's log says.
* **The certificate.** The transport file pins the certificate by hash, as the dev host's does (`docs/WIRE.md`: "the hash
  a browser pins through `serverCertificateHashes`"). WebKit passes the hashes to its trust check
  (`hashes = std::exchange(options.serverCertificateHashes, { })`, S10); Blink checks them as in Chrome. *Theory.* The
  WebSocket has no pin: "the browser's trust store" (`docs/WIRE.md` §The WebSocket mapping), so each shell's system
  trusts a test root (§The fixture).

**What the page does at a switch** (Android; the simulator has no switch). The page's WebTransport session does not
move: Chromium's WebTransport client has no migration code (`ways-into-an-app.md` O7, *derived* there). The session
ends with the old network, the downloader re-dials on the new one, as in the browser (`docs/transport/evidence/
websocket-fallback.md` §Built: "a lab network-change re-dial and a closed session do not move it" to the WebSocket).
*Theory.*

**The WebSocket fallback.** The shipped `ts` client falls back to the WebSocket when a dial never reaches the server,
`WebTransport` absent included (`websocket-fallback.md` §Built: "or no `WebTransport` (`session.ts` marks the error
`unreached`)"). So a web view without `WebTransport` still shows the series, on TCP.

## Predictions (theory)

| web view | `WebTransport` | arm *wt* | arm *fallback* | refuted by |
| --- | --- | --- | --- | --- |
| Android WebView 133 (stock), 162 (snapshot) | exposed | every pass on WebTransport | every pass on the WebSocket | `typeof WebTransport` not `function`, or a *wt* visit carried on the WebSocket |
| iOS 26.x below 26.4 | absent | every pass, on the WebSocket (the fallback) | the same | `WebTransport` a function there |
| iOS 26.4 and up, iOS 27 | exposed | every pass on WebTransport | every pass on the WebSocket | `WebTransport` absent, or the dial refused (the cause named) |
| across a change (Android, each arm) | — | the session ends, the page re-dials, both asked slices painted | the same over TCP | an asked slice not painted in 20 s |

## The fixture and the arms

* **The product.** `series-server` and the page's files (`client`, `lab/viewer`, `lab/frame-clock`) from `19b9465fa`,
  built in the job; the shells and the harness from this branch. `series-server --websocket` on port 4433 (QUIC and TCP),
  `--allow-origin` as above. The page from the shell, as in [`viewer-in-app-shell.md`](viewer-in-app-shell.md): iOS's
  scheme `viewer://app/`, Android's server in the app on `127.0.0.1:47200` (that page's setup run 5: the page cannot start
  from `shouldInterceptRequest`). The transport file the dev host's: `wt_url`, `cert_sha256`, `ws_url`, client `ts`.
* **Nothing added** in the *own* link: no document-start script, no port, no carrier, no cross-origin allowlist on
  Android; the headers are `server/dev-server.py`'s with the server's host in `connect-src`. The page asks for no
  isolation at `19b9465fa` (PR 665).
* **The certificate.** A test root and a leaf it signs (ECDSA P-256, two days, `localhost`, `127.0.0.1`, `10.0.2.2`). The
  root is trusted by the simulator (`simctl keychain add-root-cert`) and by the Android app's network security
  configuration (debug build). The page pins the leaf's hash for WebTransport; the WebSocket relies on the root.
* **Arm *wt*.** The page as served: it dials WebTransport at `https://HOST:4433/`.
* **Arm *fallback*.** The same page with the lab's `?wt=https://HOST:4434/&hash=…`: no QUIC listens on UDP 4434, a TCP
  forwarder on 4434 reaches the server's 4433, so the dial never reaches the server and the page's own fallback carries
  it, as `client/viewer/fallback-check.mjs`'s "UDP swallowed" case does in Chromium.
* **Order.** Each round runs both arms, each from a cleared app (`pm clear`; iOS a fresh install), in the order
  `random.Random(20261223)` shuffles per round (`fallback`, `wt` for rounds 1 to 3). 3 rounds.
* **Systems.** One x86_64 Android 16 emulator (`android-36` `google_apis`) with its own WebView (stock) and the Chromium
  snapshot's (162), as `viewer-without-socket.md`; the iPhone 16 simulator on every iOS 26 and iOS 27 runtime the
  runner holds (named in the result; if one is missing, that is said). *Amended after the first setup run, before any
  counted run:* the `macos-26` runner holds iOS 26.2, 26.4 and 26.5 under Xcode 26.6 and no iOS 27; all three are run, so
  the prediction for below 26.4 is tested too.

## The visits and the passes

[`viewer-in-app-shell.md`](viewer-in-app-shell.md) §The visits and the passes, unchanged, per arm: first frame; the fill
painted = decoded (Android's read-backs at a worst |Δ| ≤ 1, as `viewer-without-socket.md`); jump; scroll; a second
visit from the cache; back from the background. On Android, the change visit of `viewer-without-socket.md`: after the
first frame Wi-Fi off (cellular the default within 30 s), slice 20 asked and painted within 20 s; Wi-Fi on, slice 40
the same.

**Read beside each visit:** the shell's `typeof WebTransport`, `isSecureContext`, the user agent; **the carrier** of each
visit from the host's packets on the server's ports (`lab/viewer-shell/carriers.py`: each connection opened in the
visit's window, QUIC or TCP, and whether the server sent it 64 KiB or more, *carried*); the server's `origin not
allowed` lines. *Amended after the first setup run:* the server's log was to say the carrier, but it logs a session only
at its end, often after the visit's window, so the packets say it instead.

## Limits, stated before the runs

Behaviour only: no time from a simulator, an emulator or a CI runner is a phone's or quoted as one. The simulator shares
the Mac's network: no switch is emulated on iOS, and its WebKit is the runtime's, which may differ from a device's of the
same version (*theory*). The emulated switch is two networks behind one host's NAT, not a carrier's. One series
(`dbts_a1`, 56 frames of 1142 × 1785, 12-bit HTJ2K), one window, a few seconds in the background; no locked screen, no low
memory. The test root is trusted by the system: a deployment's real certificate is, which the dev host's pin stands in
for. The page is served by the shell, not a deployment's host.

## Sources (fetched 2026-12-23 UTC; trunk, no tag pinned: a later read may differ)

* S1 https://chromium.googlesource.com/chromium/src/+/HEAD/third_party/blink/renderer/modules/webtransport/web_transport.idl
* S2 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/browser/aw_field_trials.cc
* S3 https://chromium.googlesource.com/chromium/src/+/HEAD/android_webview/common/aw_features.cc
* S4 https://github.com/WebKit/WebKit/blob/main/Source/WebCore/Modules/webtransport/WebTransport.idl
* S5 https://github.com/WebKit/WebKit/blob/main/Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml (`WebTransportEnabled`)
* S6 https://github.com/WebKit/WebKit/blob/main/Source/WebKit/Shared/WebPreferencesDefaultValues.cpp (`defaultWebTransportEnabled`)
* S7 https://github.com/WebKit/WebKit/blob/main/Source/WTF/wtf/PlatformHave.h
* S8 https://developer.apple.com/documentation/safari-release-notes/safari-26_4-release-notes (and 26_2, 27, 27_1, 27_2), read as their JSON
* S9 https://github.com/WebKit/WebKit/blob/main/Source/WebCore/page/SecurityOrigin.cpp (`shouldTreatAsPotentiallyTrustworthy`)
* S10 https://github.com/WebKit/WebKit/blob/main/Source/WebKit/NetworkProcess/webtransport/cocoa/NetworkTransportSessionCocoa.mm

## Setup runs (before the counted run)

Setup runs fix the harness, never the passes or the rules; one round each, rows under the folder named by the commit.

* **`57fe4e681`** (run 51339700005; [rows](viewer-over-its-own-webtransport/setup-57fe4e681/)). Every check visit (first
  and again) stopped before its first frame on every web view: `uncaught: ReferenceError: Can't find variable:
  SharedArrayBuffer` (WKWebView), `SharedArrayBuffer is not defined` (both WebViews). The cause is the lab's check, not
  the viewer: its pixel watch (`lab/viewer/hooks.js`, `carriesPixels`) tests `v instanceof SharedArrayBuffer`, and a page
  that is not cross-origin isolated has no such global in these engines. The return and change visits, which do not
  load the check, painted every asked frame. *Fixed for the counted run:* that one test guarded
  (`globalThis.SharedArrayBuffer && …`) in the job's copy of `19b9465fa`, the viewer untouched. The same guard is already
  `187b1cbd7` on `claude/viewer-in-app-shell`, PR 716 (open, into `claude/release-v0`), so the release gets it there. The same run showed WebKit's WebTransport opening a TCP connection beside its QUIC one, which the
  server's WebSocket refuses at TLS (`peer doesn't support any known protocol`): its `configureTCP` is
  `NW_PARAMETERS_DEFAULT_CONFIGURATION` unless `requireUnreliable` (S10), so it tries HTTP/2 too (*theory* from source).
  Counting TCP dials alone would have named that a WebSocket; `carriers.py` now counts what each connection carried.

* **`095b4b30b`** (run 51343643405; [rows](viewer-over-its-own-webtransport/setup-095b4b30b/)). Every pass held on every
  web view in both arms, one round; nothing changed after it but the shell's README.

## Results

*The owner, 2026-12-23 13:45, on the row that asked for this page:* "the page's own WebTransport cannot move, so this way
adds nothing to the goal. The row ends with what its setup runs showed; no counted run, no review." The session running
it did not re-read its brief before the counted run below, which started at 14:26 UTC, after that word. The run is kept
as measured, since it is pushed and agrees with setup run 2; it decides nothing for the goal, and nothing below asks for
more of this way.

**Run 51355742467 at `22c0f68b4`**, 2026-12-23, 3 rounds, the protocol as pushed at `67340eb0b` and amended (the
runtimes, the carrier's reading) before any counted run. Rows, the server's output, each connection and the tables:
[`viewer-over-its-own-webtransport/run-51355742467-22c0f68b4/`](viewer-over-its-own-webtransport/run-51355742467-22c0f68b4/tables.md).
*Measured*, behaviour only. Fixtures: the Android 16 emulator (`sdk_gphone64_x86_64`, API 36) with WebView 133.0.6943.137
(stock) and 162.0.8232.0 (the snapshot); the iPhone 16 simulator on iOS 26.2, 26.4 (26.4.1) and 26.5 under Xcode 26.6 on
`macos-26`, which held no iOS 27 runtime: **iOS 27 not run**.

**`WebTransport` in each web view** (the shell's read, 6 check visits each):

| web view | `typeof WebTransport` | `isSecureContext` | prediction |
| --- | --- | --- | --- |
| Android WebView 133, 162 | `function` | `true` | held |
| WKWebView, iOS 26.2 | `undefined` | `true` | held: absent below 26.4 |
| WKWebView, iOS 26.4, 26.5 | `function` | `true` | held |

**The passes:** every pass held in every visit, both arms, every web view: first frame, fill painted = decoded, jump,
scroll, second visit from the cache, back from the background with a frame asked, each 3 of 3; across a network
change (Android) 3 of 3 per arm per WebView. No `origin not allowed` line on either server: the pages were admitted under
`--allow-origin` (whether WebKit sent `viewer://app` or no `Origin` at all, the log does not say).

**The carrier** (connections opened in each visit's window, and those the server sent 64 KiB or more; `tables.md`):

* **Arm *wt*.** Android: every fill started on QUIC (3 of 3 per WebView). In **4 of 6** first visits (stock 1, snapshot
  3) a WebSocket connection then carried the rest of the fill, 3.3 to 30 MB of it: the server's QUIC sessions for those
  fills lost 30 % to 57 % of their packets (`lost=` against `sent=` in the `session path` lines), and, *derived* from the
  counts, the page's stall watch moved it to the WebSocket, as its rule says ("A session proved silent … re-dials over the WebSocket for
  the rest of the page", `websocket-fallback.md` §Built). The loss is the emulator's user-mode network, not the web view's:
  the same server on the Mac lost 0 packets to WKWebView in every session. iOS 26.4 and 26.5: every fill on QUIC (6 of
  6); each WebTransport dial also opened one TCP connection that carried 157 bytes, WebKit's WebTransport over HTTP/2
  refused at TLS (`peer doesn't support any known protocol`, 49 lines), as setup run 1 found. iOS 26.2: every fill on
  the WebSocket, direct (no `WebTransport`, the page's fallback). Back from the background: 4 of 6 iOS 26.4/26.5 returns
  kept their session, one re-dialled QUIC (26.4), and **one moved to the WebSocket** (26.5, round 1: 1.0 MB over TCP after
  the return); the asked frame painted in each.
* **Arm *fallback*.** Every visit on every web view was carried by the WebSocket through the forwarder; the QUIC dials to
  the unanswered port were 2 per first visit where `WebTransport` exists and none on iOS 26.2.
* **Across a change** (Android, *wt*): two QUIC connections per visit, the first and one re-dial after Wi-Fi went, the
  asked slices painted (3 of 3 per WebView); *fallback*: two WebSocket connections per visit, the same.

**Verdict, with its scope.** The shipped viewer runs, with nothing added to the page, in Android's WebView (133, 162) and
in WKWebView from iOS 26.4 over its own WebTransport, and on iOS 26.2 over its own WebSocket fallback, every pass
holding on a simulator and an emulator; at an emulated switch the page re-dials and paints the asked frames. What it
needs of the app: serving the page from a secure origin (the app's scheme on iOS, a loopback server on Android) and the
server admitting that origin (`--allow-origin`). Not shown: a phone, a carrier's network, iOS 27, the time of anything,
a real certificate in place of the test root.

**Problems found, and their action.** (1) The lab check's `SharedArrayBuffer` test: already guarded in PR 716 (setup run 1).
(2) The Android emulator's QUIC loss moving fills to the WebSocket: the emulator's network, nothing to do in the product;
a phone run says whether a phone loses so. (3) A return from the background moving the page to the WebSocket for the
rest of the page (iOS 26.5, 1 of 6, in the counted run): whether a session found silent after the page was hidden
should re-dial WebTransport first concerns any hidden page, a browser tab included; no row is queued for it, since the
owner ended this way before the run that found it (§For the owner).

## For the owner, in plain words

We put the shipped viewer, unchanged, inside the smallest iPhone and Android apps, where the page talks to our server
itself as it does in a browser: no extra part in the app. It worked everywhere we could test it. Android's built-in
browser engine (two versions) and Apple's from iOS 26.4 use our fast connection (WebTransport); iOS 26.2 does not have it,
and the viewer switched by itself to its slower backup connection (WebSocket) and still showed every picture correctly.
On Android we also switched the emulated phone from Wi-Fi to mobile data: the viewer reconnected and showed what was
asked. Two things to know: the app must serve the page from its own address and our server must be told to accept that
address; and the viewer sometimes falls back to the backup connection when the fast one goes quiet (on the emulator
because its network drops many packets; once on iPhone after the app came back from the background), and then stays on
it for the rest of the session. These are simulators and emulators, not phones, and iOS 27 was not available to test.
You had already set this way aside (its fast connection cannot follow the phone from Wi-Fi to mobile data without
reconnecting); the full run above was made by mistake after that, and is kept only as a record. **Owner's choice:**
whether a page coming back from the background, in an app or a browser tab, should try the fast connection again before
settling on the backup for the rest of the session: a row for it if you want it.
