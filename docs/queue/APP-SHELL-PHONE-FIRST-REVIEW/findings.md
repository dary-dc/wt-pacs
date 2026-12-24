# APP-SHELL-PHONE-FIRST-REVIEW: findings

*Blind review, 2026-12-24, of `docs/queue/APP-SHELL-PHONE-FIRST/page.md` (ledger `0abbe678b`) against its brief and
`queue-measure-2026-12-22.md` §Reviews. This session wrote none of the page. Nothing built or run. Sources fetched
2026-12-24 with `curl`; the wry crate read from `static.crates.io/crates/wry/wry-0.58.2.crate`.*

## Every quote at its source

| quote | at its source | how checked |
| --- | --- | --- |
| P1 header list, "Tauri-Custom-Header is not intended for production use.", "every response sent via the get_response function …"; no `Document-Isolation-Policy` on the page; last updated Nov 25, 2026 | found, verbatim | page text, exact match |
| P2 `override fun load`, Swift `load ( webview : WKWebView )`, "Use the tauri::plugin::PluginHandle …", the JNI/FFI sentence; Dec 8, 2026 | found | exact match |
| P3 both sentences; Nov 25, 2026 | found | exact match |
| P4 wry 0.58.2 `RustWebViewClient.kt` lines 47–70, the `shouldInterceptRequest` → `assetLoader` / `Rust.handleRequest` code | found, lines 47, 66, 69 | the crate's file |
| P5 `config.setURLSchemeHandler_forURLScheme(` at `src/wkwebview/mod.rs` line 349 | found | the crate's file |
| P6 the one "header" is the Swift tools line | found | case-insensitive search |
| P7 "a minimal Tauri app can be less than 600KB in size."; Nov 5, 2026 | found | exact match |
| P8 `useHttpsScheme` sentence; "Jul 23, 2023" as shown | found | exact match |
| *AS* "It is the only shell found whose official pages name both phones and computers" | found across lines 50–51 at `c5089e005` | `git show` |
| *AS* S7, S9 (`iosScheme`, `androidScheme`, `server.url`), S10, S21, S22 as cited | found at `c5089e005` | `git show` |
| *VS* setup run 5 "the downloader never starts", WebViews 133 and 162, and its 12-23 correction | found; the page keeps the correction's scope ("theory: the same failure") | `git show` |
| *IS* i1, i3 (64 KiB and 4 MiB exact); *AS* §9.4 I1 true on one S23 | found | `git show` |
| *Q* "Android CI (emulator tests); no iOS CI" | found, line 132 | `git show` |
| 894,202 B of `.wasm` at `c5089e005` | recomputed: 623,146 + 259,546 + 11,510 | `git ls-tree -l` |

No quote is wrong. The scope line (no phone run; docs of 2026-11/12, wry 0.58.2, Capacitor v9) is stated.

## B1 (blocker): Tauri is ranked below its best on Android

The page ranks the plain WebViews above Tauri because on Android "Tauri's own mechanisms do not reach the measured
route" (§The answer) and "in Tauri both fall outside its documented mechanisms (P1, P4)" (§2). Two documented Tauri
mechanisms the page did not read reach both steps:

* **Q1** `tauri-plugin-localhost` 2.4.0, `Builder::on_request`,
  https://docs.rs/tauri-plugin-localhost/latest/tauri_plugin_localhost/struct.Builder.html (read 2026-12-24):
  "Sets a hook that is called for every request that resolves to a known frontend asset, right before the response is
  sent. Use it to inspect the Request and add or override headers on the Response , for example to append custom CORS
  or caching headers." With P3 (android listed), that is the loopback serving *VS* measured **and** the
  `Document-Isolation-Policy` header, from Tauri's own plugin (derived).
* **Q2** tauri 2.13.1, `Builder::register_uri_scheme_protocol`,
  https://docs.rs/tauri/latest/tauri/struct.Builder.html (read 2026-12-24): "Registers a URI scheme protocol available
  to all webviews." … "It’s a function that takes a request and returns a response." The response is an
  `http::Response`, whose headers are the handler's (derived): the header set in Rust without the P1 list. It is
  served through `shouldInterceptRequest` on Android (P4), so it does not answer *VS*'s serving step; Q1 does.

So on reading, Android is a tie of mechanism: each step is a few lines of the app's own code in either shell (Kotlin
in the plain shell; a Rust hook in Tauri, the allowlist still from a Kotlin plugin, P2). With iOS already a tie on the
web side (§1, checked: P5, S9, *IS* i1), what the page has left for "the plain WebViews lead" is that only they have
been built and run: by `CLAUDE.md` §Measurement, losing to its build. P3's caution (a localhost server's risk) applies
to the plain shell's loopback server too (theory: any local app can reach a loopback port either way); the page names
it against Tauri only.

**What follows, derived:** on reading, the plain WebViews and Tauri 2 are level for phones; Capacitor third stands.
The order is for APP-SHELL-TAURI-ARM (Tauri's best Android arm: Q1, the allowlist from a Kotlin plugin) and for the
QUIC part's language on iPhones (*Q* §5 item 1). The page's §3 prediction "Android through Tauri's default protocol
does not start the decoders, and passes with the localhost plugin" stays; "isolation on Android needs a protocol of
ours for the header (P1)" becomes "the header from Q1's hook, no protocol of ours"; the refutation "the header set
without code of ours" is already met on reading (Q1 is code of ours, one hook) and goes.

Fix row appended: APP-SHELL-PHONE-FIRST-FIX and its review. APP-SHELL-TAURI-ARM's brief amended to name Q1 as the
Android arm's best effort and to wait for the fix.

## Minors

* **m1** Capacitor's serving, "**not read**" in §1, is readable: `BridgeWebViewClient.java` on Capacitor's `main`
  (https://raw.githubusercontent.com/ionic-team/capacitor/main/android/capacitor/src/main/java/com/getcapacitor/BridgeWebViewClient.java,
  read 2026-12-24, undated) returns `bridge.getLocalServer().shouldInterceptRequest(request)`: the same path as
  Tauri's default protocol. Capacitor's third place is unchanged.
* **m2** §1's "the system WebViews directly" isolation cell cites *AS* §9.4 I1 on `https://appassets.androidplatform.net`
  served by the probe's interception, while *VS*'s viewer is served over loopback; isolation of the loopback origin is
  not measured. The cell should say whose origin was isolated.
