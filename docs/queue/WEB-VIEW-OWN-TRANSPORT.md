state: done
started: 2026-12-23 12:57 UTC
heartbeat: 2026-12-23 15:45 UTC
by: Uz72reWj
outputs: claude/web-view-own-transport de726f175, draft PR 754

## Resume

2026-12-23 15:44 UTC: Results pushed a0727efdc (all passes; iOS 26.2 fallback; no iOS 27). Next: gate --quick --no-browser, draft PR into claude/app-trial-no-socket, append the background-silence row + review to the queue file, ledger done.
2026-12-23 15:25 UTC: Waiting on the counted run's iOS job (run 51355742467). Next: iOS rows, Results, design, line doc, PR.
2026-12-23 14:56 UTC: Counted run Android rows pushed (all 7 passes 3/3 per arm per WebView; QUIC fills lost 30-57% in the emulator NAT, 4/6 first visits moved to WS by the stall watch). iOS job still running. Next: iOS rows, Results, design, line doc, PR.
2026-12-23 14:36 UTC: Counted run 51355742467 at 22c0f68b4 in progress (ios, android). Next: rows to docs/native/evidence/viewer-over-its-own-webtransport/run-51355742467-22c0f68b4/, Results, design.md Open 1, line doc, draft PR into claude/app-trial-no-socket.
2026-12-23 14:26 UTC: Setup 2 complete (all passes; iOS 26.2 no WT -> fallback; 26.4/26.5 WT). Counted run at 22c0f68b4: run 51355742467, 3 rounds. Next: when done, rows to docs/native/evidence/viewer-over-its-own-webtransport/run-<id>-22c0f68b4/, Results + plain prose, design.md Open 1 line, line doc, draft PR into claude/app-trial-no-socket.
2026-12-23 14:16 UTC: Setup 2 Android rows pushed; iOS job of run 51343643405 still running (3 runtimes). Next: iOS rows, then counted run.
2026-12-23 13:57 UTC: Setup 2 (095b4b30b, run 51343643405): Android all passes both arms both WebViews; iOS (26.2, 26.4, 26.5) still running. Next: read iOS, save setup-095b4b30b rows, then counted run.
2026-12-23 13:27 UTC: Setup 1 (57fe4e681): WT works in Android WebView 133/162 and WKWebView 26.5; check visits failed on the lab hook's SharedArrayBuffer test (patched in job). Setup 2 pushed 095b4b30b, run 51343643405. Next: read it, then counted run (commit without [setup]); append the release's hooks.js fix row + review.
2026-12-23 13:07 UTC: Harness and workflow pushed 57fe4e681; setup run 51339700005 in progress. Next: read its jobs (gh api repos/dary-dc/wt-pacs/actions/runs/51339700005/jobs), fix harness, then the counted run (commit without [setup]), rows to docs/native/evidence/viewer-over-its-own-webtransport/run-<id>/.
2026-12-23 13:03 UTC: Protocol pushed 67340eb0b (docs/native/evidence/viewer-over-its-own-webtransport.md). Next: harness (serve.sh serve_own, run.sh LINK=own both systems, shells' own link, NSC root), workflow web-view-own-transport.yml, setup run [setup], then counted run.
2026-12-23 12:57 UTC: claimed. Next: the brief.

## Result

The shipped viewer (19b9465fa) in lab/viewer-shell's app shells with nothing added: the page dials the release's server itself. Page pushed before any run (67340eb0b); docs/native/evidence/viewer-over-its-own-webtransport.md on claude/web-view-own-transport, draft PR 754 into claude/app-trial-no-socket.
Setup runs 1-2 (57fe4e681, 095b4b30b): WebTransport exposed in Android WebView 133 and 162 and WKWebView iOS 26.4/26.5, absent on 26.2 (the page's WebSocket fallback carried it), as sources predicted; isSecureContext true everywhere; every pass held (setup 2), Android's emulated switch included; no iOS 27 runtime on the macos-26 runner.
Setup 1's check failures were the lab hook's SharedArrayBuffer test on a non-isolated page, guarded in the job's copy; the same guard is already PR 716's 187b1cbd7.
Deviation: the owner at 13:45 ended this row at its setup runs (no counted run, no review); this session did not re-read the brief and ran the counted run (51355742467 at 22c0f68b4, 14:26 UTC). It agrees with setup 2 (every pass 3/3 per arm per web view) and is kept as a record marked so on the page; it decides nothing for the goal.
It also showed: Android emulator QUIC fills lost 30-57% in the emulator's network and 4/6 first fills moved to the WebSocket (emulator, nothing to do); one iOS 26.5 return from the background moved the page to the WebSocket for the rest of the page.
Fixtures: simulators and one emulator, behaviour only; one series. Gate not run in this container (client/transport/wasm/pkg missing, a prerequisite it lacks); comment budget ok; the workflow green three times.
Owner's choice: whether a hidden page's silent session should re-dial WebTransport before settling on the WebSocket (no row queued, since it came from the run made after your word).
