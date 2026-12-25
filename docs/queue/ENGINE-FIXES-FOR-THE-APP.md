state: done
started: 2026-12-25 15:45 UTC
heartbeat: 2026-12-25 16:43 UTC
by: BeqaYp8u
outputs: claude/engine-fixes-for-the-app 9ae84c806, PR 897; page docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md on claude/work-ledger

## Resume

2026-12-25 16:38 UTC: 16:38 rerun 51813380560 in progress; next: rows, verdict, the iOS 27 row
2026-12-25 16:18 UTC: Setup run 51809960758 not counted (amendment ab3bdeea4 on the ledger page); rerun 51813380560 at c6e40c2bc in progress; next: its rows, verdict, then append the iOS 27 simulator row (the hold follows Safari's WebKit 625, apps on macOS 26 carry 624)
2026-12-25 16:17 UTC: 16:17 run 51809960758 still in its rounds; next: artifacts, rows, verdict
2026-12-25 15:56 UTC: Run 51809960758 (mac-paint-steps, eb49102a6) in its rounds step on macos-15 and macos-26; next: download artifacts, commit rows, verdict into page.md; if it voids, fix the harness and rerun (setup, not counted)
2026-12-25 15:51 UTC: Run code pushed claude/engine-fixes-for-the-app eb49102a6 (protocol 704f6ae56 before it); waiting on workflow mac-paint-steps; next: read artifacts, commit rows under lab/devices/features-probe/rows/, verdict into page.md
2026-12-25 15:49 UTC: Page and protocol pushed at 704f6ae56 (claude/work-ledger docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md); next: claude/engine-fixes-for-the-app from release-v0 851d5130c, mac shell probe + mac-paint-steps workflow, counted run
2026-12-25 15:47 UTC: Claimed 15:45; reading the engine items' status files and PRs; next: docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md (list, verdicts, macOS WKWebView protocol) pushed on claude/work-ledger, then the run on claude/engine-fixes-for-the-app
2026-12-25 15:45 UTC: claimed. Next: the brief.

## Result

Done. The page is `docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md` on this branch. It lists 15 items for engines other than Chromium, with who meets each, the evidence and a verdict. Go on: the start-loss re-dial (PR 736), the restore and its docs, PRs 843, 838, 841/855, 828 and 887, and the old WebView's limits. Wait: the bitmap hand-off (PR 796), T9's recycling, the Safari hold research, Firefox reruns. Nothing dropped.
The macOS gap was run. The protocol was pushed at `704f6ae56` and amended at `ab3bdeea4` after setup run 51809960758 (not counted). The counted run is 51813380560 at `c6e40c2bc`, on `claude/engine-fixes-for-the-app`, draft PR 897 into `claude/release-v0`.
Measured, on the macos-15 (15.8.3) and macos-26 (26.7.3) runners: WKWebView in a macOS app never held, in 24 of 24 rounds, with a longest view-worker silence of 0.74 s and every step painted. Safari 27.2 held in 12 of 12, at 15.03–15.54 s, and painted 2 of 7 steps.
Measured: Safari's GPU process runs from its staged WebKit (7625.2.8.18). The app's runs from the system's WebKit: 621.3 on macOS 15, 624.5 on macOS 26. On macOS 15 the app has no WebTransport and the page ran on its WebSocket, exact in 12 of 12.
Derived: the hold has only been seen on WebKit 625, and apps get WebKit 625 with iOS 27. Appended IOS-27-PAINT-STEPS (Protocol 4 on the iOS 27.2 simulator) and its review.
Fixtures and limits: GitHub's virtual machines with virtual GPUs, one Safari and one system WebKit per image, an 80-frame grey series on loopback. Behaviour only, nothing of a real Mac.
Gate: it stops at its prerequisites here (no WASM client build). The comment budget passes, the links show the base's same 3, and the shell and Python syntax checks pass. CI did not run. The native line doc is 12 125 bytes.
For the owner, in plain words: most of our fixes for other browsers either help every browser or matter only to Safari, Firefox or the Android web view. The big Safari freeze (about 15 s per picture on the test Macs) did not happen in a Mac app's built-in web view on the same machines. That is because Safari 27.2 brings its own newer WebKit, and apps use the system's older one. So the Safari-only fix (PR 796) can wait. The next iPhone and Mac systems give apps that newer WebKit, so the iOS 27 simulator is tested next, and if it freezes there, the fix is needed for the app.
Owner: nothing new. PR 796's form A or B waits on IOS-27-PAINT-STEPS.
