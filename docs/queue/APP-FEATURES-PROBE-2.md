state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 02:24 UTC
by: pe3iKSnZ
outputs: claude/app-features-by-route, 80ced4531, PR 838

## Resume

2026-12-25 02:23 UTC: 02:45 results and verdict pushed 80ced4531; next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/APP-FEATURES-PROBE-2/gate.log), line-doc size on the target, draft PR, follow-up rows commit, done
2026-12-25 02:05 UTC: 02:15 run 51706396155 (7c4304892, listed-origin arm) running; follow-up rows APP-ORIGIN-LISTED, WKWEBVIEW-PAINT-STEPS, OLD-WEBVIEW-SLIDER drafted in /tmp/wt-ledger, uncommitted; features-by-route.md §7 edited, uncommitted
2026-12-25 02:04 UTC: 02:06 results 2, 3 written (run 51702958574, cb0f0c507); listed-origin arm pushed; next: its run's artifact into probe/<run>/, a dated Results section, then §7/§3 cells, line doc, follow-up rows
2026-12-25 02:03 UTC: 02:05 results 2, 3 written (run 51702958574); listed-origin arm pre-registered and pushed; next: its run's artifact into probe/<run>/, a dated Results section, then §7/§3 cells, line doc, follow-up rows
2026-12-25 01:42 UTC: 02:00 run 51702958574 in progress (1ac5d469f); waiting; then artifacts into docs/app/evidence/features-by-route/probe/51702958574/, §Results 2 and 3, follow-up row for items 11 and 13
2026-12-25 01:37 UTC: 01:50 counted run 51702958574 (1ac5d469f, protocols 2, 3; earlier ones cancelled as superseded setup); app-features-probe 51701987892 (40623f45b) left running as the ios.sh refactor's check; next: artifacts, results
2026-12-25 01:36 UTC: 01:47 setup run 51701988023 failed to build (TCP_USER_TIMEOUT on macOS), fixed 5f1cca602, amendment in probe.md; counted run 51702851164 (protocols 2, 3); next: its artifact into probe/51702851164/, results; follow-up row for items 11, 13
2026-12-25 01:35 UTC: 01:35 protocol 3 (Lockdown) df867b9a9, its tools ded7ccb6f; runs 51701988023 (40623f45b, protocol 2) and the next (ded7ccb6f, protocols 2+3) of wkwebview-webtransport.yml; next: download artifacts into docs/app/evidence/features-by-route/probe/<run>/webtransport/, write results; items 11, 13 to a follow-up row
2026-12-25 01:29 UTC: 01:30 tools pushed 40623f45b (wkwebview-webtransport.yml; local Chromium check: all three arms exact). Next: read the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-features-by-route), copy its artifact to probe/<run>/webtransport/, write §Results 2; then part (2) items 11-13
2026-12-25 01:23 UTC: 02:00 protocol 2 pre-registered ebe144246 (probe.md §Protocol 2); next: wt_server.py --max-sessions + settings log, features.js series case, ios-webtransport.sh, new workflow wkwebview-webtransport.yml; push, wait for the run
2026-12-25 01:20 UTC: 01:40 claimed; read WebKit 7624.5.3.10.4 NetworkTransportSessionCocoa.mm (SETTINGS live in closed Network.framework), IETF drafts 02-15, aioquic 1.2.0 and wtransport 0.7.2 SETTINGS; next: pre-register §Protocol 2 in probe.md on claude/app-features-by-route, then the series-server + settings arms in app-features-probe.yml
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

WebTransport in WKWebView, iOS 26.5 simulator (runs 51702958574, 51706396155; protocol ebe144246, amended before each run): our series-server carries 32 frames of 1 MiB exactly, by serverCertificateHashes, from I-net, from I-app (probe://) and in Safari, 3 of 3, once the server lists the app scheme's origin; with no --allow-origin it refuses probe://app ("origin not allowed") and the page sees an empty WebTransportError.
The first run's refusal was the stand-in's: aioquic 1.2.0 sends no max-sessions setting; Network.framework sends draft -07's 0xc671706a and -13's 0x14e9cd29, completes TLS, cancels its request (0x10c) and closes (0x100); aioquic with 0xc671706a added carries 32 MiB everywhere.
Lockdown Mode (item 12), set on the web view: no WebAssembly, WebGL2, WebTransport, VideoDecoder or IndexedDB, both origins, 3 of 3; the viewer cannot run there on any route that keeps the page.
WebKit quotes re-read at WebKit-7624.2.5.10.5 (the runtime's WebKit is 8624.2.5.10.4, no such tag published).
Not run: item 11 (needs its own harness in the shell probe) and item 13 (no x86_64 WebView 120-123 in Chromium's snapshots): WKWEBVIEW-PAINT-STEPS and OLD-WEBVIEW-SLIDER appended with reviews; APP-ORIGIN-LISTED appended (the app origin's row in WIRE.md, no code change).
Fixtures: macos-26 runner, Xcode 26.6, iOS 26.5 (23F77), iPhone 16, servers on the Mac; behaviour only, no iPhone time, no iOS 27.
Gate: scripts/gate.sh stops at its prerequisites in this container (no wasm-pack, no wasm32 target: not installed, by the procedure); the line-doc size and comment budget pass on a scratch merge onto claude/app-options; CI's gate did not run. app-features-probe 51706396130 (the ios.sh refactor on the first protocol): Android green, iOS still running at the end, not read.
Owner: whether an app build starts the server with its scheme's origin listed (the only way I-app works today), and whether readers in Lockdown Mode need a native viewer.
