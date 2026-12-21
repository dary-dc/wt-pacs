state: done
started: 2026-12-21 16:31 UTC
heartbeat: 2026-12-21 16:45 UTC
by: Ydtqdtaw
outputs: findings in docs/queue/APP-SHELL-PROBE-FIX-REVIEW.md (claude/work-ledger 9f5ab12a4); PR 584 reviewed at 1b7707083, not merged; APP-SHELL-PROBE-FIX-2 appended (182aded1e)

## Plan

Decided: a blind re-review of `claude/app-shell-probe` (PR 584) at the fix's done tip, the diff read before the fix's Result.
1. Each finding of `docs/queue/APP-SHELL-PROBE-REVIEW.md` (B1, M1-M3, m1-m6) checked closed in code, file:line.
2. Each §9.4 Android check of `docs/native/evidence/app-shell-options.md` (`claude/app-shell-probe-theory` tip) but M2: runnable as the theory defines it.
3. Build and unit tests redone from the README alone; mutants of my own against the new tests (EchoServer, listener, stream, smoke).
4. Desktop smoke redone, plus a broken-page mutant it must fail on.
5. CLAUDE.md names, comment budget, public-repo hygiene, *Rules out* (no product or server code).
Findings B/M/m with file:line; blockers append FIX-2 and FIX-2-REVIEW (the review fix loop's second round). Not merged.
Ruled out: a phone run.

## Findings

Reviewed blind: `claude/app-shell-probe` at `1b7707083` (PR 584), the diff from `5b1e7a76b` read whole before the fix's Result;
the checks matched against §9.4 of `docs/native/evidence/app-shell-options.md` at `claude/app-shell-probe-theory` `612754b11`.
Line numbers at `1b7707083`, under `lab/devices/app-shell-probe/`.

**Reproduced (measured, 2026-12-21, this cloud container: 4 cores, JDK 21, Gradle 8.14.3, SDK `platforms;android-36`,
`build-tools;35.0.0` by the README's commands, Maven Central through the README's mirror script).** `gradle assembleDebug
testCleartextAllowedDebugUnitTest`: both APKs (1,303,540 and 1,303,536 bytes), `EchoServerTest` 6 tests, 0 failures. Merged
manifests: `cleartextAllowed` has `usesCleartextTraffic="true"`, `cleartextDefault` none and no network security config, both
`targetSdkVersion="36"`. `node smoke.mjs`: exit 0 in HeadlessChrome 158 (three loads; stream 16 reads, first at 2-6 ms, end
about 1,510 ms; every carrier exact in loads 1-2, none in load 3). Rates are the Python echo's and page-side stand-ins', not a
measurement. Not run: anything on a phone; no Kotlin path but `EchoServer` runs off a device.

**Mutants of this review's own (measured).** `EchoServer.kt`, each run against the unit tests, all 7 killed by a failing
test (not a compile error): the catch removed; a ping answered with a ping; a pong with an empty payload; a close answered
empty; a close that does not end the connection; a ping that ends it; the catch closing the listener. Page and server, each
against `smoke.mjs`, all 6 killed: `same()` always true; the stream read whole then replayed; `serve.py` writing the body at
its end; the port and the reply proxy posting the `Uint8Array` instead of its buffer (killed only incidentally, m2);
the reply-proxy carrier never run.

**Closures.** B1: I3 is the third button (`MainActivity.kt:46-48`, the allowlist set empty and the profile's report recorded,
`:72`, `:81-90`); W2 is the `cleartextDefault` build (`app/build.gradle.kts:16-26`), each row naming its build and
`isCleartextTrafficPermitted("127.0.0.1")` (`:66-67`); S1 is `/stream/` (`:107`, `:124-140`), the page timing each read
(`probe.js:121-129`). Closed but for W2's target level, B1 below. M1 closed (`MainActivity.kt:93-101`, `probe.js:114-119`);
M2 closed (`probe.js:107-112`); M3 closed (`EchoServer.kt:23`, `:30-36`, test `peerGoneWithoutCloseLeavesNoUncaughtException`).
m1 closed (`PORT_FEATURES` holds `WEB_MESSAGE_ARRAY_BUFFER`, `MainActivity.kt:73`, `probe.js:146-149`); m2 closed (two tests, mutants above);
m3 closed (`smoke.mjs`, the third load); m4 and m6 closed (README §Limits; `probe.js:146-147`, the wait begun after the WebSocket run). m5 and m7 left as the brief
leaves them (the theory's). No product or server code; `comment_budget.sh` ok; names plain.

**B1. W2 is not run as pre-registered: the `cleartextDefault` build targets API 36, and §9.4's W2 is "as W1, no cleartext
config, app targeting the current API level", with E "opens on Android 17+".** `sdkmanager --list` here offers
`platforms;android-37.0` to `37.2`, so the current level is 37, and S29's sentence ("From Android 17 (API level 37) and
higher, if no configuration has been defined for localhost, an implicit configuration is included", re-fetched 2026-12-21)
does not say whether a device or a target level gates it; the same page gates its ECH default by target ("`enabled` for apps
targeting API level 37 or higher"). The platform source was not found here (`core/java/android/security/net/config/` is
absent from `frameworks/base` at `android-17.0.0_r2`). So on an Android 17 phone a refused WebSocket from this build would
read as W2 refuted when it may be the target level's answer, and the row records `SDK_INT` but not the app's target.
*Fix:* `compileSdk` and `targetSdk` 37 (measured: the `cleartextDefault` build compiles with AGP 8.13.2 and
`platforms;android-37.0`, merged manifest `targetSdkVersion="37"`), the README's `sdkmanager` line and its build note
updated, and `applicationInfo.targetSdkVersion` in the row; or keep 36 and record it, with the theory's next fix naming 36
as W2's setup. The first is one line and keeps the pre-registration as written.

**m1.** §9.4's preamble asks each row for `isFeatureSupported(WEB_MESSAGE_SHARED_ARRAY_BUFFER)`; the row has no such field.
androidx.webkit 1.18.0 has no such constant (its sources jar, `WebViewFeature.java`, read 2026-12-21), so it cannot be asked
without M2's alpha; README §The row should say it is absent and why, beside §Limits' M2 line.
**m2.** The smoke's stand-ins echo whatever they get; the app answers only `ArrayBuffer`s (`MainActivity.kt:98`, `:148`). A page
posting the `Uint8Array` passes loads 1-2 and fails load 3 only because `new Uint8Array(copy)` corrupts a copy of a typed
array, not the echo. *Fix:* the stand-ins drop anything but an `ArrayBuffer`, as the app does.
**n1.** README §Run could name the check each load answers (`/coop/`: I4; `/dip/`: I1; empty allowlist: I3;
`cleartextDefault`: W2; typed URL: W3; every app load: S1, M1), so the phone session reads the row against §9.4 directly.

Not merged.

## Resume

2026-12-21 16:36 UTC: build redone (both APKs, 6 tests pass); 7 Kotlin mutants of mine killed (/tmp/claude-0/mut.sh); smoke exit 0; JS mutants running (/tmp/claude-0/jsmut.sh). Draft B: W2 build targets 36, theory says current level (37 listed by sdkmanager). Next: try targetSdk 37 build, write findings.
2026-12-21 16:32 UTC: diff 5b1e7a76b..1b7707083 read whole; draft: W2 build targets 36 not 37 (S29 localhost implicit config), WEB_MESSAGE_SHARED_ARRAY_BUFFER not recorded. Next: SDK per README to ~/android-sdk, gradle build+tests with mirror init, mutants, smoke.
2026-12-21 16:31 UTC: plan pushed 4ba0403fb; reviewing claude/app-shell-probe at 1b7707083 (worktree /tmp/claude-0/probe). Next: read the diff 5b1e7a76b..1b7707083, then build per README, mutants, smoke.
2026-12-21 16:31 UTC: claimed. Next: the brief.

## Result

Blind re-review of PR 584 (`claude/app-shell-probe` 1b7707083): every finding of APP-SHELL-PROBE-REVIEW closed but one part of B1; one new blocker, two minor, one nit (§Findings above). Not merged.
Reproduced (measured, 2026-12-21, this cloud container: 4 cores, JDK 21, Gradle 8.14.3, SDK 36/35.0.0, the README's mirror script): both APKs build, 6 unit tests pass, merged manifests as the README says; desktop smoke exit 0 in HeadlessChrome 158 (function only: Python echo and page-side stand-ins, no Kotlin but EchoServer exercised, rates not a measurement). Nothing on a phone.
Mutants of this review's own: 7 on the echo server, 6 on the page and serve.py, all killed (two only incidentally, m2).
B1: the cleartext-default build targets API 36; the theory's W2 asks for an app targeting the current level (37, offered by sdkmanager) and expects the loopback socket to open on Android 17+, where a source does not say whether the phone's version or the app's target enables it. A target-37 build compiles here (measured).
m1: the third feature the theory asks each row to record does not exist in androidx.webkit 1.18.0; README should say so. m2: the smoke's stand-ins accept what the app ignores. n1: README §Run could name each load's check.
APP-SHELL-PROBE-FIX-2 and its review appended (the review fix loop's second round); the fix row updates `docs/lines/native.md`.

In plain words: the fix did what was asked. The app now has the empty-allowlist load, the build without the cleartext
permission, the streamed response and the reply-proxy echo, it survives an interrupted run, and my own deliberate breakages
of its echo, page and test server were all caught. One thing still stands between it and the owner's phone run: the build
meant to test the loopback socket without the cleartext permission is built for last year's Android level, while the
prediction it tests is about apps built for the current one. On an Android 17 phone a refusal could then be the build's
fault rather than a wrong prediction. Raising the build's target to 37 is a one-line change and builds here; the next fix
row makes it, with two README notes and a stricter smoke stand-in.
