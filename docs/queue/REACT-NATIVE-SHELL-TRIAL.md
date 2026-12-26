state: started
started: 2026-12-26 18:00 UTC
heartbeat: 2026-12-26 19:42 UTC
by: 46eiM48P
outputs: claude/shell-react-native, 16d37cba2, PR 1006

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
