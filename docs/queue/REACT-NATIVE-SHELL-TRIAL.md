state: done
started: 2026-12-26 18:00 UTC
heartbeat: 2026-12-26 19:53 UTC
by: 46eiM48P
outputs: claude/shell-react-native, 748d85404, PR 1006

## Plan

Decided by the brief: a packing of route A; `docs/app/evidence/shell-react-native.md` §6 is the build, corrected where the build contradicts it.
1. Base: the plain shells of `claude/page-whole-iphone` (Android `lab/page-whole/android`, iOS `lab/page-whole/ios`, the in-app relay `lab/loopback-relay`), checked out by CI beside this branch, unchanged; RN 0.81.6 scaffold from `lab/rn-app` (built on CI 12-23).
2. `lab/shells/react-native`: template app, one screen `OurPage` (a ViewManager on each system wrapping the plain shell's web view setup: Android WebView on the loopback page server, iOS WKWebView with the scheme handler); the relay started in `MainApplication.onCreate` / the app delegate; Android only also `react-native-webview` as a second arm.
3. Workflow `.github/workflows/shell-react-native.yml`, push to this branch only, contents: read, pinned as gate.yml: series job, then android (plain, RN-own, RN-webview, interleaved seeded) and ios (plain, RN-own interleaved) running the plain shell's visits (fill, step, jump, cine, away and back; Android one network change), hashes vs server, painted vs decoded, the UDP socket's owner pid.
4. Options simplest first: own component vs reaching into react-native-webview; the simpler one built, the other's obstacle shown in its source (iOS: RNCWebView.mm configuration).
5. Checked by: the plain shell's verdict lines on each arm; a mutant (relay not started natively) must fail the socket-owner row.
Results section on the page, line doc, draft PR 1006 updated.

## Resume

2026-12-26 19:42 UTC: 19:42 UTC: run 3 (51997414594) android job running; local: run 2 rows, results, README staged; next: touch rows, push, line doc, PR 1006 body, done
2026-12-26 19:32 UTC: 19:32 UTC: run 2 (51991751345) rows staged locally, §Trial results and README lines drafted (not pushed: a push now would cancel run 3); run 3 (51997414594, Android touch, 16d37cba2) running; fix row REACT-NATIVE-SHELL-TRIAL-FIX + review appended (166b7d8c4); next: run 3's touch rows, then push all, line doc, PR 1006 body, done
2026-12-26 19:10 UTC: 19:10 UTC: run 51991751345 android done (all equal; touch inconclusive: swipe went up from slice 1, in both arms); local commit 16d37cba2 (swipe down) [android] held unpushed until the run's ios job ends (concurrency cancels); next: push it, rows of both runs, §Trial results
2026-12-26 18:51 UTC: 18:51 UTC: run 51991751345 at b83920a3f running (android in visits, ios queued for a runner); next: its rows into docs/app/evidence/shell-react-native/run-51991751345-b83920a3f, then §Trial results, README route A line and results row, line doc, PR 1006 body
2026-12-26 18:43 UTC: 18:43 UTC: run 51987803708 (646328f10) green on both, every check equal to the plain shell's, rows at 6b3c0aad3 in docs/app/evidence/shell-react-native/run-51987803708-646328f10; touch visit and two fixes pushed b83920a3f; next: read the run at b83920a3f, commit its rows, write §Trial results, PR 1006 body, line doc
2026-12-26 18:23 UTC: 18:23 UTC: run 51987803708 at 646328f10: series done, both jobs in their visits step; next: when it ends, download artifacts shell-react-native-android/-ios into docs/app/evidence/shell-react-native/run-51987803708/, read rows, write §Trial results
2026-12-26 18:11 UTC: 18:11 UTC: protocol 3ef0df47c, app and workflow 646328f10 pushed on claude/shell-react-native; next: read the shell-react-native workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/shell-react-native), fix build failures, then rows into docs/app/evidence/shell-react-native/ and §Trial results
2026-12-26 18:00 UTC: claimed. Next: the brief.

## Result

Done 12-26: React Native's trial on `claude/shell-react-native` at `748d85404`, draft PR 1006 (body updated); protocol `3ef0df47c` pushed before the first counted run; `lab/shells/react-native` and `shell-react-native.yml`; raw rows of runs 51987803708, 51991751345 and 51997414594 under `docs/app/evidence/shell-react-native/`.
Measured (API 36 emulator, iOS 18.6 simulator, demo `dbts_a1`, behaviour only): a React Native 0.81.6 app with our own web view component `OurPage` and the plain shell's relay compiled in, interleaved with the plain shell, two rounds in each run.
* Every check matched the plain shell's: fill 56 of 56 exact with read-backs equal (12 visits on Android, 8 on iOS), cine, return after 60 s away, Android's Wi-Fi off and on, touches on Android (10 to 13 frames fetched by one finger).
* The QUIC UDP socket was in the app's own process each time and gone after the app stopped. On iOS the relay started before React Native, every visit.
* Size: 21.99 MB against 6.09 MB on Android, 18.8 MB against 3.3 MB on iOS.
* Defect found: one iOS React Native visit of eight painted at 1179×2277 instead of 1179×1998, still exact. Theory: the web view is made before React Native sets its frame. REACT-NATIVE-SHELL-TRIAL-FIX and its review are appended.
* Its own question: our component is simpler; react-native-webview needs three subclasses on Android and has no adapted custom path on iOS (its docs, quoted).
Not run: iOS touches; any time or memory on a phone.
Gate: `--quick` stopped at its prerequisites (no WASM build); nothing was installed; CI's gate did not run. The branch merges cleanly onto `claude/app-docs-gather`, and its line docs are within size.
In plain words: we built the viewer inside a React Native app on both phone systems and ran it beside the plain app. It behaved the same: every image exact, playback, coming back after leaving the app, a Wi-Fi change, finger scrolling, and our connection living inside the app. The cost is an app three and a half to six times larger plus React Native's upgrades. One iPhone run laid the picture out at a different size once; a small fix is queued.
Owner: React Native is viable for route A; whether to use it depends only on wanting screens beside the page (sign-in, lists, settings) written once for both phones.
