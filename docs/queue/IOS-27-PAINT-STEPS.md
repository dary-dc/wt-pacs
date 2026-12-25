state: done
started: 2026-12-25 17:26 UTC
heartbeat: 2026-12-25 18:36 UTC
by: RbTGeLgQ
outputs: claude/engine-fixes-for-the-app 971eb5238, PR 897 (draft into claude/release-v0); page.md at work-ledger 7ad54d402

## Resume

2026-12-25 18:29 UTC: rows' runner home as ~/ (971eb5238, personal-path check); CI gate run 51828127337 on PR 897 in progress; next: read it, then ledger done
2026-12-25 18:11 UTC: results+verdict on page (work-ledger 7ad54d402); release-v0 merged in (fab29e997) and line doc trimmed to 12286 (004bf9c7b), PR 897; next: read CI gate on 004bf9c7b, then done
2026-12-25 18:09 UTC: run 51822029491 counted, rows at 76ba3d8c6: every route Passes on 27.2 and 26.5; next: results+verdict on page.md, line doc, PR, done
2026-12-25 18:03 UTC: run 51822029491 still running at 18:04 (both iOS jobs in the loads step); next: read its artifacts, commit rows to lab/devices/features-probe/rows/ios-51822029491/
2026-12-25 17:48 UTC: run 51822029491 (5a19bff71) in progress, both iOS jobs running; next: read its artifacts ios-paint-steps-iOS-27-2 / -26-5, commit rows to lab/devices/features-probe/rows/ios-51822029491/; CI gate red only on docs/lines/native.md over 12 288 (pre-existing), trim at finish
2026-12-25 17:29 UTC: protocol pushed (work-ledger a73d68f2e); code 5a19bff71 on claude/engine-fixes-for-the-app starts workflow ios-paint-steps; next: wait on the run, read out/steps.txt per runtime, commit rows to lab/devices/features-probe/rows/ios-<run>/
2026-12-25 17:27 UTC: claimed; next: pre-register on page.md (work-ledger), port ios-paint-steps.sh + workflow (macos-26 iOS 26.5, xcode-27 iOS 27.2) onto claude/engine-fixes-for-the-app from claude/app-features-by-route, scene life cycle from c7cf71495
2026-12-25 17:26 UTC: claimed. Next: the brief.

## Result

Done. Protocol pre-registered at work-ledger a73d68f2e; counted run 51822029491 (code 5a19bff71), rows at
lab/devices/features-probe/rows/ios-51822029491/ on claude/engine-fixes-for-the-app; results, verdict and the owner's
plain words in docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md (7ad54d402).
Measured: on the iOS 27.2 simulator (WebKit 8625.2.8.10.7, xcode-27, Xcode 27.3) I-app, I-net and the simulator's Safari
all Pass (longest view-worker silence 0.65 s, 0 losses, 18 of 18 rows, every frame exact, all over WebTransport); the
iOS 26.5 control on macos-26 Passes on every route too. Item 1 waits for the app on iOS 27: PR 796 is not owed to an
iPhone app on this evidence. The hold is not WebKit 625's on iOS (iOS 27.2's Safari runs 625 and Passes); every route
that held so far is Safari for macOS.
Fixtures and limits: one iPhone 16 simulator per runtime on GitHub's arm64 macOS runners; 80-frame grey series; behaviour
only, no time is a reader's, nothing of an iPhone's GPU.
Also: release-v0 merged into the branch (fab29e997), native line doc trimmed to 12 286 bytes, the rows' /Users/runner/ as
~/ (personal-path check, mac rows too). CI gate green on PR 897 (run 51828127337); the container's gate stops at its
prerequisites (no WASM client build).
Left open, for the coordinator: a Mac app's web view on macOS 27 (system WebKit 625); the xcode-27 runner (macOS 27.0.1)
could run mac-paint-steps as written. No row appended: nothing found to fix.
