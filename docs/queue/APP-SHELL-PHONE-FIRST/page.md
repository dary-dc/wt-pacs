# Which app shell leads once phones come first?

*Written 2026-12-24 by one session (APP-SHELL-PHONE-FIRST), which wrote none of the pages it re-reads. **Nothing built or
run.** It re-reads [`app-shell-options.md`](https://github.com/dary-dc/wt-pacs/blob/c5089e005/docs/native/evidence/app-shell-options.md)
(*AS*) at `claude/release-v0` `c5089e005` with phones first (`docs/ARCHITECTURE.md` §The product on
`claude/docs-mobile-first` `ebe1af994`, PR 824: "a design is judged on a phone first, and the iPhone may be the most
common one (*not confirmed*)"), against the measured pages at the same commit: `ios-shell.md` (*IS*),
`viewer-in-app-shell.md` (*VS*), `app-shell-options.md` §9.4's phone run (*AS* §9.4), `quic.md` (*Q*). New sources
P1–P8 fetched 2026-12-24 with `curl`, quoted verbatim below; *AS*'s S1–S35 are quoted where they are cited. Labels:
**source** (quoted), **derived** (a step from sources or this repository), **theory** (follows, not checked),
**measured** (a row of another study, its scope named), **not found**. Nothing here is a phone's time.*

## The decision

*AS* recommends Tauri 2 because "It is the only shell found whose official pages name both phones and computers", then
for its Rust app (no binding to the QUIC part) and its documented isolation headers. With desktop no longer a criterion
the first reason weighs nothing. The outcomes: **Tauri 2 stays** (what carries it now is named) or **another shell
leads** (what would confirm it, and the row that does). Reopened nothing else: the shell's carrier, the QUIC part's
stack and the direction under study stay where they are.

## The answer

**Provisional: the system WebViews used directly lead, Tauri 2 second, Capacitor third; none is ruled out** (no sourced
hard constraint against any on a phone). Derived from the six items below: on **iOS the three are the same page in the
same WKWebView on an app scheme**, so they differ only in the app around it; on **Android** they differ where the phone's
own steps are (the isolation header, how the page is served), and there Tauri's own mechanisms do not reach the
measured route: its header list has no `Document-Isolation-Policy` (P1), which the Android allowlist requires (S10), and
it serves every request through `shouldInterceptRequest` (P4), the path through which *VS*'s shell could not start the
client's decoders. What still carries Tauri: the QUIC part in Rust in the app's process with no binding of its own,
**if** the QUIC part is the Rust core on both phones, which is the owner's open decision (*Q* §5 item 1). Every run so far
(*IS*, *VS*, *AS* §9.4 on one phone) used the system WebViews directly; none used Tauri or Capacitor.

**Scope:** no run on a phone, a simulator or an emulator in any of the three shells by this page; the measured lines it
cites are behaviour only (two iOS simulator runtimes, one x86_64 Android emulator, one S23 for *AS* §9.4); Tauri read at
its docs of 2026-11/12 and wry `0.58.2`; Capacitor at its v9 docs.

## 1. The six items, phones only

| item | the system WebViews directly | Tauri 2 | Capacitor |
| --- | --- | --- | --- |
| **isolation, Android** | the allowlist on the WebView's profile and a `Document-Isolation-Policy` header from the app's handler: **measured** isolated on one S23 (*AS* §9.4 I1: `SharedArrayBuffer`, a shared memory, `Atomics.wait` in a worker) | the header is not in its list: "The header names are limited to:" COOP, COEP, CORP, `Permissions-Policy` and seven others, "Tauri-Custom-Header is not intended for production use" (P1); its Android origin is `http://tauri.localhost` unless `useHttpsScheme` (P8), whether Chromium drops the header there as not trustworthy: **not read**; the header comes from a protocol of our own (theory: Tauri's custom-protocol API not read); the allowlist from a Kotlin plugin, which is handed the `WebView` (`override fun load (webView: WebView)`, P2); whether wry's androidx.webkit is 1.18 or later: **not read** | no response-header setting in its configuration (P6, searched: **not found**); the header and allowlist in a plugin or the app's own code (theory) |
| **isolation, iOS** | the app-scheme page is **not** isolated (*IS* i1, measured on two simulator runtimes); the product runs on it with its start-up guard relaxed (*VS*) | the same page: wry registers its scheme with `setURLSchemeHandler_forURLScheme` (P5), so *IS* i1 applies (derived) | the same: `iosScheme` "Can't be set to schemes that the WKWebView already handles, such as http or https" (S9), so a scheme handler (derived) |
| **serving the page, Android** | *VS* setup run 5: through `shouldInterceptRequest`, "the downloader never starts", the decoders' nested worker's imports derived to bypass the interception; the shell serves over loopback instead (measured behaviour, emulator, WebViews 133 and 162) | every request goes through `shouldInterceptRequest` to `Rust.handleRequest` or `WebViewAssetLoader` (P4), the path *VS* failed on (theory: the same failure); the loopback alternative is the localhost plugin, "This plugin brings considerable security risks" (P3), Android and iOS listed | `androidScheme` "@default https" (S9); how it serves (interception or not): **not read** |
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
  are both the app's own code in the plain shell and measured there; in Tauri both fall outside its documented
  mechanisms (P1, P4), so each is our code again, written against Tauri's layer instead of the WebView's (theory).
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
  Tauri's default protocol does not start the decoders (P4 and *VS* setup 5), and passes with the localhost plugin or a
  protocol of ours; isolation on Android needs a protocol of ours for the header (P1).
* *Refutes:* the Android viewer passing on Tauri's default protocol, or the header set without code of ours. Either puts
  Tauri back first (its Rust relay without a binding then decides it), subject to decision 1.
* *What it leaves to the phone sitting:* every time, and *AS* §9.4's W1/W2.

## In plain words, for the owner

An app shell is the small app that holds our viewer page in the phone's own web engine. We had picked Tauri mainly
because it also builds computer apps. With phones first that reason is gone, so I re-read the comparison for phones
only. On iPhones it makes no difference which shell we use: all three put the page in the same Apple web engine, the
same way, and our tests already show the page works there and reaches the app's network part. On Android the shells do
differ, and Tauri's ready-made pieces do not cover the two steps the phone needs: its list of page settings leaves out
the one Android needs for shared memory, and it hands the page its files the same way that, in our emulator test, kept
the viewer's decoders from starting. Doing it ourselves around the phone's own web view, as every test so far has, now
looks simplest. Tauri keeps one real advantage, writing the network part once in Rust, but only if we choose Rust for
it on iPhones too, which is still your open decision. This is a reading of documents and code, not a test of Tauri:
a new row builds the same viewer test in Tauri on the emulator and simulator so it is not judged on paper alone.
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
