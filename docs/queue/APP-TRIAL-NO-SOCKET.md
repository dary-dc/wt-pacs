state: done
started: 2026-12-23 06:38 UTC
heartbeat: 2026-12-23 10:01 UTC
by: 2b1uu9gc
outputs: claude/app-trial-no-socket ce32f9143, draft PR 735; START-LOSS-REDIAL(+REVIEW) appended

## Resume

2026-12-23 10:00 UTC: done with draft PR 735 (claude/app-trial-no-socket ce32f9143 into claude/viewer-in-app-shell), START-LOSS-REDIAL(+REVIEW) appended; next: ledger done
2026-12-23 09:58 UTC: results pushed at 8c0871b3a (docs/native/evidence/viewer-without-socket.md); next: append START-LOSS-REDIAL(+REVIEW) to the queue file, scratch-merge line-doc size check onto claude/viewer-in-app-shell, draft PR, ledger done
2026-12-23 09:30 UTC: counted run 51294237620 at 12065d4d1 in progress (h3, ios, android); next: rows to docs/native/evidence/viewer-without-socket/run-51294237620-12065d4d1/, results, verdict, line doc, draft PR into claude/viewer-in-app-shell
2026-12-23 09:08 UTC: counted run started by 12065d4d1 (named in the page at that commit); setup h3: WebView GET moved 4/4 per WebView. Next: wait for the run (scratchpad waitrun.sh 12065d4d1), commit rows under viewer-without-socket/run-<id>-12065d4d1, results, verdict, line doc, PR
2026-12-23 08:51 UTC: setup run 51286170886 (b0edbd933): every link holds its passes in 1 round (iOS scheme 18.6/26.2, Android messages 133/162, shared 162; shared not offered on 133); h3 arm: ERR_INTERNET_DISCONNECTED at WebView's QUIC socket, ACCESS_NETWORK_STATE added; setup run at 34361095d for h3; then counted run (named in the page first)
2026-12-23 08:25 UTC: setup run 51280321799 read: iOS scheme and Android messages hold; 162 throws 'Posting SharedArrayBuffer over MessagePort is not supported' (logcat), so the ring now goes to the window and beside the port; h3 arm: WebView fetch never reaches the lab GET (net log now absolute). Setup run at b0edbd933
2026-12-23 07:52 UTC: setup run 1 read: iOS scheme holds every pass on 18.6/26.2 but 18.6's cache (as before); fixed an iOS stale-file race; setup run at 797c4485c next; then counted run without [setup]
2026-12-23 07:39 UTC: setup run 1 read: android messages hold every pass on 133 and 162, change re-dials and paints; shared not offered on 133 (NPE masked it, fixed), 162 not run (port in use, fixed); setup run at 461f717a8 queued; ios setup result pending in run 51273984053
2026-12-23 07:37 UTC: setup run 51273984053 at 00ccbde2a: h3 job failed (WebView fetch to 10.0.2.2:4443 'Failed to fetch'; flags read), android/ios running; local fix to h3_switch.sh (cert off, net log) unpushed; next: read android/ios, push fixes
2026-12-23 07:15 UTC: setup run 2 at 00ccbde2a (Kotlin fix); next: read it (scratchpad waitrun), fix, then counted run without [setup]
2026-12-23 07:04 UTC: setup run at e8ade2cfa (ios scheme, android messages/shared + change, h3 WebView job); next: read that run, fix, then counted run without [setup]
2026-12-23 07:02 UTC: carrier+shells+workflow pushed cbfafb4b7 (setup run, 1 round); next: read the run of .github/workflows/app-trial-no-socket.yml at cbfafb4b7, fix, then the counted run (no [setup])
2026-12-23 06:44 UTC: protocol pushed 80ffabd29 on claude/app-trial-no-socket (docs/native/evidence/viewer-without-socket.md); next: carrier client/transport/ts/app-session.ts, shells' scheme/port links, workflow app-trial-no-socket.yml
2026-12-23 06:38 UTC: claimed. Next: the brief.

## Result

The viewer in the app shells with no socket between page and app: `docs/native/evidence/viewer-without-socket.md` on `claude/app-trial-no-socket` at ce32f9143, draft PR 735 into `claude/viewer-in-app-shell`. Protocol pushed at 80ffabd29 before any run; counted run 51294237620 at 12065d4d1, named before it started.
Built: one carrier `client/transport/ts/app-session.ts` (197 lines) behind TransportSession, 16 lines elsewhere in the page; the shells' native side (iOS scheme, Android port and shared memory) bridging to the relay stand-in; the contract's clauses on each link (73/73 each), mutants of the carrier killed.
Measured, behaviour only (iOS 18.6/26.2 simulators; one Android 16 emulator, WebViews 133 and 162; dbts_a1, 56 frames): every pass held 3 of 3 on the iOS scheme and Android messages (both WebViews) and shared memory (162), as over the socket (iOS 18.6's cache aside). Shared memory is not offered on 133 and, on 162, only through postWebMessage to the window (a port refuses it, measured).
Across an emulated Wi-Fi drop and return (Android): the app's socket to the relay died, the page dialled again through the same port, the asked slices painted, 8 of 9. The miss: a change 0.6 s after the first dial ended the page ("the downloader failed to start"), a start-up defect not of the links: fix row START-LOSS-REDIAL and its review appended.
The WebView's own HTTP/3 GET (frames-over-http3's fetch-fill, lab path) moved at 20 of 20 switches on each of 133 and 162, once the app held ACCESS_NETWORK_STATE (without it the QUIC socket never connected, ERR_INTERNET_DISCONNECTED).
Copies of a frame (derived): scheme and messages at least 3, shared memory 3. Phone times quoted from local-link-cost.md §6 (one S23): no link binds.
Not run here: the whole gate (no wasm-pack); a phone; an iPhone's times; a switch on iOS. The run on the merge of claude/viewer-in-app-shell (51303953747) is not counted.
In plain words: the viewer works inside the apps with the hidden local network link replaced by the apps answering the page themselves (iPhone) or a private message channel (Android), exactly as before, and on Android it reconnects after a Wi-Fi to mobile switch; the one failure is our viewer giving up if the network changes in its first second, now queued for a fix. Android's web view by itself also keeps its HTTP/3 download alive across a network change.
Owner: which link a product app would use (iOS has only the scheme; Android messages from WebView 116, shared memory only on the newest WebView and from an alpha library), and whether Android's own HTTP/3, which moves with no app code, is preferred there.
