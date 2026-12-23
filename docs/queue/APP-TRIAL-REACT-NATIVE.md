state: done
started: 2026-12-23 05:14 UTC
heartbeat: 2026-12-23 06:49 UTC
by: 13fSgzSa
outputs: claude/app-trial-react-native e6a551666, draft PR 720

## Resume

2026-12-23 06:28 UTC: 2026-12-23 06:28 UTC: run 51261685419 (041ea5df5): Android 4/4 visits pass 1-4 and the change (2 re-dials each), iOS 2/2 plain pass 1-4; screen check differed under the status bar. Pushed c005a4c5b (view below the status bar) for the counted run; next: its artifacts into docs/native/evidence/react-native-app/, Results, line doc, draft PR into claude/release-v0
2026-12-23 06:01 UTC: 2026-12-23 06:01 UTC: run 51256949614 (3246dfa0f): both builds and Rust cross-builds green; Android: Kotlin expression-bodied @ReactMethod refused by the interop (fixed); iOS: JS ran, both stand-ins needed, pump started before open (fixed). Pushed 041ea5df5; next: read its run, artifacts rn-app-android/rn-app-ios, then rows into docs/native/evidence/react-native-app/
2026-12-23 05:50 UTC: pointer, written by APP-OPTIONS-FIX: the review of the page this trial reads is docs/queue/APP-OPTIONS-REVIEW/findings.md; B4 bears on this trial (downloader.js carries the bytes: cache, decoder workers, network signal; Hermes runs post-ES6 syntax only after Metro's transpile); the corrected §6 trial 2 lands on claude/app-options (PR 707).
2026-12-23 05:31 UTC: 2026-12-23 05:31 UTC: pushed 3246dfa0f (iOS module/view, ios/run.sh, ios job); rn-app.yml run on it in flight; next: read its jobs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-trial-react-native), fix build errors, then copy the artifact rows into docs/native/evidence/react-native-app/ and write Results
2026-12-23 05:29 UTC: 2026-12-23 05:29 UTC: pushed 00c65a7ce (core crate, RN app, Android module/view, run.sh, verdict.mjs, .github/workflows/rn-app.yml); first CI run of rn-app.yml on this push; next: read the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-trial-react-native), fix, then the iOS module (lab/rn-app/ios), job in the same workflow
2026-12-23 05:19 UTC: 2026-12-23 05:19 UTC: branch claude/app-trial-react-native from release-v0 d38be878b; protocol docs/native/evidence/react-native-app.md pushed 2792a1fab; next: lab/rn-app/core (Rust module, cross-built decoders), lab/rn-app (RN 0.81.6 template), .github/workflows/rn-app.yml
2026-12-23 05:14 UTC: claimed. Next: the brief.

## Result

claude/app-trial-react-native at e6a551666 (from claude/release-v0 d38be878b), draft PR 720: lab/rn-app/ (React Native 0.81.6, Hermes, no Expo), lab/rn-app/core (one Rust module: C entry points for iOS, JNI for Android), .github/workflows/rn-app.yml, docs/native/evidence/react-native-app.md with rows; native line doc.
Protocol pushed first at 2792a1fab. Counted run: CI 51266081279 at c005a4c5b (Android emulator API 36 x86_64, SwiftShader Vulkan; iOS 18.6 simulator, Xcode 16.4, Metal). Measured, behaviour only.
Passes: Android 4 of 4 visits, iOS 2 of 2: 56 of 56 frames exact by digest; the first frame, a jump and 10 scroll steps painted equal to client/paint/reference.js (max delta 0); the screenshot equal to the paint.
Change (Android only): Wi-Fi lost and back, one re-dial per change on the system's word, no session ended, no frame lost, 2 of 2. No change fell inside a fill (the fill ends in 2-3 s); iOS change not run (the simulator has no network of its own).
JavaScript untouched: controller.js, store.js, clock.js, depth-cut.js (752 lines); stand-ins: performance.timeOrigin and Promise.withResolvers (absent on Hermes, as predicted), wasm-glue.js redirected (import.meta), the downloader/paint/events seams (23 lines). downloader.js, consumer.js, cache.js not run: bytes stay in Rust (client/native's view.rs, unchanged).
Lines written: shared ~610, Android only 221, iOS only 159. Copies: nine socket to screen, none into JavaScript, two of them this trial's (read-back, bitmap). Threads: JS holds indices; core-calls paints; tokio net reads; decoder decodes.
No defect of ours found: no fix row. Not run here: scripts/gate.sh (the WASM client's build is missing in the container; gate.yml does not run on this branch); comment budget, links, line-doc size checked.
In plain words: a phone app built with React Native, with no web page inside it, showed the demo series exactly right on Android's emulator and iPhone's simulator, using our own planning code unchanged and our Rust code for network, decoding and drawing; on Android it reconnected by itself each time Wi-Fi went off and on. Not yet shown: a switch while images are still arriving, a switch on iPhone, a real phone, speed.
Owner: whether a change during a fill and on iOS are worth a further trial; whether this way goes on to the comparison of the app trials.
