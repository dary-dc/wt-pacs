# WHICH-TOOLKITS-RUN-OUR-PAGE-REVIEW: findings

Under review: `docs/app/evidence/which-toolkits-run-our-page.md` on `claude/which-toolkits-run-our-page` at `ef3b0ed79`
(draft PR 1010 into `claude/app-docs-gather`), against its brief and six-step plan in `docs/queue-measure-2026-12-22.md`.
Blind: the reviewer wrote none of it (the row's `by: iAhYjV43`, this one `wLDHxeK7`). Read 2026-12-26, nothing run.
Sources opened 2026-12-26 UTC through a fetcher that summarises; quotes are as it returned them. Two lookups were made
by subagents of this session and re-opened here where they carry a finding (Cefrium, Hermes); the rest are marked.

**Verdict: not ready to merge.** Two blockers, four majors; fix rows appended (WHICH-TOOLKITS-RUN-OUR-PAGE-FIX and its
review). WebF's rows stand: no finding touches them.

## Blockers

**B1. A candidate missed, and a "no phone build" refuted: Cefrium, Chromium as a library on Android.** §2.2 drops CEF
("no phone build ... `routes-wide-search.md` §2") and says "The search found no other JavaScript framework with its own
web engine on phones"; §3.2 and §4 give Android three engines (GeckoView, WPE, Servo). Read: `cefrium.com`: "Cefrium is a
port of the Chromium Embedded Framework to native Android."; "Your app carries a full Chromium engine instead of
borrowing the system WebView."; "Free under LGPL-3.0-or-later."; "Tracks upstream CEF and Chromium"; SDK 0.24.0 in its
Gradle line; arm64 and x86_64; iOS not mentioned. `codeberg.org/cefrium/cefrium-browser`: "Cefrium ships its own Chromium
engine" (subagent, not re-opened). Why it matters (*derived*): it is the one bundled engine whose upstream (Chromium)
has WebTransport with `serverCertificateHashes`, the need GeckoView refuses (§3.2's only stated lack), so §5's
"gives up" row and §6's settling of the class change. Its Chromium version and WebTransport on it are *not read*.
Fix: in place, with what was said and why it was wrong; a row in §3.2 and §4; §6 says whether it earns a reading row.

**B2. "What is left of our page: the planner, about a fifth of `client/`'s code (1 325 of 6 022 code lines)" counts
something else.** The 1 325 are the files `engine-without-web-view/by-file.md` marks "unchanged" or "unchanged, over host
globals". That list does not hold `client/view/controller.js` (425 lines, "unchanged itself; an import touches the
page": it imports `decode/wasm-glue.js` at line 514 for `sha256Hex`, `crypto.subtle`), which `engine-without-web-view.md`
names with `store.js` and `clock.js` as "the planner itself". Of the 1 325, about 845 are `client/telemetry/` and most of
the rest decode and paint helpers. So "the planner kept is the whole of what remains" and "1 325" do not describe the
same code (*derived* from by-file.md at the branch). Fix: say which modules are left and why, without the line count as
the measure (the queue's APP-ROUTES-JOINED rule: no line count left as a cost), or recount with what controller.js needs.

## Majors

**M1. A "cannot" contradicted by a newer source: Hermes runs WebAssembly (preview).** §3.1 React Native P3: "X in Hermes
(Wasm 'a matter of us prioritizing it', 2020) [H1]". Read: `tmikov.blogspot.com/2026/02/webassembly-comes-to-hermes_01829874520.html`
(Hermes' creator, "February 17, 2026"): "This is an early preview."; "Wasm support is not yet ready for production use.";
SIMD and threads under "not yet supported"; modules become Hermes bytecode run by "the same interpreter"; React Native and
iOS not named. The cell becomes "interpreted, preview, no SIMD" (our three decoders are built `-msimd128`, so they still
do not run as built: *derived*), and Hermes joins the interpreters of §The answer's iPhone bullet. H1's issue was
auto-closed (2020-10-29), not closed by a decision.

**M2. A web view hidden inside "an engine alone" on Android.** Android's JavaScriptEngine is classed as an own engine
with no web view. Read, `developer.android.com/develop/ui/views/layout/webapps/jsengine`: "The sandbox is supported on
API 26 and above if the WebView implementation supports it."; "Depending on the underlying WebView version, a sandbox
implementation might have different sets of features available." It is the installed WebView package's engine in a
process of its own: no web view shown, but its features, `JS_FEATURE_WASM_COMPILATION` included, are the WebView's
version's. The brief names this as a finding. Also: Node.js on phones sits in "runs part of it" (§4) while its own
row says "X: a web view for the UI" and §3.3 lists it as a packer: its class rests on a web view; it is a packer with
a Node side, and §4 should say so.

**M3. The asks list and table leave out needs the code has.** §1 groups n1–n36 but drops, of the product needs, n10
(streams: BYOB readers), n14 (`getStats`), n25 (Fullscreen API, `client/viewer/fullscreen.js`), n28 (device fields),
n32 (links) and n35 (built-ins: `Promise.withResolvers` at `client/view/store.js:102`, `AbortSignal.timeout` at
`downloader.js:933`). §3.1 has no P10 column though the planner reaches `crypto.subtle` (controller.js:514 → wasm-glue).
So React Native's and the other engines' "R" for P1 is not checked against what the planner itself calls. Every P1–P10
item the page does name was found in `client/` at `2c2fc1849` (`git grep`; `2c2fc1849` is an ancestor of
`claude/release-v0`'s tip); none is invented.

**M4. "Runs as it is" cells with no source.** NativeScript P1 "R (V8)"; Node.js on phones P1 "R (Node's modules)" and
P7 "R `fetch`, `WebSocket` (Node's, not read here)"; WebF P6 "R: HTML, CSS, DOM" while "which CSS of P6, ND"
(`writing-mode`, `env()`, `@starting-style`, pointer capture unread); Valdi P1 "R ... engine ND" (Valdi's FAQ names
"JavaScriptCore, QuickJS and Hermes": subagent, not re-opened). Each R is "read" or downgraded to ND. "Cannot" cells
without a source: Flutter, Compose, MAUI "X: no JavaScript engine of their own (ND)", where an engine alone can be
added to each (the page's own "an engine alone" row): say so instead of X.

## Minors

* m1. J1 (WebKit, 2023-11-21) is quoted for "JSC on iOS X" for WebAssembly. WebKit's in-place interpreter (IPInt) was
  enabled for Wasm in 2025 and a later bug discusses Wasm with no JIT (subagent, by search summary, not opened): scope
  the cell to "WebKit's word of 2023" or read the current state. "Never compiled at run time" stands either way.
* m2. G1: the package is `react-native-webgpu`, not "react-native-wgpu" (§3.1, §Fixtures).
* m3. Lynx ships a built-in `<webview>` element on Android and iOS (`lynxjs.org/api/elements/built-in/webview`, by
  search summary): not what its "runs part" rests on, but §3.3's "with a web view" row should list it.
* m4. Y2's first line reads "Starting from Lynx 3.8, Lynx provides basic WebAssembly support on Android through the
  PrimJS runtime integration", not the quoted "This capability is currently available on Android in Lynx 3.8"; iOS
  "Unknown" not confirmable from the page text.
* m5. W2 also says WebF can "Embed Flutter widgets as HTML custom elements" (and W1 "Embed Flutter components in your
  HTML"): the way a Flutter texture could sit under its DOM, which §6's refutation names as unknown. For WEBF-RUNS-THE-PAGE.

## Checked and found right

A1, B1, D1, E1 (one near-verbatim), E2, N1, P1, R1, V1's README lines, W1, W2, Y1, M1 (paraphrase), Apple's EU
wording (O107) and S3's jitless line: as quoted. The classes of the packers (Capacitor, Cordova, Ionic, Tauri, Expo DOM
components, MAUI HybridWebView, Blazor Hybrid) hold. The iPhone answer holds.

## Own search (2026-12-26)

Words: "Chromium embedded library Android app without WebView"; "BrowserEngineKit non-browser app entitlement";
"Blitz Dioxus native HTML CSS renderer Android iOS"; "uni-app x Android renderer no webview"; "Socket runtime webview";
"Ultralight Android iOS"; "Sciter.JS mobile"; "Coherent Gameface HTML CSS mobile"; "ArkUI-X Web component Android";
"Weex Kraken archived"; "Crosswalk discontinued"; "WeChat Skyline rendering engine"; "Ekioh Flow embeddable".
Kept: Cefrium (B1). Named for the fix to weigh: Ekioh Flow, a commercial clean-room engine whose page claims SDKs for
Android and iOS (`ekioh.com/flow-browser`: "SDKs are available for various operating systems, including Android, Linux,
iOS, macOS and Windows"; WebAssembly and WebTransport not stated; subagent, not re-opened); on iOS it falls under
O107 like any engine. Dropped: Crosswalk (last release 2017), Kraken (now WebF), Weex (retired 2021), uni-app x ("does
not include a JS engine" on Android), Skyline (only inside its host app), Socket Runtime (system web view), Blitz (no
JavaScript), Ultralight (no mobile build), Sciter.JS (desktop), Gameface (HTML subset); ArkUI-X's web view on Android
not resolved.

## The four shells

Still decides something: CAPACITOR-SHELL only (its own question, the page's origin under `capacitor://localhost` /
`https://localhost` against `docs/WIRE.md` §Which pages may dial, is not answered elsewhere, and it is the packer made
for a web app). FLUTTER-SHELL, COMPOSE-SHELL and MAUI-SHELL are **held**: each packs A in the same system web view as the
plain shell (§3.3), so our page meets nothing new, and their own questions (scheme handlers, JNI, cinterop, P/Invoke)
are read at source in `channels-cross-platform.md` §2, §3, §8; REACT-NATIVE-SHELL-TRIAL stays the trial of a framework
packing A. Their reviews are out of APP-ROUTES-JOINED's needs.
