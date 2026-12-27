state: done
started: 2026-12-27 18:32 UTC
heartbeat: 2026-12-27 18:42 UTC
by: XDSXPS1b
outputs: claude/route-a-downsides, ffd7ff39d, PR 1072

## Resume

2026-12-27 18:41 UTC: page pushed at 3d1028eac9 on claude/route-a-downsides; next: gate --quick --no-browser, draft PR into claude/app-docs-gather, done
2026-12-27 18:33 UTC: branch claude/route-a-downsides at 90916d34f (from claude/app-docs-gather); next: read the repo's pages, fetch sources, write docs/app/evidence/route-a-downsides.md
2026-12-27 18:32 UTC: claimed. Next: the brief.

## Result

Done 12-27: `docs/app/evidence/route-a-downsides.md` on `claude/route-a-downsides` `ffd7ff39d`, draft PR 1072 into `claude/app-docs-gather`; read, not run (sources fetched 12-27, WebKit at `283b9ea4d`).
Ten items, each with its mechanism, sources quoted, who else has it, the first version's answer, what is open; a closing table.
New from sources: Android kills any app that has loaded WebView when the WebView package updates (`WebViewCompat`); `RenderProcessGoneDetail.didCrash()` tells a crash from a kill; the alpha definition ("APIs may be added, removed, or changed"), the allowlist's note (it relaxes renderer isolation; trusted origins only) and "Treat the contents as untrusted input" for shared memory; on iOS `WKWebView`, the scheme handler and the script handler are `@MainActor`, and each `WKURLSchemeTask` call waits on the app's main run loop.
Derived from WebKit's source: WebKit's own kill threshold for web content (7 GB plus 1 GB a page, active) is above a phone's RAM, so jetsam ends it first; the increased-memory entitlement is the app's, and WebKit grants its web content process none, so it does not raise the page's limit (Apple does not say).
Read: the lab shells only log the page's process ending (Android returns true, a blank view; iOS a blank view): ROUTE-A-PROCESS-GONE, queued, builds the recovery. Version skew between old apps and the server: no fix today (no app shipped; it belongs with the server's raw QUIC first message).
Gate: `--quick --no-browser` stops at its prerequisites here (WASM client unbuilt); link check, comment budget and line-doc size run and pass for this change; CI did not run.
For the owner: route A's own price is that the page lives in a second process the phone can end alone; the app hears of it afterwards and must rebuild it, and on Android a web view update or an unhandled renderer death ends the whole app. On the iPhone that process holds the pictures and decoders, and the extra-memory permission raises only the app's own limit. The iPhone's app-scheme link passes every piece through the app's main thread, so the first version uses the local socket. The rest (kills, freezes, store review, shipping our own QUIC and TLS fixes, installing first) any app pays. None of it by itself argues for a fully native app; how often any happens on a phone is unknown.
