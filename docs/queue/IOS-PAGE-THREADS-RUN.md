state: done
started: 2026-12-25 00:30 UTC
heartbeat: 2026-12-25 01:37 UTC
by: mpqyj3Qm
outputs: claude/ios-page-threads-run 3b64e317a, draft PR 855 into claude/ios-page-threads

## Resume

2026-12-25 01:29 UTC: 01:45: counted run 51699962146 at 2d2f57652, 90 rows, all as predicted; results 87a93de2f, line doc pushed. Next: gate, scratch-merge line-doc size step, draft PR into claude/ios-page-threads, ledger done.
2026-12-25 01:13 UTC: 01:22: protocol pushed at 2d2f57652 (docs/native/evidence/ios-shell.md last section), the counted run is that commit's (3 rounds, ~35 min). Pilots 1-2 rows committed. Next: read the run's artifacts, write Results + plain words, line doc, draft PR into claude/ios-page-threads.
2026-12-25 01:02 UTC: 01:05: pilot 1 (run 51695173733, b1fc15082): iOS 26.5 all checks ran; iOS 27.2 every launch failed (no scene life cycle, TN3187). Fix c7cf71495 pushed, pilot 2 running. Next: protocol section (draft in session scratch), then ROUNDS=3 counted run.
2026-12-25 00:36 UTC: 00:58: runners read (macos-26: iOS 26.5 WebKit 8624.2.5.10.4; xcode-27: iOS 27.2 WebKit 8625.2.8.10.7); harness b1fc15082 pushed, pilot run going. Next: pre-registered section in docs/native/evidence/ios-shell.md, then ROUNDS=3 counted run.
2026-12-25 00:31 UTC: Claimed 00:31; branch claude/ios-page-threads-run from claude/ios-page-threads 73dbc3542 (local). Next: runtime-listing pilot workflow, then the pre-registered section in docs/native/evidence/ios-shell.md, then W2/W4 arms in lab/devices/ios-shell-probe/.
2026-12-25 00:30 UTC: claimed. Next: the brief.

## Result

Protocol pushed at `2d2f57652` before the counted run (`docs/native/evidence/ios-shell.md`, last section). Runtimes, WebKit read from each `WebKit.framework/Info.plist`: iOS 26.5 `8624.2.5.10.4` (macos-26, Xcode 26.6), iOS 27.2 `8625.2.8.10.7` (xcode-27 runner, Xcode 27.1); matched to tags: 7624.2.x still reads the process's mode, 7625.2.8.10.7 carries `312800@main` and `e871a6981d58` (source quoted).
Counted run `51699962146`: 90 rows, 3 rounds, no timeout, every row as predicted; iPhone 16 simulator, behaviour only, a device owed.
* W1 holds on iOS 27.2: the app's scheme page is isolated, the memory posts and is shared, the threaded dav1d decodes 3 frames once the page defines the `SharedArrayBuffer` global (without it `av1_open` = -48).
* iOS 26.5: W1 refuted as the source predicts; W2 (loopback http page, loads without the ATS key) and W4 (wss://127.0.0.1, the navigation delegate is asked for the loopback certificate) both keep both, on 27.2 too.
* Pilots: 1 (iOS 27 SDK build never launched without the scene life cycle, TN3187; harness fixed), 2 (clean); raw rows committed, not counted.
No fix row: the start-up guard already admits an unisolated page and the product ships single-threaded decoders; a threaded build for iPhones would need the global defined on 27 and a one-thread fallback on 26, a shipping decision.
For the review (IOS-PAGE-THREADS-FIX): W4 now measured E, so W3's "dominated by W4 while W4 holds" stands on these runtimes.
Gate: --quick --no-browser --parts lab,native green (gate.log); the product part needs the WASM client build this container lacks.
In plain words: on iOS 27.2 the app's own page can share memory and decode on several threads, so the design keeps its page; on iOS 26.5 it cannot, but serving the page from the app's own loopback address, or a secure loopback connection the app vouches for, both work. Today's product needs none of it.
