state: started
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:13 UTC
by: HWdysZPS
outputs: claude/app-shell-probe-theory be5a82927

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
