state: done
started: 2026-12-20 20:13 UTC
heartbeat: 2026-12-20 20:20 UTC
by: uD1Y7FS7
outputs: claude/migration-by-platform, 45fa9321e, PR 577

## Plan

Decided by the brief: documents only; one table (platform x engine; columns HTTP/3 fetch, WebTransport, native networking),
then the claim restated with its scope, as a dated section of `docs/transport/evidence/connection-migration.md` on
`claude/migration-by-platform` from `claude/migration-official`.
1. Re-check what holds: Chromium's current stable tag (versionhistory API), re-read `net/base/features.cc`,
   `quic_session_pool.cc` (idle-session flag), `dedicated_web_transport_http3_client.cc` at that tag; Edge and Samsung
   Internet are Chromium (cite their own documents where they say so, else label *derived*).
2. Android WebView (Chromium's network stack, same tag; its own features/flags), Cronet / HttpEngine (Android docs:
   `enableQuic`, connection-migration options), desktop Chromium (feature off; no NetworkHandle).
3. Firefox: Bugzilla 1910991, 1962425 and any later bug; neqo/necko source at a named tag where readable.
4. Apple: URLSession / Network.framework docs (multipath, `NWConnection` viability/better-path, HTTP/3), WebKit release
   notes; iOS browsers use WebKit (App Store guideline 2.5.6, EU exception) — sourced.
5. Each cell: migrates / not / not found, with condition, server's duty, source+date+version; inference labelled.
Checked by: verbatim quotes with fetch date, source by tag and file; the restated claim with its scope.
Rules out: unlabelled inference; a blog without a primary source beside it.

## Resume

2026-12-20 20:20 UTC: 21:05 §6 pushed at 45fa9321e on claude/migration-by-platform; next: draft PR into claude/migration-official, then done
2026-12-20 20:17 UTC: 20:45 sources read (Chromium 160.0.8195.60, Firefox 162.0.1, WebKit main a633ccc4, Apple and Android docs, notes in session scratch); next: write the dated section on claude/migration-by-platform, push, draft PR into claude/migration-official
2026-12-20 20:13 UTC: claimed. Next: the brief.

## Result

Documents only, nothing run. `docs/transport/evidence/connection-migration.md` §6 on `claude/migration-by-platform`
45fa9321e, draft PR 577 into `claude/migration-official`; `docs/transport/design.md` handover line and `docs/lines/codecs.md` updated.
Scope: Chromium 160.0.8195.60, Firefox 162.0.1, WebKit main a633ccc4, Safari 27.3's notes, Apple and Android references fetched 12-20.
The claim holds with its scope: HTTP/3 fetch migrates only in Chromium on Android (Chrome, WebView; Edge and Samsung
Internet derived, undocumented), only with a request stream open (idle migration only by an unreadable field trial).
No browser's WebTransport migrates: Chromium's client has no path, Firefox marks the connection don't-reuse and never
migrates, WebKit leaves multipathServiceType at none (CFNetwork beneath is closed).
Native: URLSession / Network.framework with `.handover` and HttpEngine / Cronet with setDefaultNetworkMigration migrate
when the app opts in; neither offers WebTransport. Open (theory): desktop Chromium's port migration on a degrading path.
Gate not run (documents only). Owner: a moved session needs a native client on its own QUIC; whether to measure Safari or desktop Chrome on a device is yours.
