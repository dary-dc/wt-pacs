state: done
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:14 UTC
by: HWdysZPS
outputs: claude/app-shell-probe-theory be5a82927 (line doc e511e36e9), draft PR 581 into claude/app-shell-options

## Plan

Decided by the brief: a dated section of `docs/native/evidence/app-shell-options.md` on `claude/app-shell-probe-theory` (from
`claude/app-shell-options`), draft PR into `claude/app-shell-options`. Documents only; nothing built or run.
1. Isolation: androidx.webkit `Profile#setCrossOriginIsolatedAllowlist` (release notes, reference, androidx source at the
   `1.18.0` tag if reachable), Chromium's Document-Isolation-Policy; WKWebView: WebKit source at a named tag for how
   `crossOriginIsolated` and SharedArrayBuffer are gated in a WKWebView, iOS version. Without SAB: read `consumer.js`, `clock.js`.
2. Carriers: loopback `ws://` from a secure page (mixed content spec, Chromium's loopback exemption, LNA in WebView);
   iOS local network permission and ATS `NSAllowsLocalNetworking`; `shouldInterceptRequest`/`WebViewAssetLoader`
   streaming; `WKURLSchemeHandler` streaming; `WebMessageCompat` ArrayBuffer; `WKScriptMessageHandlerWithReply` binary.
3. Simulator limits from Apple pages. 4. A check table: check, expected, refuting result.
Options are not dropped without a sourced hard constraint. Simplest first: official page; source at a tag when no page says it.
Checked by: quotes verbatim with fetch date; source by tag and file. Not found is written not found.

## Resume

2026-12-21 14:13 UTC: 15:55 UTC: §9 written and pushed on claude/app-shell-probe-theory be5a82927. Next: docs/lines/native.md, a gate run, draft PR into claude/app-shell-options, done.
2026-12-21 14:10 UTC: 15:20 UTC: (1) read; (2) read: Chromium 153 mixed content, LNA off in WebView, cleartext check, stream reader; WebKit mixed content https-only and ws not exempt, TN3179, ATS keys. Next: copies/throughput of stream reader and message channels, then write the section.
2026-12-21 14:08 UTC: 14:50 UTC: (1) isolation read: Chromium 153 tags (DIP, allowlist, concrete isolation), WebKit-7625.2.8.18.3 (COOP trustworthy, scheme handler, SAB per process); client: product clock is 'timeout', only configOf guard needs isolation. Nothing pushed on the branch yet. Next: (2) carriers, then write the section.
2026-12-21 14:04 UTC: 14:15 UTC: plan pushed; branch claude/app-shell-probe-theory made from claude/app-shell-options 5e7b8c6dd, not yet pushed. Next: fetch sources for (1) isolation, (2) carriers; notes in scratchpad.
2026-12-21 14:03 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: `docs/native/evidence/app-shell-options.md` §9 on `claude/app-shell-probe-theory` (be5a82927, line doc e511e36e9), draft PR 581 into `claude/app-shell-options`. Documents only; source claims are derived at Chromium `153.0.8010.0` and `WebKit-7625.2.8.18.3`. Which iOS release carries that WebKit tag was not found, and no throughput figure is published.
(1) Android WebView isolates with `setCrossOriginIsolatedAllowlist`. The WebView must be 153 or later (`:dev` at 152), and the page must send `Document-Isolation-Policy`; COOP and COEP alone give no key. WKWebView isolates a page on the app's own scheme by COOP and COEP alone, with no API (the scheme counts as trustworthy). One step from the COOP value to the isolated process was not traced.
Correction to §2: the product's cine already runs on `timeout` (`view.js:162`). Only `configOf`'s guard needs isolation, so dropping isolation costs one line.
(2) Android: loopback `ws://` is not mixed content, LNA is disabled in WebView, and cleartext follows the app's config. WKWebView: `ws://127.0.0.1` is blocked from an `https` page and allowed from the app's scheme, with no local-network permission needed. Both app schemes stream (Android reads in 4 KiB chunks). Android has `byte[]` messages and a new zero-copy `SharedArrayBuffer` message (androidx 1.19 alpha, WebView 159). WKWebView script messages carry no binary.
(3) Settled without an iPhone: the source and page claims. Not settled: the shipping iOS behaviour, ATS on a web view's loopback socket, and all costs. The simulator lacks local network privacy.
(4) Checks I0–I4, W1–W3, S1, M1–M2 (Android) and i1–i5 (iOS), each with its expected and refuting result.
Gate `--quick --no-browser` stopped at prerequisites: the WASM transport package is missing in this container, a build the worker may not run. Links: 3 unresolved, the same as the base. Personal paths: clean.
Owner's decision: none new. Relaxing the guard is the client line's call once a WebView without isolation is to be served.
