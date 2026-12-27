state: done
started: 2026-12-27 15:17 UTC
heartbeat: 2026-12-27 15:21 UTC
by: RQxf9iEC
outputs: claude/features-apple-quic-moves, 5a13826999, PR 1068

## Resume

2026-12-27 15:20 UTC: pages and line doc pushed; next: gate, draft PR into claude/app-docs-gather, done
2026-12-27 15:19 UTC: features-by-theory corrected at ec435529a6; next: README, rewrite-with-chosen-quic, chosen-quic-webtransport, 26.4 pages, line doc, PR
2026-12-27 15:17 UTC: sources opened 15:20 (WWDC22 10078 sample 6:29, HttpEngine.Builder addQuicHint, MDN BCD webview_ios mirror, crates.io 0.4.1 2026-12-27); branch claude/features-apple-quic-moves from claude/app-docs-gather 90916d34fe, no commit yet; next: correct features-by-theory.md and the pages repeating it
2026-12-27 15:17 UTC: claimed. Next: the brief.

## Result

Done: `claude/features-apple-quic-moves` at `5a13826999`, draft PR 1068 into `claude/app-docs-gather`. Text only, each source opened 2026-12-27; nothing run.
(1) *Source*: WWDC22 10078's code at 6:29, "Enable connection migration on NWParameters for QUIC": `NWParameters.quic(alpn: ["myproto"])`, `parameters.multipathServiceType = .handover`. Corrected in place, marked *corrected 2026-12-27*: `features-by-theory.md` (l. 62, l. 120, item 6, new [p8b]), `features-native-routes.md`, `rewrite-with-chosen-quic.md` (§The answer 3 and its table), `README.md` §D. Whether it works: untried.
(2) *Source*: HttpEngine.Builder `addQuicHint`: "Note that enableHttpCache ( HTTP_CACHE_DISK ) is needed to take advantage of 0-RTT connection establishment between sessions." Added to X's 0-RTT cell and to `rewrite-with-chosen-quic.md` §4; it covers HttpEngine's own HTTP requests only, so not our server.
(3) *Source*: MDN `api/WebTransport.json`: `webview_ios` "mirror", `safari_ios` "mirror", `safari` "26.4". The six pages that give WKWebView's 26.4 now say it is MDN copying Safari's version.
(4) crates.io: 0.4.1 is out (2026-12-27). Each `web-transport-ffi` claim now names 0.4.0; 0.4.1 is marked not read.
Check: `git grep` over `docs/app` finds "not for QUIC" only inside the two correction notes. Gate: the full gate stopped at its prerequisites (no built WASM client in the container). By hand: line docs within size (app.md 12 284 bytes); links show the base's same 3 unresolved; the personal-path check fails on the base's `lab/shells/capacitor` rows, which this PR does not touch. CI did not run.
Fixtures and limits: Apple's, Android's, MDN's and crates.io's pages as served on 2026-12-27; no device, simulator or emulator.
For the owner, in plain words: our study said Apple's own networking cannot move a QUIC connection from Wi-Fi to the mobile network without dropping it. Apple's 2022 talk shows it can, with one setting. The pages now say so, and they still say nobody here has tried it. Two smaller fixes. Android's built-in web stack can skip a round trip when it reconnects, but only for its own web requests, never to our server. The "WebTransport from iOS 26.4" figure for the in-app web view is MDN copying Safari's number, not something Apple says.
