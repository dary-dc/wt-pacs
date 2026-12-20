state: started
started: 2026-12-20 19:10 UTC
heartbeat: 2026-12-20 19:17 UTC
by: 46u5RGJJ
outputs: claude/app-shell-options af59be27a

## Plan

Decided by the brief: documents only, time-boxed, "not found" is an answer; no option dropped but on a sourced hard constraint.
1. Read the repo's inputs first: `client/transport/consumer.js` (why isolation), `docs/WIRE.md` §The WebSocket mapping,
   `docs/native/quic.md`, `docs/native/quic-compared.md`; repeat nothing they hold, point to them.
2. Options, simplest first: (a) a system WebView (Android WebView, WKWebView) driven directly; (b) Capacitor (the same
   WebViews, packaged); (c) Tauri (the same WebViews on mobile, WebView2/WebKitGTK on desktop); (d) Electron (desktop
   only, its own Chromium); (e) the full native client, the yardstick.
3. For each, fetch the official pages for (1) platforms, (2) each feature, (3) the frame hand-off, (5) links,
   (6) distribution; quote verbatim with the fetch date; a fact not found is written "not found".
4. Rules out: only a quoted hard constraint (a platform the shell does not run on, a feature the vendor says is absent).
5. One table, the recommendation and what decides it, the smallest trial (8), the plain-prose explanation last.
Checked by: every quote re-fetchable at its URL with its date; theory and derived labelled.

## Resume

2026-12-20 19:17 UTC: 2026-12-20 20:25 UTC: evidence file, README pointer and line doc pushed at af59be27a on claude/app-shell-options. Next: draft PR into claude/release-v0, then ledger.py done.
2026-12-20 19:13 UTC: 2026-12-20 19:40 UTC: plan pushed; branch claude/app-shell-options from claude/release-v0 (not pushed yet); official pages fetched for (1),(3),(5), Android isolation. Next: WebKit/WebView feature sources, then write docs/native/evidence/app-shell-options.md and push.
2026-12-20 19:10 UTC: claimed. Next: the brief.

## Result
