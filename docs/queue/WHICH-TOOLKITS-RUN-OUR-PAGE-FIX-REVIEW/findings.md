# WHICH-TOOLKITS-RUN-OUR-PAGE-FIX-REVIEW: findings

Under review: `docs/app/evidence/which-toolkits-run-our-page.md` and `docs/lines/app.md` on
`claude/which-toolkits-run-our-page`, `ef3b0ed79..37119c864` (three commits, draft PR 1010 into `claude/app-docs-gather`),
against `docs/queue/WHICH-TOOLKITS-RUN-OUR-PAGE-REVIEW/findings.md` and the fix row's plan. Blind: the fix's `by: Qqms6Sj9`,
the review's `wLDHxeK7`; this session wrote neither. Read 2026-12-26 18:30–19:00 UTC, nothing run on a device. Web sources
re-opened through a fetcher that summarises; quotes are as it returned them.

**Verdict: ready to merge: `claude/which-toolkits-run-our-page`, `37119c864`.** No blocker, no major; four minors (wording,
for the gathering row; no fix row).

## Each finding's fix, opened at its source

| finding | fix | source re-opened here | holds |
| --- | --- | --- | --- |
| B1 Cefrium | §The answer, §2.2 (kept; CEF drop corrected), §3.2 row, §4, §5, §6 (no reading row, with its refutation), owner's paragraph | `cefrium.com`: "Cefrium is a port of the Chromium Embedded Framework to native Android."; "Your app carries a full Chromium engine instead of borrowing the system WebView."; "Large: a full engine per app"; `cefrium-sdk:0.24.0`; iOS, WebTransport, QUIC not named. `codeberg.org/cefrium/cef-android`: "Fork of CEF branch 8127, tracking Chromium 158.0.8127.108."; "Cefrium is in early validation."; "pre-1.0"; "min API-29"; "renderer running as an Android `Service`" | yes; the hashes "from 100" are `features-by-route/bcd.txt:60` and §3 line 181; WebTransport on Cefrium's build is marked *derived, not read* |
| B1 Ekioh Flow weighed | §2.2, K1 | `ekioh.com/flow-browser/`: title "The parallel, multithreaded HTML browser"; "SDKs ... Android, Linux, iOS, macOS and Windows"; "ECMAScript with JIT (SpiderMonkey)"; "Web Workers & Web Sockets"; "Canvas, SVG & WebGL"; WebAssembly, WebTransport, licence absent | yes |
| B2 the planner's count | §The answer, §4: modules named, count removed | `engine-without-web-view/by-file.md` at the branch: every file named is "unchanged" or "unchanged, over host globals" but `controller.js` ("unchanged itself; an import touches the page"); `client/view/controller.js:513–514` at `2c2fc1849` is `ledger()` importing `sha256Hex` | yes |
| M1 Hermes' WebAssembly | §The answer, §3.1 P3, H1 note, H2 | the post: "February 17, 2026"; "an early preview"; "Wasm support is not yet ready for production use."; SIMD, threads not yet supported; "the same interpreter"; React Native, iOS not named | yes |
| M2 JavaScriptEngine | §3.1 cell, A2 | `developer.android.com/.../jsengine`: "The sandbox is supported on API 26 and above if the WebView implementation supports it."; "Depending on the underlying WebView version, a sandbox implementation might have different sets of features available."; "All JavaScript is executed in a separate sandboxed process away from your application's main process." | yes |
| M2 Node.js among packers | §The answer, §3.1 row removed, §3.3 row, §4, §6, M2, M3 | nodejs-mobile releases: "Node.js for Mobile Apps core library v18.20.4"; Node 18 globals: `fetch` "Stability: 1 - Experimental", from v18.0.0 "No longer behind `--experimental-fetch`"; no `WebSocket`. The move rests on O123 (`ways-into-an-app.md:849`, "the UI (in this case a WebView)") | yes |
| M3 missing needs, P10 | §1 rows P1, P6, P7, P9; the P10 column; §3's "all met" qualified | `features-by-route.md` n10, n14, n25, n28, n32, n35 rows (113–139) and its §3 cells (n14 "160 (S)", n25 iOS "no", n28 iOS "no"); `store.js:102` `Promise.withResolvers`, `downloader.js:933` `AbortSignal.timeout` at `2c2fc1849` | yes |
| M4 unsourced R and X | NativeScript P1 (N2, N3), Valdi P1 (V2), WebF P6 to ND, Flutter/Compose/MAUI X to W | N3: "Both runtimes moved from V8 10.3.22 to 14.9.207.39." (August 27, 2026); N2: Android "Implements ESM loading and callbacks natively (including `import.meta` and dynamic imports)."; iOS "Dynamic import support for lazy loading and code-splitting."; V2: "Supported engines are JavaScriptCore, QuickJS and Hermes." | yes |
| m1–m5 | J1 scoped; `react-native-webgpu`; Lynx `<webview>` (Y3); Y2's first line; W1, W2's embedding lines in §6 | Y3: "Used to embed web pages in Lynx, providing a flexible way to integrate existing web resources and accelerate development."; Y2: "Starting from Lynx 3.8, Lynx provides basic WebAssembly support on Android through the PrimJS runtime integration."; W2: "Embed Flutter widgets as HTML custom elements with native performance and platform-appropriate appearance"; W1: "Embed Flutter components in your HTML or invoke native Flutter plugins from JavaScript." | yes |

## Nothing else changed; no class moved without a source

Every hunk of the diff traces to a finding above; the owner's paragraph changed only for Node.js (moved) and Cefrium (added).
Two classes moved: Node.js on phones to the packers (O123) and Cefrium into "runs it itself" (C1, C2). No other cell moved.

## Minors (wording; for the gathering row, no fix row)

* n1. C2 says "its 0.24.0 commit dated 2026-12-23"; the repository's top commit read here, "Update the derived doc figures
  for 0.24.0", is 2026-12-24 03:59 +01:00. Say which commit, or drop the date.
* n2. Y2 and §3.1 Lynx: "iOS 'Unknown' in its table". Neither this review's fetch nor the first review's found the table in
  the page's text; say "not in its text" unless the table is read in a browser.
* n3. N2: for iOS the post names dynamic imports; `import.meta` is in its runtime-wide line ("`import.meta`, dynamic
  `import()` and HTTP-loaded ESM realms ... are now built into the runtime"). The cell holds; the source line could cite it.
* n4. Outside this fix, carried: `docs/app/README.md` line 138's old count (the fix's own note), and §6 of the page names
  queue rows (WebF's and React Native's study rows), which `CLAUDE.md` §Names keeps out of `docs/`.

## Checks

Scratch merge of `37119c864` onto `claude/app-docs-gather` (`origin` at 18:45 UTC), no conflict: `scripts/comment_budget.sh`
ok; every line doc within 12 288 bytes; `scripts/check_links.py` 4 unresolved, the same 4 as the base (none in this page).
`scripts/gate.sh --quick --no-browser` stops at its prerequisites (the WASM client's build missing in this container); CI did
not run on PR 1010 (no check run on `37119c864`).
