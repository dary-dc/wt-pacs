state: done
started: 2026-12-25 02:32 UTC
heartbeat: 2026-12-25 02:35 UTC
by: twVifs6x
outputs: claude/app-features-by-route, 857e5ee20, PR 838

## Resume

2026-12-25 02:34 UTC: 857e5ee20 on claude/app-features-by-route (PR 838): WIRE.md row and paragraph, deploy/README.md An app's page, line doc. Next: gate --quick on a scratch merge into claude/app-options, then done.
2026-12-25 02:32 UTC: claimed. Next: the brief.

## Result

Done, docs only, no code change: `claude/app-features-by-route` 857e5ee20, draft PR 838 (into `claude/app-options`).
* `docs/WIRE.md` §Which pages may dial: one table row (an app's own-scheme or reserved-host page: 403 by default, admitted only if listed) and one paragraph: such a page is on no host it dials, so its origin is listed with the deployment's own page beside it, since a list replaces the default (`Origins::Listed` in `origin.rs` drops the same-host rule); such an origin is any app's to send, so listing it guards nothing (*derived*).
* Measured, quoted from `probe.md` and run 51706396155's logs: WKWebView, iOS 26.5 simulator, sends `probe://app`; refused by default ("session refused: origin not allowed origin="probe://app"", 6 log lines over 3 rounds), 32 frames exact with it listed (0 refusals). Fixture: one simulator runtime, loopback-like paths, 32 frames.
* Theory, not run against the server: Capacitor's iOS default `capacitor://localhost` (its config docs, quoted) and Android's `https://appassets.androidplatform.net` (`WebViewAssetLoader.DEFAULT_DOMAIN`, quoted). Tauri's origin is left out: the page read did not name it.
* `deploy/README.md` §Run it, *An app's page*: add `--allow-origin https://DOMAIN --allow-origin <app origin>` to `compose.host.yml`'s server `command`; no default added.
* Gate: `--quick --no-browser` on a scratch merge into `claude/app-options` stopped at prerequisites (no `transport_wasm_bg.wasm`, no wasm target in this container, not installed: procedure step 6); the steps that cover this change, run by hand there: links 3 unresolved before and after the merge, none in the changed files; `docs/lines/app.md` 5 422 bytes of 12 288. CI did not run.
* No fix row appended: the refusal is the rule as designed, and the brief makes a changed default a decision row.

For the owner: an app that shows our page from inside itself (not from our web address) tells the server it is "probe://app" or the like, and the server, by design, only lets in pages from its own address, so the app saw no picture. One line in the server's start settings lets the app in. That setting is no lock: any app can claim the same name. Whether the server should admit app pages without that line is your call.
