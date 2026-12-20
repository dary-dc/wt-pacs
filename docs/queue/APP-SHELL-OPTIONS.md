state: done
started: 2026-12-20 19:10 UTC
heartbeat: 2026-12-20 19:17 UTC
by: 46u5RGJJ
outputs: claude/app-shell-options af59be27a, PR 575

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

Done 2026-12-20: `docs/native/evidence/app-shell-options.md` on `claude/app-shell-options` af59be27a, draft PR 575 into `claude/release-v0`; documents only, nothing built or run, 22 official sources quoted verbatim (fetched 2026-12-20).
Table: Tauri 2, Capacitor, the system WebViews directly, Electron, the full native client as yardstick. Only sourced rule-out: Electron on phones (desktop only).
Isolation (source): Android WebView gains `Profile#setCrossOriginIsolatedAllowlist` in androidx.webkit 1.18.0 (2026-10-21), the page sending `Document-Isolation-Policy`; whether `crossOriginIsolated` then reads true: not found. WKWebView on an app scheme: not found.
Without SharedArrayBuffer (derived): only the clock's `wait` source and `configOf`'s guard need it; the clock has three other sources, cost unmeasured.
Hand-off: a loopback WebSocket fits the client's `"ws"` transport unchanged (derived); published throughput for any carrier: not found; Chromium plans to gate loopback WebSockets from public pages (source).
Links: App Links and Universal Links fall back to the website when the app is absent (source), so the return to the browser is free.
Recommendation, provisional: Tauri 2 with a Rust relay over quinn and a loopback WebSocket; decided by a probe on one Android phone and one iPhone (isolation, loopback allowed), then one interleaved fill.
Gate not run (documents only); links and personal-path checks pass.
In plain words: every phone shell wraps the phone's own browser engine, so the page keeps nearly all it does; a small native piece holds QUIC and passes frames to the page over a WebSocket the client already speaks. Two unknowns decide it: shared memory inside each phone's web view, and whether the page may connect to the phone itself.
Owner: whether to queue the two-phone probe, and whether the cine clock may leave `Atomics.wait` if isolation fails.
