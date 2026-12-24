# Which app shell leads once phones come first?

*Written 2026-12-24 by one session (APP-SHELL-PHONE-FIRST), which wrote none of the pages it re-reads. **Nothing built or
run.** It re-reads [`app-shell-options.md`](https://github.com/dary-dc/wt-pacs/blob/c5089e005/docs/native/evidence/app-shell-options.md)
(*AS*) at `claude/release-v0` `c5089e005` with phones first (`docs/ARCHITECTURE.md` §The product on
`claude/docs-mobile-first` `ebe1af994`, PR 824: "a design is judged on a phone first, and the iPhone may be the most
common one (*not confirmed*)"), against the measured pages at the same commit: `ios-shell.md` (*IS*),
`viewer-in-app-shell.md` (*VS*), `app-shell-options.md` §9.4's phone run (*AS* §9.4), `quic.md` (*Q*). New sources
P1–P9, Q1 and Q2 fetched 2026-12-24 with `curl`, quoted verbatim below; *AS*'s S1–S35 are quoted where they are cited. Labels:
**source** (quoted), **derived** (a step from sources or this repository), **theory** (follows, not checked),
**measured** (a row of another study, its scope named), **not found**. Nothing here is a phone's time.*

*Corrected in place 2026-12-24 by APP-SHELL-PHONE-FIRST-FIX, from `docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md`
B1, m1 and m2; each correction is marked where it stands, with what it replaced. Still nothing built or run.*

## The decision

*AS* recommends Tauri 2 because "It is the only shell found whose official pages name both phones and computers", then
for its Rust app (no binding to the QUIC part) and its documented isolation headers. With desktop no longer a criterion
the first reason weighs nothing. The outcomes: **Tauri 2 stays** (what carries it now is named) or **another shell
leads** (what would confirm it, and the row that does). Reopened nothing else: the shell's carrier, the QUIC part's
stack and the direction under study stay where they are.

## The answer

*corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (B1)*: **Provisional: on reading, the system WebViews used directly and Tauri 2 are level for phones, Capacitor
third; none is ruled out** (no sourced hard constraint against any on a phone). The order between the first two is left to
APP-SHELL-TAURI-ARM (Tauri built) and to the QUIC part's language on iPhones (*Q* §5 item 1). Derived from the six items
below: on **iOS the three are the same page in the same WKWebView on an app scheme**, so they differ only in the app
around it; on **Android** each phone step (the isolation header, a serving path the decoders' workers survive) is a few
lines of the app's own code in either shell: in the plain shell Kotlin around the WebView, in Tauri the localhost
plugin's `on_request` hook, which serves over loopback and "add[s] or override[s] headers on the Response" (Q1), with
the allowlist still from a Kotlin plugin (P2). What separates them is that only the plain shell has been built and run
(*IS*, *VS*, *AS* §9.4 on one phone); none used Tauri or Capacitor, so ranking Tauri below on that alone would be losing
to its build (`CLAUDE.md` §Measurement). What still carries Tauri: the QUIC part in Rust in the app's process with no
binding of its own, **if** the QUIC part is the Rust core on both phones, the owner's open decision.
*Before the correction this paragraph ranked the plain WebViews first and Tauri second, because "Tauri's own mechanisms
do not reach the measured route" (P1's list, P4's interception); it had not read Q1 or Q2.*

**Scope:** no run on a phone, a simulator or an emulator in any of the three shells by this page; the measured lines it
cites are behaviour only (two iOS simulator runtimes, one x86_64 Android emulator, one S23 for *AS* §9.4); Tauri read at
its docs of 2026-11/12, wry `0.58.2`, tauri `2.13.1` and `tauri-plugin-localhost` `2.4.0`; Capacitor at its v9 docs.

## 1. The six items, phones only

| item | the system WebViews directly | Tauri 2 | Capacitor |
| --- | --- | --- | --- |
| **isolation, Android** | the allowlist on the WebView's profile and a `Document-Isolation-Policy` header from the app's handler: **measured** isolated on one S23 (*AS* §9.4 I1: `SharedArrayBuffer`, a shared memory, `Atomics.wait` in a worker) for the probe's origin `https://appassets.androidplatform.net`, served by interception; *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (m2)*: the loopback origin *VS*'s viewer is served from: isolation **not measured** | the header is not in its list: "The header names are limited to:" COOP, COEP, CORP, `Permissions-Policy` and seven others, "Tauri-Custom-Header is not intended for production use" (P1); its Android origin is `http://tauri.localhost` unless `useHttpsScheme` (P8), whether Chromium drops the header there as not trustworthy: **not read**; *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (B1)*:  the header from the localhost plugin's `on_request` hook, "add or override headers on the Response" (Q1, source), on the loopback origin *VS* serves from; or from a protocol of ours, whose `http::Response` and its headers are the handler's (Q2; derived), served through `shouldInterceptRequest` (P4); the allowlist from a Kotlin plugin, which is handed the `WebView` (`override fun load (webView: WebView)`, P2); whether wry's androidx.webkit is 1.18 or later: **not read** | no response-header setting in its configuration (P6, searched: **not found**); the header and allowlist in a plugin or the app's own code (theory) |
| **isolation, iOS** | the app-scheme page is **not** isolated (*IS* i1, measured on two simulator runtimes); the product runs on it with its start-up guard relaxed (*VS*) | the same page: wry registers its scheme with `setURLSchemeHandler_forURLScheme` (P5), so *IS* i1 applies (derived) | the same: `iosScheme` "Can't be set to schemes that the WKWebView already handles, such as http or https" (S9), so a scheme handler (derived) |
| **serving the page, Android** | *VS* setup run 5: through `shouldInterceptRequest`, "the downloader never starts", the decoders' nested worker's imports derived to bypass the interception; the shell serves over loopback instead (measured behaviour, emulator, WebViews 133 and 162) | every request goes through `shouldInterceptRequest` to `Rust.handleRequest` or `WebViewAssetLoader` (P4), the path *VS* failed on (theory: the same failure); the loopback alternative is the localhost plugin, Android and iOS listed (P3), which also sets the header (Q1); *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (B1)*: P3's caution, "This plugin brings considerable security risks", holds for the plain shell's loopback server too (theory: any local app can reach a loopback port, whichever shell opened it) | `androidScheme` "@default https" (S9); *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (m1)*: it serves by interception: `BridgeWebViewClient.java` returns `bridge.getLocalServer().shouldInterceptRequest(request);` (P9), Tauri's default path (theory: *VS* setup run 5's failure); third place unchanged |
| **local link** (`ws://127.0.0.1`) | **measured**: *IS* i3 opens from the scheme page, 64 KiB and 4 MiB echoes exact; *VS* the viewer over the relay on both systems; the phone's W1/W2 unanswered (*AS* §9.4, the probe's `::1` fault) | the same WebViews and pages, so the same (derived); Tauri's IPC not needed for it | the same (derived) |
| **the QUIC part's language and binding** | Kotlin and Swift around it; a Rust core needs a binding (UniFFI, *Q* §5 item 1); Network.framework on iOS is Swift with none | a Rust core runs in-process with no binding of its own; but the OS's network signal is Kotlin or Swift (S22) and "Tauri doesn’t directly provide a mechanism to call Rust from your plugin code, using JNI on Android and FFI on iOS allows plugins to call shared code" (P2), so the signal crosses JNI/FFI or rides a call from Rust (`run_mobile_plugin`, P2; theory); with Network.framework on iOS, the part is Swift and Tauri's Rust has nothing to carry there | as the WebViews directly, plus its plugin layer (theory) |
| **iOS's update rule** | bundled, updated with the app (*AS* §6, S21) | the same; its updater "No support" on `android` and `ios` (S7) | the same; `server.url` "is not intended for use in production" (S9) |
| **the app's size** | the page's WASM decoders are 894,202 B at `c5089e005` (`git ls-tree -l`, three `.wasm` files) and the QUIC part, in every shell | "a minimal Tauri app can be less than 600KB in size" (P7), not stated for a phone; its mobile runtime's size on a phone: **not found** | **not found** |

## 2. What each line means for the ranking (derived)

* **iOS, the likely first platform (*not confirmed*):** no item separates the shells' web side; each is an app-scheme page
  in WKWebView, not isolated, reaching the relay. What separates them is the app: the plain shell is one Swift file
  already built and run (*IS*, *VS*); Tauri adds its Rust runtime, which carries the QUIC part only if the core is Rust,
  and quinn has "no iOS CI" (*Q* §2 table, "Android CI (emulator tests); no iOS CI").
* **Android:** the two steps the phone needs, the isolation header and a serving path the decoders' workers survive,
  are both the app's own code in the plain shell and measured there. *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (B1)*: in Tauri both are within its
  documented mechanisms: the localhost plugin serves over loopback and its `on_request` hook adds the header (Q1); a
  protocol of ours returns an `http::Response` whose headers are ours (Q2) but is served through `shouldInterceptRequest`
  (P4), so only Q1 answers *VS*'s serving step (derived); the allowlist comes from a Kotlin plugin handed the `WebView`
  (P2). Each step is a few lines in either shell: a tie of mechanism, not measured in Tauri.
  *Before: "in Tauri both fall outside its documented mechanisms (P1, P4)".*
* **Capacitor** adds a JavaScript bridge and its plugin layer and documents no header setting; it gives this page nothing
  the plain shell lacks (theory), so it ranks last, not out.
* **What carries Tauri now:** one Rust project for the relay on both phones with no binding written by hand for the
  relay itself, and Tauri's project tooling for both stores. That holds only if the owner's decision 1 (*Q* §5) keeps the
  Rust core on iOS; if Network.framework wins it on iOS (*Q* N3's rule), the item turns against Tauri.

## 3. What would confirm it, and the row appended

The verdict rests on reading Tauri's docs and wry's source, never on a Tauri build. By `CLAUDE.md` §Measurement no
candidate may lose to its build, so **APP-SHELL-TAURI-ARM** (appended with its review to `queue-measure-2026-12-22.md`)
builds Tauri 2's best-effort arm of *VS*'s protocol, on the same CI emulator and simulators, behaviour only:

* *Predicts (theory, this page):* iOS passes as the plain shell does (same WKWebView, same scheme); Android through
  Tauri's default protocol does not start the decoders (P4 and *VS* setup 5), and passes with the localhost plugin;
  *corrected 2026-12-24, APP-SHELL-PHONE-FIRST-FIX (B1)*: isolation on Android comes from the localhost plugin's `on_request` hook (Q1), no protocol of ours; the
  allowlist from a Kotlin plugin (P2).
* *Refutes:* the Android viewer passing on Tauri's default protocol, or the viewer failing with the localhost plugin and
  Q1's header where the plain shell passes. The first makes Tauri's Android simpler than the plain shell's; the second
  puts the plain shell first; either way the Rust relay without a binding then decides it, subject to decision 1.
  *Before, a refutation "the header set without code of ours": met on reading (Q1 is one hook of ours), so dropped.*
* *What it leaves to the phone sitting:* every time, and *AS* §9.4's W1/W2.

## In plain words, for the owner

An app shell is the small app that holds our viewer page in the phone's own web engine. We had picked Tauri mainly
because it also builds computer apps. With phones first that reason is gone, so I re-read the comparison for phones
only. On iPhones it makes no difference which shell we use: all three put the page in the same Apple web engine, the
same way, and our tests already show the page works there and reaches the app's network part. On Android the
two steps the phone needs (a page setting for shared memory, and handing the page its files in a way that lets the
viewer's decoders start) take a few lines of our own code in either shell: around the phone's own web view, or in a
Tauri plugin that already serves files the working way and lets us add that setting. A first version of this page said
Tauri could not do this; a review found the Tauri piece that does, and this is the corrected reading. So on paper the
plain web view and Tauri are level for phones, and Capacitor is third. The difference left is that only the plain one
has been built and tested; a new row builds the same viewer test in Tauri on the emulator and simulator so Tauri is not
judged on paper alone. Tauri keeps one real advantage, writing the network part once in Rust, but only if we choose Rust
for it on iPhones too, which is still your open decision.
**Owner's decision:** none new; the QUIC part's language on iPhones (*Q* §5 item 1) now also decides the shell.

## Sources

Fetched 2026-12-24 with `curl`; quotes verbatim; the page's own date where it shows one.

* **P1** Tauri, "HTTP Headers", https://v2.tauri.app/security/http-headers/ (last updated Nov 25, 2026): "The header names
  are limited to:" Access-Control-Allow-Credentials, Access-Control-Allow-Headers, Access-Control-Allow-Methods,
  Access-Control-Expose-Headers, Access-Control-Max-Age, Cross-Origin-Embedder-Policy, Cross-Origin-Opener-Policy,
  Cross-Origin-Resource-Policy, Permissions-Policy, Service-Worker-Allowed, Timing-Allow-Origin, X-Content-Type-Options,
  Tauri-Custom-Header; "Tauri-Custom-Header is not intended for production use."; "every response sent via the
  get_response function in crates/tauri/src/protocol/tauri.rs will include those headers."
* **P2** Tauri, "Mobile Plugin Development", https://v2.tauri.app/develop/plugins/develop-mobile/ (last updated Dec 8,
  2026): `override fun load (webView: WebView)` (Kotlin) and `public override func load ( webview : WKWebView )` (Swift);
  "Use the tauri::plugin::PluginHandle to call a mobile command from Rust:" (`run_mobile_plugin`); "While Tauri doesn’t
  directly provide a mechanism to call Rust from your plugin code, using JNI on Android and FFI on iOS allows plugins to
  call shared code, even when the application WebView is suspended."
* **P3** Tauri, "Localhost", https://v2.tauri.app/plugin/localhost/ (last updated Nov 25, 2026): "Expose your app’s
  assets through a localhost server instead of the default custom protocol."; "This plugin brings considerable security
  risks and you should only use it if you know what you are doing. If in doubt, use the default custom protocol
  implementation."; platforms listed: windows, linux, macos, android, ios.
* **P4** wry `0.58.2`, `src/android/kotlin/RustWebViewClient.kt`, https://docs.rs/crate/wry/0.58.2/source/src/android/kotlin/RustWebViewClient.kt
  (read 2026-12-24 as `latest`), lines 47–70: `override fun shouldInterceptRequest(` … `return if (assetLoader != null) {
  assetLoader.shouldInterceptRequest(request.url) } else { val rustWebView = view as RustWebView val response =
  Rust.handleRequest(rustWebView.id, request, rustWebView.isDocumentStartScriptEnabled)`.
* **P5** wry `0.58.2`, `src/wkwebview/mod.rs`, https://docs.rs/crate/wry/0.58.2/source/src/wkwebview/mod.rs, line 349:
  `config.setURLSchemeHandler_forURLScheme(`.
* **P6** Capacitor, "Configuration", https://capacitorjs.com/docs/config (v9, undated): searched for a response-header
  setting; the one "header" is the Swift Package Manager's "Swift tools version to use in Package.swift header" (an
  absence, not a constraint).
* **P7** Tauri, "What is Tauri?", https://v2.tauri.app/start/ (last updated Nov 5, 2026): "This means that a minimal
  Tauri app can be less than 600KB in size."
* **P8** Tauri, configuration reference, https://v2.tauri.app/reference/config/ (last updated Jul 23, 2023, as shown):
  `useHttpsScheme` "Sets whether the custom protocols should use https://<scheme>.localhost instead of the default
  http://<scheme>.localhost on Windows and Android. Defaults to false ."
* **Q1** `tauri-plugin-localhost` 2.4.0, `Builder::on_request`,
  https://docs.rs/tauri-plugin-localhost/latest/tauri_plugin_localhost/struct.Builder.html (read 2026-12-24, added by
  the correction): "Sets a hook that is called for every request that resolves to a known frontend asset, right before
  the response is sent. Use it to inspect the Request and add or override headers on the Response, for example to append
  custom CORS or caching headers."
* **Q2** tauri 2.13.1, `Builder::register_uri_scheme_protocol`, https://docs.rs/tauri/latest/tauri/struct.Builder.html
  (read 2026-12-24, added by the correction): "Registers a URI scheme protocol available to all webviews." … "It’s a
  function that takes a request and returns a response."; its example builds `http::Response::builder()`.
* **P9** Capacitor, `BridgeWebViewClient.java` on `main`,
  https://raw.githubusercontent.com/ionic-team/capacitor/main/android/capacitor/src/main/java/com/getcapacitor/BridgeWebViewClient.java
  (read 2026-12-24, undated, added by the correction), line 23: `return bridge.getLocalServer().shouldInterceptRequest(request);`
