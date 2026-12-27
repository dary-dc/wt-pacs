# Our page and our transport inside a Capacitor app: what Capacitor is around them, and does it carry route A?

*A packing of route A: our page whole in the system's web view, Capacitor around it. No part of our page is run by
Capacitor itself ([`which-toolkits-run-our-page.md`](https://github.com/dary-dc/wt-pacs/blob/claude/which-toolkits-run-our-page/docs/app/evidence/which-toolkits-run-our-page.md)
puts it among the packers).* Theory pushed 2026-12-26 by one session before the build and before any counted run; the
trial's results are added below it as they land. Labels as in [`../README.md`](../README.md): **source** (quoted from
the page named), **read** (code read at a version), **measured** (a run, its fixture named), **derived**, **theory**.
An emulator or a simulator shows behaviour and order only: no time from one is a phone's.

## The decision

Route A ([`../README.md`](../README.md) §A) keeps the release's page whole in the system's web view and moves only the
network into our Rust, in the app's own process. Its plain form is a Kotlin app and a Swift app
([`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-android/docs/app/evidence/page-whole-android.md),
[`page-whole-iphone.md`](https://github.com/dary-dc/wt-pacs/blob/claude/page-whole-iphone/docs/app/evidence/page-whole-iphone.md)).
Capacitor is made for exactly this shape, a web app packed for phones, and serves the page itself. This page asks
whether A can be built on Capacitor's own way of serving the page, and what Capacitor adds or takes away.

| outcome | leads to |
| --- | --- |
| the page served by Capacitor does every visit the plain shell does, frames exact, the QUIC client in the app's process | Capacitor is *viable* for A as designed; choosing it rests on §5 |
| it does on one system only; on the other the page only runs from a page server of ours | *viable if* our own link is kept on that system; Capacitor's server's obstacle named |
| it does not | the step that failed, and whether Capacitor or our code is the cause |

## 1. What Capacitor is, in plain words

Capacitor 9.2.1 (`@capacitor/core`, `cli`, `android`, `ios`, published 2026-12-22; *read*, the npm archives):

* **An ordinary native app holding one web view.** On Android an `Activity`, `BridgeActivity`, makes a `Bridge` that
  owns a `WebView`; on iOS a `UIViewController`, `CAPBridgeViewController`, owns a `WKWebView`; the new iOS template puts
  it in a SwiftUI `WindowGroup` (`CapacitorView.swift`: `CAPBridgeViewController()`). Native code is Java or Kotlin, and
  Swift; the page is the app's `webDir`, copied into the app at build time (`npx cap copy`).
* **Its local server.** Capacitor answers the page's requests itself, from the app's files: on Android in
  `WebViewClient.shouldInterceptRequest` (`BridgeWebViewClient`: `return bridge.getLocalServer().shouldInterceptRequest(request)`),
  at `https://localhost` by default; on iOS in a `WKURLSchemeHandler` (`WebViewAssetHandler`), at
  `capacitor://localhost`. *Source*, the CLI's config types: `androidScheme` "@default https", and "Custom schemes on
  Android are unable to change the URL path as of Webview 117"; `iosScheme` "@default capacitor", "Can't be set to
  schemes that the WKWebView already handles, such as http or https".
* **Its plugin bridge** carries JSON only. *Read*: the page's side posts `win.androidBridge.postMessage(JSON.stringify(data))`
  on Android and `win.webkit.messageHandlers.bridge.postMessage(data)` on iOS (`native-bridge.js`); Android's native
  side takes `postMessage(String jsonStr)` (`MessageHandler.java`); iOS's values are `String`, `Bool`, numbers, `NSNull`,
  `Array`, `Date` and string-keyed dictionaries (`JSTypes.swift`), no `Data`. Bytes cross only as text (base64), on the
  web view's message path. The plugin bridge is therefore no link for frames; route A does not use it.
* **Threads.** *Read*: `shouldInterceptRequest` runs off the UI thread (Android's own documentation, quoted in
  [`../README.md`](../README.md) §A); iOS's scheme answers arrive on the main thread (`WKURLSchemeHandler`, as in the
  plain shell). Capacitor adds no thread of its own on the frame's way.

**Theory**, the processes once our page is in: the same as the plain shell's. The app's process holds Capacitor's Java
or Swift, our relay and its QUIC socket; the page runs in Android's WebView renderer or iOS's WebKit web content
process.

```
 app process ─ main thread: Capacitor's bridge, the web view's calls, (iOS) the page's files answered
             ├ (Android) the WebView's I/O thread: the page's files answered by Capacitor's local server
             └ our relay's threads: QUIC to the server, a loopback WebSocket to the page
 web view's processes ─ our page whole: its asks, decoders, paint (as in the plain shell)
```

## 2. Which web view, and how much of it our code reaches

The system's: Android's `WebView`, iOS's `WKWebView`, both made by Capacitor; our code reaches each wholly, from a
subclass. *Read*, Capacitor 9.2.1:

| what A needs | Android | iOS |
| --- | --- | --- |
| the web view itself | `bridge.getWebView()` | `CAPBridgeViewController.webView` |
| a file of the launch's own (the transport file naming the relay and its key) | a `BridgeWebViewClient` subclass answering that path, every other to `super` (`bridge.setWebViewClient`) | an `open func router() -> Router`; the asset handler serves `router.route(for: url.path)` as a file path |
| a path without an extension (the page's `/series/metadata`) | Capacitor answers `index.html` for it in its "html5mode", the default (`WebViewLocalServer`: `!request.getUrl().getLastPathSegment().contains(".") && html5mode`) | `CapacitorRouter`: "If there's no path extension it also means the path is empty or a SPA route", `index.html` |
| the page's own headers (CSP, isolation) | none sent; Capacitor's default headers only | `Content-Type` and `Cache-Control: no-cache` only |
| our own scheme handler beside Capacitor's | — | the configuration is Capacitor's (`webViewConfiguration(for:)`), a second scheme can be added; not needed |

So the two paths the page asks that are not plain files, the transport file and the metadata, are answered by the
shell; every other file is Capacitor's. The page's origin is then **`https://localhost`** on Android and
**`capacitor://localhost`** on iOS. Neither page is cross-origin isolated (no headers), which the product does not
need: "Cross-origin isolation is the lab's" (`client/README.md`); the plain iOS shell is not isolated either.

**What the server's allowed origins say of it** (`docs/WIRE.md` §Which pages may dial, *derived*): in route A the
server never sees the page. The relay dials raw QUIC and sends no `Origin`, the row "absent: not a browser ... admitted".
The page's WebSocket goes to the relay, which checks the launch's key and no origin (`lab/loopback-relay` `lib.rs`:
"The page's upgrade must carry `key=<key>` in its query; anything else is refused with 403"). A Capacitor page that
dialled the server itself (route 0) would send `Origin: https://localhost`, or on iOS the custom scheme's origin, which
is neither "a page on the host the session dialled" nor listed: **403 unless the server is started with
`--allow-origin https://localhost`** (*derived* from the table; the iOS scheme's serialized origin not checked).

**The risk on Android**, from our own runs: this page's decoders did not start when the plain shell served it through
`shouldInterceptRequest` at `https://appassets.androidplatform.net/` (WebViews 133 and 162,
[`viewer-in-app-shell.md`](../../native/evidence/viewer-in-app-shell.md) setup run 5: "decoder k crashed: undefined";
*derived* there: the decoder is a worker started inside the downloader's worker, and its module imports bypass the
app's interception). Capacitor serves by the same call. **Prediction: on Android, Capacitor's own server fails the
same way** (*theory* from that run, whose cause is derived, not shown); the trial's second Capacitor arm then shows
whether the plain shell's loopback page server inside Capacitor is the way round it.

## 3. Our Rust: built in and started

The relay library is `lab/loopback-relay` of the plain shells (at `claude/page-whole-iphone` `956fa267d`), unchanged:
on Android a `cdylib` with JNI entries named for `net.wtpacs.pagewhole.Relay`, on iOS a `staticlib` with C entries
(`relay.h`). Capacitor's way to native code is a plugin, called from the page by JSON; our page calls none, and the
relay must start before the page asks its transport file. **The simplest is the native side, as the plain shells do**:
on Android the `BridgeActivity` subclass starts the relay before `super.onCreate` makes the bridge, and the
default-network callback tells it of a change; on iOS the `CAPBridgeViewController` subclass waits for the path
monitor's first path, starts the relay, writes the transport file the router names, then lets Capacitor load. No
plugin, nothing through the bridge.

## 4. The links of §A that Capacitor leaves open

The frame's way is the plain shell's: socket → relay (app process) → loopback WebSocket → the page's worker. Capacitor
is not on it (*theory*). The page from Capacitor's origin opens `ws://127.0.0.1`: on Android an `https://` page reaching
the loopback is "from the app's loopback or asset origin (*measured*)" in §A's table; on iOS "from the app's scheme
only" (*measured*, simulator), and `capacitor://` is an app scheme. Capacitor's server streams no file: it reads a file
whole and answers it once (*read*, `WebViewAssetHandler.swift`: `data = try Data(contentsOf: fileUrl)`), which is what
the page's files are; the frames never pass through it. Every other link of §A's table stays as open as in the plain
shell, because the web view is the same and reachable.

## 5. What Capacitor gives and costs against the plain Swift and Kotlin shell

*Theory* unless marked.

* **Gives**: the page served from the app's files with no socket of ours on Android (the plain shell's page server on
  `127.0.0.1:47200` and its cookie are gone, so no other app can knock at it); Capacitor's plugins (files, sharing,
  notifications, sign-in) callable from the page by JSON if the product wants them; its tooling (`npx cap sync`, live
  reload) and the same project layout on both systems.
* **Costs**: its Java and Swift in the app (no engine, no runtime of its own: the web view is the system's); the page
  served without our CSP or isolation headers unless the shell adds them; on Android the interception risk of §2; the
  extensionless paths it answers with `index.html`, which the shell must take over; its JavaScript bridge injected
  into every page of the app's origin (`WebViewCompat.addDocumentStartJavaScript` on Android, *read* `Bridge.java`);
  its release pace, and the shell's subclasses kept in step with `open` methods it may change.
* **The same**: the page, its decoders, paint and gestures, the relay, the network's notice, the background's limits.

## 6. The simplest A in Capacitor, piece by piece (what the trial builds, `lab/shells/capacitor`)

* **The project**: `package.json` pinning Capacitor 9.2.1, `capacitor.config.json` (`appId`, `webDir`), a one-line
  `www/index.html` for Capacitor's own start; the native projects from Capacitor's templates (`npx cap add`) in CI.
* **Android, Kotlin** (`MainActivity.kt`): a `BridgeActivity` that starts the relay with the default network's handle
  before the bridge is made, answers `/wt/dev-transport.json` (the launch's port and key) and `/series/metadata` in a
  `BridgeWebViewClient` subclass, and loads the page at `https://localhost`; the plain shell's `Relay` and lab driver
  `Lab` used as they are. Arm **capacitor-loopback** of the same app (an intent extra) serves the page instead from
  the plain shell's `AssetServer` on `127.0.0.1:47200` with its cookie and headers, loaded into Capacitor's web view.
* **iOS, Swift** (`Shell.swift`): a `CAPBridgeViewController` subclass whose router answers the two paths, the relay
  started on the path monitor's first path; the template's `CapacitorView` makes it; the plain shell's `App.swift` (its
  own `@main` app left out) and `Lab.swift` used as they are, `Lab` told of the page's load by watching `isLoading`,
  since Capacitor holds the navigation delegate.
* The relay library unchanged; the page the plain shells' (the viewer of `956fa267d`'s tree, its `ws` client as shipped).

**Predictions**, each with what refutes it:

1. iOS: every visit of the plain shell passes in the Capacitor app. *Refuted* by a frame not exact, a fill or an ask
   that fails in Capacitor and passes plain in the same round.
2. Android, Capacitor's own server: the fill does not finish, the page's decoders not started (§2). *Refuted* by a
   fill exact on every frame.
3. Android, the loopback page server inside Capacitor: every visit passes, as plain. *Refuted* as 1.
4. Painted equals decoded (the page's own readbacks), on each arm that fills.
5. The QUIC socket is the app's: on Android the UDP socket to the server is held by the app's own process (its inode
   among the main process's descriptors), on iOS by the app's process and by no WebKit process. *Refuted* otherwise.
6. The app sent home for 60 s and back answers the next ask; on Android a change of the default network re-dials and
   the asks around it paint. *Refuted* by an ask that does not paint in Capacitor and paints plain.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1` (56 HTJ2K frames), served by `series-server --raw-quic
--websocket` on the runner. Android: one API 36 x86_64 Google APIs emulator on GitHub's `ubuntu-24.04`, its own
WebView. iOS: the iOS 26.2 simulator, iPhone 16, on `macos-15`. Capacitor 9.2.1 from npm, its lock file's integrity
hashes. The tree is `claude/page-whole-iphone` at `956fa267d` (the plain shells, the relay and the page as their
reviewed runs had them), with this branch's `lab/shells/capacitor` laid over it. Debug builds on both, as the plain
shells'.

*Arms*, interleaved: **plain** (the plain shell as built by its own scripts), **capacitor** (Capacitor's own server),
and on Android **capacitor-loopback**, in each round's order seeded before the run (`random.Random(20261228 + round)`
over every arm and visit), two rounds.

*Visits*, the plain shell's, run by `lab/shells/capacitor/{android,ios}/run.sh`:

1. **fill**: `?check=cine&deadline=300`, the page's check with cine (every frame against its hash, the readbacks,
   1.5 s of cine and the count of frames it showed). The plain shell's `Lab` asks `check=1`; the one edit, made in CI
   before any app is built, is the same for every arm.
2. **on demand**: `?check=1&deadline=300&preset=on-demand`: the asks, two raced, each exact.
3. **return**: the page's first picture, a jump to the last slice and five wheel steps, then the doors (another
   process at each port the app listens on, without the key or the cookie), **the QUIC owner row**, the app sent home
   for 60 s, then the middle slice asked.
4. **change** (Android): first picture on Wi-Fi, Wi-Fi off with mobile data up, slice 20 asked; Wi-Fi back, slice 40.

*The page's origin row*: in each Capacitor arm the shell writes `location.origin` and `isSecureContext` once the page
has loaded (`files/origin.json`, `Documents/origin.json`), copied into the visit's row.

*The QUIC owner row.* Android: the app's uid, its main process's pid and name, every UDP socket of `/proc/net/udp{,6}`
held by that uid, and whether each one's inode is among `/proc/<pid>/fd` (read by `run-as`). iOS: `lsof -nP -iUDP`
on the Mac, every process holding a UDP socket, with the app's process and each `com.apple.WebKit` process named.

*Mutants*, each a one-line edit of the Capacitor arm that must fail a named visit: on both systems, the key left out of
the page's `ws_url` (fill fails at the relay's door, 403).

*Raw rows* leave as the workflow's artifact (`.github/workflows/shell-capacitor.yml`, a push to this branch only,
`contents: read`, no secret) and are committed under `lab/shells/capacitor/rows/`.

*Added 2026-12-26 after the setup runs, before the counted run.* Two setup runs, one round each, not counted:
51994865487 at `b3716f3d2` (Android only: iOS did not build, Swift refusing `super` in a closure that captures `self`)
and 51997402003 at `67cd3112d` (both systems), rows in [`setup-51994865487/`](../../../lab/shells/capacitor/rows/setup-51994865487)
and [`setup-51997402003/`](../../../lab/shells/capacitor/rows/setup-51997402003). The first stopped at the Capacitor CLI's
floor, `"node": ">=24.0.0"`, so the app jobs run Node 24.24.0. In both, every visit of every arm passed and the mutant
failed as named ("the WebSocket dial failed (code 1006)"), **Capacitor's own server on Android included: prediction 2
failed in both setup runs**. The readbacks' SHA-256 differ between plain and Capacitor on each system and agree between
the two Capacitor arms: the canvas differs, 1082×2273 plain and 1082×2210 Capacitor on Android, 1179×1998 plain and
1179×2556 Capacitor on iOS (the template's view ignores the safe area). Each arm's worst |Δ| between painted and decoded
is the same as plain's. Nothing in the protocol changes. The counted run is the workflow's run on the commit that adds
this paragraph.

## Results, 2026-12-26 (measured, behaviour only)

*Counted run* 52001945640 at `db7667328`, the protocol as written, two rounds, every arm and visit in its seeded order.
Rows: [`run-52001945640/`](../../../lab/shells/capacitor/rows/run-52001945640) (`rows.jsonl` per system and mutant,
`summary.txt` from `summary.py`). *Fixtures and limits*: the one 56-frame series `dbts_a1`; Android 16 (API 36) x86_64
emulator, WebView 133.0.6943.137; the iOS 26.2 simulator, iPhone 16, Xcode 16.4 on `macos-15`; Capacitor 9.2.1; the
server on the runner, no network but the runner's; no phone, no time quoted, no load near any limit (the runs show what
happens and in what order, so no saturation point applies).

| | Android plain | Android capacitor | Android capacitor-loopback | iOS plain | iOS capacitor |
| --- | --- | --- | --- | --- | --- |
| fill, 2 rounds | 56/56 exact, cine 15 frames | 56/56, cine 15 | 56/56, cine 15 | 56/56, cine 15 | 56/56, cine 15 |
| on demand, 2 rounds | 3/3 exact | 3/3 | 3/3 | 3/3 | 3/3 |
| painted against decoded, worst \|Δ\| | 1 | 1 | 1 | 0 | 0 |
| return: first, jump, 5 steps; 60 s away, then slice 28 | all painted | all painted | all painted | all painted | all painted |
| change: slice 20 on mobile data, slice 40 back on Wi-Fi | painted | painted | painted | — | — |
| the page's origin | `http://127.0.0.1:47200` | `https://localhost` | `http://127.0.0.1:47200` | `viewer://app`, its scheme (not read) | `capacitor://localhost` |
| doors without the key or cookie | relay 403, page 403 | relay 403, no page port | relay 403, page 403 | relay 403 | relay 403 |
| the UDP socket to the server | the app's main process | the app's main process | the app's main process | `PageWhole` only | `App` only, no WebKit process |
| mutant (key left out) | — | fill fails: "the WebSocket dial failed (code 1006)" | — | — | the same |

Every prediction held but prediction 2, and prediction 4 on Android: *corrected 2026-12-27* (this said every prediction
held but 2), the readbacks' worst |Δ| is 1 on Android in every arm, the plain shell's included, and the viewer's own check
fails any read-back whose worst is not 0 (`client/viewer/check.mjs` 557, the same at `db7667328`); this rig's summary
counts the readbacks and does not apply that check (*read*, `lab/shells/capacitor/summary.py`). Equal in every arm, it is
the plain shell's paint on the emulator, not Capacitor's: the same one level that
[`shell-react-native.md`](shell-react-native.md) §Results corrects, its cause found on `claude/android-paint-level`
([`page-whole-android.md`](https://github.com/dary-dc/wt-pacs/blob/claude/android-paint-level/docs/app/evidence/page-whole-android.md)
§Why the paint is one level off). **Capacitor's own server on Android carried the page whole,
its decoders and its nested workers included**, as in both setup runs. Every page reported `isSecureContext` true and
`crossOriginIsolated` false, plain shells included. The readbacks' SHA-256 are the same in every round of an arm and
in both Capacitor arms, and differ from plain's with the canvas (1082×2210 against 1082×2273 on Android, 1179×2556
against 1179×1998 on iOS).

**What was written for Capacitor**, each part and what it is for:

* `shell/android/MainActivity.kt`, a `BridgeActivity`: starts the relay with the default network's handle and follows
  the network; a `BridgeWebViewClient` that answers the launch's transport file and the metadata and passes every other
  request to Capacitor's server; the lab told of the page's load through it; the loopback arm's page server.
* `shell/ios/Shell.swift`: the template's `CapacitorView` making the shell's controller; a `Router` answering the two
  paths; a `CAPBridgeViewController` that starts the relay on the first path and only then lets Capacitor load, then
  loads the page, the lab told of its load by `isLoading`.
* The project: `package.json` and its lock, `capacitor.config.json`, a one-line start page; in each driver, the
  template's settings the plain shells have: the relay's header and library and the bundle's name (iOS), the network
  permission, cleartext to loopback, the extra assets and `androidx.webkit` (Android).

**Worked around**: Capacitor routes a path with no extension to `index.html` on both systems, so the shell answers the
page's `/series/metadata`; Capacitor holds the iOS navigation delegate and its Android `WebViewClient` is its server, so
the lab is told of the load another way and wraps, not replaces, the client; Capacitor loads its own start page first,
so the page is a second load; on iOS the relay must start before that load, so Capacitor's `viewDidLoad` waits for the
first path; the CLI needs Node 24 or later. **Capacitor's defects met**: none. **A product note**: the iOS template's
view ignores the safe area, so the page is drawn under the status bar and the home indicator (1179×2556); a product
shell would keep the safe area or the page would read `env(safe-area-inset-*)`. No Capacitor app is planned, so there is
nothing to change now.

**Correction made in step**: setup run 5 of [`viewer-in-app-shell.md`](../../native/evidence/viewer-in-app-shell.md)
derived that a page served by `shouldInterceptRequest` cannot start our decoders; Capacitor's server does exactly that
and they start. The derivation is corrected there, the cause of that run left unknown.

## Verdict

**Capacitor is viable for route A on both systems as it is designed**: its own server serves our page whole from the
app's files at `https://localhost` (Android) and `capacitor://localhost` (iOS), our relay in the app's own process
carries every frame exact over the loopback WebSocket, away and back and across a network change; on Android its
paint is one level from the decode in every arm, the plain shell's included, which the viewer's check fails
(*corrected 2026-12-27*, §Results). *Scope*: one Android
emulator at WebView 133, one iOS simulator, one series, behaviour only, two rounds. Nothing here says how fast or how
heavy it is on a phone. Against the plain shells it removes Android's page server and its cookie, and adds Capacitor's
Java and Swift, its JavaScript bridge in the page, two paths the shell must answer, and no CSP or isolation headers
unless the shell adds them. Choosing it rests on §5: whether the product wants Capacitor's plugins and layout more than
it minds that code.

## In plain words

Capacitor is a ready-made app around a web page, which is what our app would be if we keep our page whole. We built the
smallest such app with our network library inside and ran our real viewer in it on an Android emulator and an iPhone
simulator, beside our own plain app. It worked the same on both: every picture arrived exactly, scrolling, jumping,
coming back from the background and switching networks all worked, and the network connection stayed in the app, not
in the browser part. On the Android emulator the picture drawn on screen was one shade from the decoded one in places,
in our plain app as much as in Capacitor's, which our own check counts as a failure; that is our painter on the
emulator, not Capacitor, and its cause is found (corrected 2026-12-27). We expected Android to fail, because an earlier test of ours had concluded that pages served this
way could not start our decoders; Capacitor proved that wrong, so that earlier conclusion is now corrected. Capacitor
also spares us the small web server our plain Android app runs. What it costs is its own code in the app and two small
answers our app must give it. Whether to use it is a choice about the extras it brings, not about whether it works.
