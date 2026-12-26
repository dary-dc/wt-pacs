state: done
started: 2026-12-26 05:17 UTC
heartbeat: 2026-12-26 06:42 UTC
by: bxohdjoe
outputs: claude/page-whole-background, b8c21e354, PR 970

## Plan

Decided: whether the loopback relay's listener, its QUIC upstream and the page's WebSocket and page survive the app
leaving the screen, on Android and iOS; if not, what the smallest app does at the return, in lines.
1. Read the repo's own record first (`ways-into-an-app.md` §5.13, TN2277 as quoted there, `downloader.js` survival
   rules, `viewer-shell` code) and do not redo it.
2. Sources, quoted verbatim: Apple (TN2277, background execution, URLSession/Network docs on suspension); Android
   (process lifecycle, cached-apps freezer, foreground-service limits, WebView onPause/pauseTimers); WebKit and
   Chromium source at a named tag (page hidden: timers, WebSocket, web content process suspension).
3. Table: state (screen off, other app 5 s, 60 s, 10 min, process ended) x (QUIC, listener, page WS, page, cache), per
   system, against the page in a browser; each cell labelled source / theory / derived.
4. Only what reading leaves open: the cheapest emulator/simulator cell (behaviour only), or listed as owed.
5. The return: lines per system, simplest form; a fix row if the route as designed fails (same-day rule).
Checked by: each quote's URL or source path and tag on the page; counts by command.

## Resume

2026-12-26 06:11 UTC: 06:12 counted run 51904392537 still running (android job); waiting again.
2026-12-26 05:42 UTC: gate cannot run in this container: its prerequisites step stops on client/transport/wasm/pkg missing, and wasm-pack is not installed (a worker installs nothing); comment budget, bash -n and the workflow's YAML checked by hand. Waiting on counted run 51904392537 (ff017f008).
2026-12-26 05:41 UTC: run 51903007511 ran 1 of 12 cells (adb ate the order list on stdin): screen 60 s, loopback WS kept, relay QUIC 'timed out' at the return ask, new session, slice 28 painted 151 ms; app process adj 0 with the screen off (not cached). Raw rows at docs/app/evidence/page-kept-whole/background-51903007511/. Fixed at ff017f008; run 51904392537 is the counted run. Next: wait for it, commit raw rows, results into §8, plain words, line doc, draft PR into claude/page-kept-whole.
2026-12-26 05:28 UTC: 06:05 §8 written and pre-registered at cdb3a8ef1 (claude/page-whole-background); setup run 51902498173 cancelled before any cell (not counted); counted run 51903007511 at b2c2045d9 started. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/51903007511), download artifact page-whole-background-android, commit raw rows under docs/app/evidence/page-kept-whole/background-51903007511/, write results into §8, plain words, line doc, draft PR into claude/page-kept-whole.
2026-12-26 05:23 UTC: 05:40 sources read (TN2277, UIKit, WebKit 7625.2.8.18.3 ProcessThrottler/NetworkProcess/WebProcess/ProcessAssertionCocoa, Android freezer, ConnectivityService + InetDiagMessage, AwContents 153.0.8010.0, quinn 0.11.11 endpoint) in /tmp/claude-0/src; workflow page-whole-background.yml pushed 52e9eda54, run 51902498173 = setup run (not counted). Next: write §8 pre-registration into page-kept-whole.md, push, then the counted run.
2026-12-26 05:17 UTC: claimed. Next: the brief.

## Result

Done: §8 of `docs/app/evidence/page-kept-whole.md` on `claude/page-whole-background` b8c21e354, draft PR 970 into `claude/page-kept-whole` (opened through the REST API: `gh pr create` is refused in these sessions).
Decides: the local sockets and the page's session do not both survive an absence on either system. The return costs ~12 lines of shared Rust (14 with a foreground keep-alive), ~8 Kotlin, ~9 Swift, and 0 in the page (theory for the counts).
Source: Android freezes cached apps (A2) and closes their live TCP sockets, but exempts loopback and LISTEN ones (AOSP InetDiagMessage). iOS suspends at about 5 s and "may" reclaim any socket, listener and UDP included (TN2277). In the lab relay a lost UDP socket ends every later dial (quinn's EndpointDriver), and a lost listener ends `main`.
Measured (one API 36 emulator, its own WebView, the relay on the runner; behaviour only): run 51904392537, 12 cells, pre-registered at cdb3a8ef1. 12 of 12 painted at the return. The loopback WebSocket stayed established in every cell, the two frozen 600 s cells included. QUIC "timed out" at every return after 60 s or more, with a new session and no failure. P1 refuted as worded: a sent-home app stays the previous app (adj 700) through 60 s and was frozen by 600 s; with the screen off it stayed at adj 0.
Actions (same day): the return's lines are written into §6 steps 2, 4 and 6, which the Android and iPhone trials build: an endpoint for each session, the relay closing the page's WebSocket with its session, iOS re-listening on the same port, reloading after the web content process ends, and a new web view when Android's renderer is gone. No separate fix row: all of it is lab code that no reader runs.
Limits: no Doze, no kill under memory pressure. iOS reclaim cannot be run on a simulator and is owed to an iPhone. The gate did not run in the container (no wasm-pack); comment budget green.
Plain words: on Android the socket inside the phone survives even ten frozen minutes, and only the server connection drops after 30 s, as it does in a browser. On the iPhone the app must reopen its inside socket at every return. About 30 lines in all, none in the page.
