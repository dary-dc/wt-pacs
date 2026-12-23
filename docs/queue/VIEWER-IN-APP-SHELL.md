state: done
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 06:20 UTC
by: YiARDsAA
outputs: claude/viewer-in-app-shell, 1451d22d2, PR 716

## Resume

2026-12-23 06:00 UTC: Cause found (derived): on appassets the decoder (nested worker) imports bypass shouldInterceptRequest. e2e6652ac: Android shell serves the page from an in-app loopback HTTP server; protocol corrected in place; candidate counted Android run now (Android only, iOS counted at 3426e7a67).
2026-12-23 05:43 UTC: Run 7: with k decoders, the k-th always crashes (both WebViews). Next run: DevTools capture of every worker's errors (devtools.mjs).
2026-12-23 05:30 UTC: Run 6 (79e5286c3): Android serves every decoder file yet decoder workers crash (plain error event) on both WebViews. 25b077967: diagnostic Android-only run, decoders 1/2/3.
2026-12-23 05:10 UTC: iOS counted: run 51244816959 at 3426e7a67, rows in docs/native/evidence/viewer-in-app-shell/run-51244816959-3426e7a67 (all hold but the cache on iOS 18.6: createWritable undefined). Android diagnosis run 51250998006 at 79e5286c3 running.
2026-12-23 04:53 UTC: Run 5: Android page loads and the check runs, but every decoder worker (spawned inside the downloader worker) crashes at start on both WebViews; 79e5286c3 logs served decoder files to tell whether nested-worker requests reach shouldInterceptRequest. Run 5's iOS job (with the createWritable probe) still running.
2026-12-23 04:33 UTC: Run 5 (51244816959 at 3426e7a67) running; Android past its first visit this time. Source found: MDN BCD createWritable safari 26.
2026-12-23 04:13 UTC: Run 3: Android 404 on index.html — relative SITE path, so no assets in APK; fixed at 3426e7a67 (OUT absolute). Runs 3,4 cancelled. Run 5 at 3426e7a67 running.
2026-12-23 04:07 UTC: Waiting on run 3's Android job (51239479863).
2026-12-23 03:48 UTC: Setup run 2: iOS all passes 3/3 on both runtimes but cache on iOS 18.6 (0/3; theory: no createWritable before WebKit 26, probe added at 6925ad8f5). Run 3 (702d8f565) Android diagnostics running; run 4 at 6925ad8f5 queued.
2026-12-23 03:38 UTC: Setup run 2: Android page never finished loading (no console, status null) on both WebViews; 702d8f565 adds navigation notes; run 3 queued behind run 2's iOS job.
2026-12-23 03:30 UTC: Setup run 2 (51235122803 at f452cea5c) running.
2026-12-23 03:11 UTC: Setup run 1 (51213315427): iOS mostly passes (rows in docs/.../setup-7229143d3); Android every visit timed out (no console). f452cea5c: Android shell logs console+status, stops an arm whose first visit never reports; iOS drive race fixed. Run 51235122803 at f452cea5c is setup run 2.
2026-12-23 02:56 UTC: Still waiting on run 51213315427's Android snapshot arm (since 02:08).
2026-12-23 02:38 UTC: Still waiting on run 51213315427's Android snapshot arm.
2026-12-23 02:19 UTC: Run 51213315427: Android stock arm done (62 min), snapshot arm running since 02:08; run 51222103952 at b3168c6d8 pending behind it.
2026-12-23 02:09 UTC: Waiting on run 51213315427's Android stock arm (in progress ~50 min); then its rows, then the queued run at b3168c6d8.
2026-12-23 01:49 UTC: b3168c6d8 pushed (iOS shell race fixed; setup rows in docs/native/evidence/viewer-in-app-shell/setup-7229143d3). Run 51213315427's Android arm still running; a new run at b3168c6d8 queues behind it. Next: Android rows, fixes, counted run.
2026-12-23 01:41 UTC: Setup run 51213315427: iOS done (first, fill, return-ask hold on both runtimes; cache read 0 on 18.6, 56 on 26.2; jump/scroll lost to a shell race, fixed locally). Android stock arm still running. Next: Android rows, fix, push, counted run.
2026-12-23 01:12 UTC: Waiting on CI run 51213315427 (series done; ios, android running). Relay test's two mutants killed.
2026-12-23 00:59 UTC: CI run 51213315427 at 7229143d3 in progress (setup run). Gate: this container lacks wasm-pack and the wasm target (gate stops at prerequisites, not installed); consumer.test.mjs fails by design (the guard relaxed on this branch). Next: read the run's jobs, fix setup failures, push, then counted run and §Results.
2026-12-23 00:56 UTC: Protocol pushed at b2b0bf444 (before any counted run); workflow at 7229143d3. Next: read the CI run (gh api actions/runs?branch=claude/viewer-in-app-shell), fix setup failures, then the counted run, results into docs/native/evidence/viewer-in-app-shell.md §Results.
2026-12-23 00:54 UTC: 187b1cbd7 pushed: lab/viewer-shell (iOS Shell.swift, Android app, serve.sh, drive.js), loopback-relay carries the opening ask (found: without it the viewer gets no frame over the relay), hooks.js SAB guard, consumer.js guard relaxed. Desktop Chromium over the relay, not isolated: all passes local. Next: android/run.sh, verdict.py, protocol page (push before CI), workflow .github/workflows/viewer-in-app-shell.yml.
2026-12-23 00:35 UTC: Claimed 00:31; branch claude/viewer-in-app-shell from release-v0 2e57ee97a (local, not pushed yet). Next: protocol page docs/native/evidence/viewer-in-app-shell.md, lab/viewer-shell/ (iOS swiftc app, Android gradle app, site.sh, run scripts), workflow viewer-in-app-shell.yml; demo series dbts_a1 built in CI by scripts/demo-series.sh.
2026-12-23 00:31 UTC: claimed. Next: the brief.

## Result

The shipped viewer page (start-up guard relaxed on the branch only) ran in WKWebView on the iOS simulator (18.6, 26.2) and in an Android WebView on one emulator (133, 162) over lab/loopback-relay: `docs/native/evidence/viewer-in-app-shell.md` on `claude/viewer-in-app-shell` at 1451d22d2, draft PR 716 into `claude/release-v0`. Protocol pushed at b2b0bf444 before any run.
Counted: iOS run 51244816959 at 3426e7a67; Android run 51261537959 at e2e6652ac. Fixture: dbts_a1 exact HTJ2K, 56 frames; behaviour only, no time is a phone's.
Hold on every system, 3 of 3: first frame, jump, scroll, back from the background then a frame asked. Fill exact (56/56 by digest) everywhere.
Fail, cause named: iOS 18.6 keeps no cache across relaunch (createWritable undefined; MDN BCD: Safari 26); the emulator's paint is 1 level off the CPU reference (its GL translator, theory; iOS and desktop 0); on Android the page cannot be served via shouldInterceptRequest (a nested worker's imports bypass it), so the shell serves it over loopback.
Found and fixed in lab: the relay dropped the opening ask (the viewer got no frame); the check's hooks named SharedArrayBuffer unguarded. Mutants of the relay test killed.
No fix row appended: each remaining cost is a product choice for the owner or needs a phone (the off-by-one paint: a phone's viewer check decides).
Gate: not run whole here (no wasm-pack or wasm target in the container); consumer.test.mjs fails on this branch by design (the guard).
Owner: may the client's start-up check drop its isolation requirement for app shells (iOS needs it)? Should the cache gain a createSyncAccessHandle path for iOS below 26, or accept no cache there?
