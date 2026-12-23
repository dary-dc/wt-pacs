state: done
started: 2026-12-23 10:07 UTC
heartbeat: 2026-12-23 11:19 UTC
by: 4PQxiZzr
outputs: claude/app-trial-compose, 91cd4ac4e, PR 734

## Resume

2026-12-23 11:02 UTC: Waiting on confirm run 51312043180 (ios job running). In-place corrections to C6 cells, cause paragraph, verdict, plain words written locally, uncommitted until the run's rows land.
2026-12-23 10:42 UTC: Line doc 7b on branch (m2, m3); scratch merge onto release-v0 sizes ok, comment budget ok; gate stops at prerequisites (pkg wasm absent), log in ledger. Waiting on confirm run 51312043180 at 0e00b66f4. Next: its rows, correct C6 cells / cause paragraph / verdict / plain words in place, PR 734 body note, done.
2026-12-23 10:41 UTC: Measured: base binary records sdk 15.5 -> 390x844; sdk copy (18.5) -> 393x852, C6 equal 2/2 (run 51306140395, rows c2cd125b3, page e6ac5addc). Fix in build.sh 0e00b66f4; confirm run pending. Next: its rows under run-<id>-0e00b66f4/ios/, then C6/verdict/plain words, line doc (m2, m3), scratch merge size check, PR 734 note, done.
2026-12-23 10:22 UTC: CI run 51306140395 at d70d3d68e: iOS job building the app. Pushed 8c78b12b4 (n1). Next: download compose-app-ios, commit rows under docs/native/evidence/compose-app/run-51306140395-d70d3d68e/ios/, fit.py on screens, correct C6/verdict/plain words; line doc with m2 m3.
2026-12-23 10:11 UTC: Pushed 2c5b4acd0 (protocol declared) and d70d3d68e (screen record, variants.sh, screen.sh, verdict m1) on claude/app-trial-compose; CI compose-app runs at d70d3d68e. Next: wait for it, commit iOS rows under docs/native/evidence/compose-app/run-<id>-d70d3d68e/, run fit.py, correct C6/verdict/plain words, m2 m3 n1.
2026-12-23 10:08 UTC: Claimed; read B1 and the branch. Next: App.swift records the screen (bounds, nativeBounds, scale, nativeScale, window frame), build variants (plist keys, deployment target, SDK) checked in one CI run, then 2 iOS visits with the one that reads 393x852.
2026-12-23 10:07 UTC: claimed. Next: the brief.

## Result

B1 fixed and measured on `claude/app-trial-compose` (PR 734 updated, not merged). Protocol declared in the page at `2c5b4acd0`
before CI run 51306140395 at `d70d3d68e`: the app as built and three copies each changing one thing, each launched once on an
iPhone 16 (iOS 18.6 runtime, Xcode 16.4, macos-15 runner; behaviour only). Measured: the binary as linked recorded sdk 15.5
and the process got 390 × 844 points (nativeBounds 1170 × 2532); Xcode's Info.plist keys alone, deployment target 18.0
alone: unchanged; the recorded SDK set to 18.5 alone: 393 × 852, and the two visits on it had C6 equal, 0 bytes differ, 2 of 2.
The review's theory holds; the page's two candidates are retracted in place. Fix in `ios/build.sh` (`0e00b66f4`, vtool sets
the installed SDK); its run 51312043180: all copies 393 × 852, visits on the build itself, C1–C4 exact, C6 equal 2 of 2,
fit.py 0.000. Why swiftc's link recorded 15.5: not found. m1: the verdict checks each kept .samples against its digest
(a flipped bit is now caught, mutated on the earlier artifact). n1: Gradle 82. m2, m3: owed by whichever app trial merges
second, in the native line doc. Scratch merge onto claude/release-v0: line docs within size (native.md 9 681), comment budget
ok; gate stops at its prerequisites here (WASM pkg absent), log in the ledger.
In plain words: the iPhone picture was slightly stretched because our build told iOS it was made with an older toolkit;
built to say the right one, the screenshot equals our drawing exactly. Nothing is asked of the owner.
