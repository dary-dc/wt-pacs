state: done
started: 2026-12-23 04:43 UTC
heartbeat: 2026-12-23 04:53 UTC
by: WWNcF5Sj
outputs: claude/app-options b819f90fe, draft PR 707

## Resume

2026-12-23 04:52 UTC: pushed b819f90fe: docs/app/README.md, docs/app/evidence/ways-into-an-app.md, docs/lines/app.md, pointer in docs/native/README.md; next: doc-link gate step, line-doc size on merged scratch tree, draft PR into claude/app-frameworks, done
2026-12-23 04:45 UTC: read app-frameworks/app-shell-options/candidate-discovery/native-parts, module inventory counted at 67bb35c3d; sources being fetched; next: write docs/app/README.md + docs/app/evidence/ways-into-an-app.md, docs/lines/app.md, one pointer line in docs/native/README.md
2026-12-23 04:43 UTC: branch claude/app-options from claude/app-frameworks 67bb35c3d pushed, nothing written yet; next: read docs/native evidence, client module inventory, sources, write docs/app/README.md + docs/app/evidence/<question>.md
2026-12-23 04:43 UTC: claimed. Next: the brief.

## Result

docs/app/README.md and docs/app/evidence/ways-into-an-app.md on claude/app-options at b819f90fe (from claude/app-frameworks 67bb35c3d), draft PR 707; docs/lines/app.md new, one pointer line in docs/native/README.md.
Sources: O1-O50, platform and framework pages and Chromium source at HEAD, fetched 2026-12-23, each quote matched against the fetched text (curl; Apple through its documentation JSON). Theory, derived, measured, not found labelled.
Goal stated with what shows it met (5 conditions) and what is not asked. Client by module at 67bb35c3d: ~2 500 lines of planning, download and view logic run outside a browser with stand-ins; ~3 400 (transport, decoder glue, painter, screens) are replaced.
Page kept: loopback; iOS scheme streams (source); Android ArrayBuffer messages (WebView 116+), shared memory (alpha); iOS messages carry no binary. Android WebView HTTP/3 fetch: Chromium enables QUIC migration on Android by default but a header says "not on WebView" -> re-opened; WebView's WebTransport client has no migration code (derived).
No web view: React Native (planning JS kept; no production WebAssembly; generated Rust binding "not for production"), Flutter, Compose, .NET MAUI, full Rust (iOS toolkits preview). Nothing eliminated.
Earlier claims marked: Tauri's "phones and computers" reason moot; MAUI/RN "no Linux" moot; Slint iOS re-open (tech-preview); WebView fetch migration re-open; the rest hold.
Trials fixed: no-socket (adds: server sees a move or a new handshake for the WebView fetch); React Native (lines untouched per module, binding chosen, frames never in JS). Third worth its cost: the browser viewer with frames held ahead across an emulated change.
No defect found needing a fix row: the open question goes to the queued no-socket trial. check_links: 3 unresolved, all the base's own; line docs in size; comment budget ok; full gate not run (docs only).
Fixtures and limits: read only; no build, emulator, phone or lab host; Chromium at HEAD, unpinned; WebView field trials not read.
In plain words: the viewer can go into an app two ways. Keep the web page as it is and change only how frames reach it (through a small network part in the app, or with no socket: the app answering the page on iPhone, binary messages or shared memory on Android); or drop the web view and rewrite the screens, where React Native alone keeps about 2 500 lines of our planning code and every framework keeps our Rust. On Android the web view's own HTTP/3 might carry a connection across a Wi-Fi switch with no native part at all, but Chromium's source says both yes and no, so a test decides. Nothing is ruled out.
Owner: the bar on a change (the browser's wait, or none while reading forward); whether an alpha Android API or a not-for-production binding may be built on; the iOS start-up guard (asked in ios-shell.md); which family to carry on after the trials.
