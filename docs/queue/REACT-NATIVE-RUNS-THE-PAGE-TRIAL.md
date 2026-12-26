state: done
started: 2026-12-26 18:09 UTC
heartbeat: 2026-12-26 23:58 UTC
by: xJMMR4KS
outputs: claude/react-native-runs-the-page, 4fcf98491, PR 1011

## Plan

The brief's plan, made concrete (2026-12-26 18:40 UTC):
* App `lab/shells/react-native-page`: React Native 0.89.1 (Hermes V1), react-native-worklets 0.15.0 in Bundle Mode, one
  Nitro 0.37.2 C++ object over a Rust core (`client/native`'s session and decoders, as `lab/rn-app/core`), react-native-webgpu 0.5.17.
* One worker runtime runs `client/view/view-worker.js` and what it imports, files byte for byte; written anew: the worker's
  globals (`postMessage`, `onmessage`, the B1 stand-ins), the downloader's port over the native object, a WebGPU painter
  with `paint.wgsl` (Metro resolves view-worker's painter import to it), the page's View role.
* Checks, each with a mutant run in the same launch or by the runner: C1 client/ files unchanged; C2 the UDP socket's owner
  is the app's process; C3 56 filled, each stepped, played; C4 each frame's xxh3 over the buffer the worker holds equals the
  server's; C5 that buffer's address is Rust's (no copy); C6 painted equals table[sample] at 1:1; C7 no web view (read).
* Protocol section pushed on the page before the first counted run; CI on `.github/workflows/react-native-page.yml`.
* Ends with the list: ran unchanged, ran changed, written anew; the page corrected where the build disagrees.

## Resume

2026-12-26 23:28 UTC: Counted run 52020444626 (334706678): all seven checks hold on Android and iOS, every mutant fails; rows committed; §11 Results pushed 7ed60a31b. Waste found: each frame delivered ~4x (redial after idle timeout asks the stale want): NATIVE-REDIAL-ASKS-OWED-FIX + review appended (47e3c2a7d); trial core fixed e0e8a17df, its run 52024681096 going. Next: that run's deliveries into §11, line doc, PR 1011 body, line-doc size check, done.
2026-12-26 22:48 UTC: First full Android run (52015946694, 06cd5cf79, rows committed): C1 runtime, C2, C3, C4, C6 hold with their mutants failing; C5 2/56 because the check compared with Rust's current frame, which redelivery replaces: 334706678 checks the lent buffer and counts deliveries. Next: the run on 334706678 (both systems), then Results.
2026-12-26 22:33 UTC: iOS (run 52015946694 on 06cd5cf79): the counted run reached its hold; C2 seen: the app's UDP port 53872 is the source of the packets to the server; the round then stopped on the mutant's process lookup, fixed efbb5e343. Android of 52015946694 still in its rounds. Next: both.
2026-12-26 22:09 UTC: With react-native-webgpu 0.30.0 the app reaches adapter, device, context and the worker runtime (Nitro object usable there); it then aborted: Bundle Mode does not forward a worklet's relative imports unless its path is listed (importForwarding.relativePaths), fixed 06cd5cf79. Next: its run.
2026-12-26 21:53 UTC: Crash found: after the native object, at react-native-webgpu's requestAdapter (SIGSEGV, null call in Hermes) — and the build had taken react-native-webgpu 0.5.17 by mistake; 9e6cf127b pins 0.30.0 (the page's), §10 corrected in place. Next: its run.
2026-12-26 21:35 UTC: Both systems build, install and launch, and the app's process dies within a second of JS start (run 52008604628 on 508c733fe; no Java error, no done.json). 8485e8c31 keeps tombstone/.ips and logcat (run 52010849212); 51863166e writes each stage (run 52012013925). Next: read the crash from those runs.
2026-12-26 21:34 UTC: Android: the app now loads and starts JS ('Running RnPage'), then its process exits before the counted run's hold, no Java error: a native crash; 8485e8c31 keeps the full logcat and tombstone and logs each step. iOS runs 52001102523, 52008604628 in their rounds. Next: read the crash from the run on 8485e8c31.
2026-12-26 21:05 UTC: Android builds, installs, and crashed at load (libdecode.so has no SONAME, so it was needed by path): fixed 508c733fe, run going. iOS rounds of 52001102523 still going. Next: read both.
2026-12-26 20:29 UTC: iOS builds (run 51997755708: xcodebuild passed, the simulator's device type wrong, fixed 196afd4fc). Waiting: Android rounds of 51997755708, iOS rounds of 52001102523. c268f68fc: waits end when the app exits (its run cancelled to save runners; the next push runs it).
2026-12-26 20:01 UTC: run 51997755708 on bd2ed76cd: both jobs in The rounds (Android built past Gradle at last check). Next: read its artifacts (gh api .../runs/51997755708/artifacts).
2026-12-26 19:33 UTC: bd2ed76cd: Android stopped at react-native-webgpu's AHardwareBuffer (needs minSdk 26), fixed; iOS stopped at a second header clash (Promise.h), fixed in c30d58da6. Runs on c30d58da6 (iOS) and bd2ed76cd (Android) going. Next: read them.
2026-12-26 19:18 UTC: run 3 (51993913088): C1 holds in CI and its mutant fails; Android Gradle stopped (spotless plugin: the portal dropped by the mirror script), fixed in 4842a28ed (run 51995821226); run 3's iOS job still going. Next: read both runs' jobs.
2026-12-26 19:01 UTC: run 2 (51991284630): Android stopped at C1 (no visit.json yet), iOS at react-native-webgpu's ArrayBuffer.h clash with RN 0.89.1's prebuilt header; both fixed. Next: the run on the new tip; wait with scratchpad waitrun.sh RUN 1800.
2026-12-26 18:39 UTC: 89678da2e: run 1 (51990009976) failed at sdkmanager (no platforms;android-37 package); fixed, AGP installs it. The JS logic checked on Node with a fake core and the release's view-worker.js (56 filled/shown, 15 played). Next: the new run on 89678da2e, fix, iterate.
2026-12-26 18:29 UTC: 70e6fffa2: page §10 pre-registered + android/ios projects, run scripts, verdict.mjs, unchanged.sh (C1, mutant checked locally), workflow react-native-page.yml (that commit holds both; its message names only the docs). CI run 51990009976 started. Next: read its jobs (gh api repos/dary-dc/wt-pacs/actions/runs/51990009976/jobs), fix build failures, rerun by push; then Results on the page.
2026-12-26 18:23 UTC: 2d69c8e49: app JS (worker scope, port over the native object, WebGPU painter), Nitro C++ object, Rust core; Metro bundles it (2 lab-only import() rewritten at bundle). Next: android/ and ios/ projects from the 0.89.1 template, run scripts, .github/workflows/react-native-page.yml, the protocol section on the page, then CI.
2026-12-26 18:09 UTC: claimed. Next: the brief.

## Result

Done: `lab/shells/react-native-page` and §10 (protocol, pushed first at 70e6fffa2) and §11 (results) of `docs/app/evidence/react-native-runs-the-page.md` on `claude/react-native-runs-the-page` 4fcf98491, PR 1011 updated (draft, into `claude/app-docs-gather`); CI on the new `react-native-page.yml`.
Measured (behaviour only), counted run 52020444626 at 334706678, Android 36 emulator (SwiftShader) and iOS 26.2 simulator, two launches each, one 56-frame HTJ2K series: every check holds and every mutant fails it. C1: the release's controller, store, clock, depth-cut, consumer, voi.js and paint.wgsl byte for byte on a worklets worker runtime (view-worker.js with 2 lab-only lines rewritten at bundle time); stand-ins performance.timeOrigin and structuredClone. C2: the UDP socket is the app's process's. C3: 56/56 filled, stepped, played in order. C4: 56/56 hashes equal the server's. C5: 56/56 frames lent from Rust with no copy. C6: 56/56 painted by paint.wgsl via react-native-webgpu equal to decoded, max |Δ| 0. C7 (read): no web view library or WebKit link.
Corrected by the build: consumer.js runs unchanged; Bundle Mode needs the app's path in importForwarding.relativePaths; react-native-webgpu 0.30.0 needs Android 26 and two header names fixed on iOS. The first full run's C5 (2/56) came from a check comparing with Rust's current frame; corrected, reported.
List: ran unchanged 7 files; ran changed view-worker.js; written anew the worker scope and port (114 lines), WebGPU painter (137), View role and visit (147), Nitro C++ (78) and Rust core (173).
Waste found: each frame delivered about 4 times (client/native's sessions redials after an idle timeout with the stale want). Trial core fixed (e0e8a17df; run 52024681096: 56 deliveries, 1.05× bytes); NATIVE-REDIAL-ASKS-OWED-FIX and its review appended.
Gate: stops at prerequisites here (no wasm-pack); comment budget and line-doc size on the merge pass; CI's gate did not run (PR not into release-v0).
For the owner, in plain words: React Native can run our page's planning code exactly as it is, on a helper thread, with our Rust doing the network inside the app, and it paints every frame exactly right with no copying. It cannot run the browser parts (screens, WebGL, WebAssembly decoders), so it means a new app that shares our planner, not our page kept whole. This was on an emulator and a simulator only, so it says nothing yet about speed or memory on a phone. It also caught our Rust network code re-downloading the whole series after idle pauses; a fix is queued.
