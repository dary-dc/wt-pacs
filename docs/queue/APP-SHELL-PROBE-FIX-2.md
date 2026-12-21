state: done
started: 2026-12-21 16:45 UTC
heartbeat: 2026-12-21 17:04 UTC
by: Ss3EFeF6
outputs: claude/app-shell-probe a5d2568b9, PR 584

## Resume

2026-12-21 16:48 UTC: 2026-12-21 16:48 UTC: 0d9c6024a pushed (sdk 37 via compileSdk{release(37){minorApiLevel=0}}, both builds + 6 tests pass, manifests target 37; smoke stand-ins ArrayBuffer only). Next: smoke + mutant (port posts Uint8Array), README (sdkmanager line, build note, row targetSdk, m1, n1), line doc, PR 584.
2026-12-21 16:45 UTC: claimed. Next: the brief.

## Result

PR 584 (`claude/app-shell-probe` a5d2568b9): APP-SHELL-PROBE-FIX-REVIEW's B1, m1, m2, n1 closed; nothing else changed. Not merged.
B1: compileSdk and targetSdk 37 (`platforms;android-37.0`, written `compileSdk { version = release(37) { minorApiLevel = 0 } }`; a plain `compileSdk = 37` fails: "Failed to find target with hash string 'android-37'"); the row records `applicationInfo.targetSdkVersion` beside `SDK_INT`; README's sdkmanager line and build note updated. W2's setup stays as pre-registered (the current level, 37).
m1: README §The row says WEB_MESSAGE_SHARED_ARRAY_BUFFER is not recorded and why. m2: the smoke's stand-ins answer only an ArrayBuffer. n1: README §Run names each load's §9.4 check (I4, I1, I3, W2, W3; W1, S1, M1 on every app load; none for I2; M2 not probed).
Checked (measured, 2026-12-21, this cloud container: 4 cores, JDK 21, Gradle 8.14.3, AGP 8.13.2, build-tools 35.0.0, the README's mirror script): both APKs build (1,303,620 and 1,303,612 bytes); merged manifests targetSdkVersion="37" in both, usesCleartextTraffic="true" in cleartextAllowed only; 6 unit tests pass; `node smoke.mjs` exit 0 in HeadlessChrome. Mutants: the port posting the Uint8Array, and the reply proxy posting it, each make the smoke exit 1 (the proxy's load-1 row shows no echo; the port's derived the same way). Function only, nothing on a phone, no Kotlin but EchoServer exercised off a device.
Gate: `scripts/gate.sh --quick` stops at its WASM prerequisite (not installed, by the worker's rule): docs/queue/APP-SHELL-PROBE-FIX-2/gate.log; comment budget ok. Line doc docs/lines/native.md and PR 584's body updated. Next: APP-SHELL-PROBE-FIX-2-REVIEW.

In plain words: the build meant to test the loopback socket without the cleartext permission is now built for the current Android level, 37, which is what the prediction it tests is about, and each saved row now says which level the app was built for. The README explains why one feature flag cannot be recorded, says which pre-registered check each button answers, and the desktop smoke's fake echoes now refuse what the app would refuse, so a wrong page is caught.
