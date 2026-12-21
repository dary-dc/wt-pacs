state: done
started: 2026-12-21 17:05 UTC
heartbeat: 2026-12-21 17:22 UTC
by: d7HTXWW5
outputs: docs/queue/APP-SHELL-PROBE-FIX-2-REVIEW.md §Findings (review of claude/app-shell-probe a5d2568b9, PR 584)

## Plan

Decided by the brief: a blind second-round review of PR 584 (`claude/app-shell-probe`, the fix at a5d2568b9); not merged;
a blocker left open ends the row `blocked` for the owner. Steps, simplest first: (1) read the diff from 1b7707083 whole,
before the fix's Result; (2) each of B1, m1, m2, n1 of `APP-SHELL-PROBE-FIX-REVIEW.md` checked closed at its lines;
(3) the SDK and both builds redone from the README, unit tests, the merged manifests' targetSdkVersion read; (4) `node
smoke.mjs` redone, and mutants of this review's own on the m2 stand-ins and the target-level row field; (5) W2 read
against §9.4 of `docs/native/evidence/app-shell-options.md` as written; (6) anything else the diff changed beyond the
brief. Rules out: a phone run, timed claims, edits to the PR. Findings in §Findings here.

## Findings

Reviewed blind: `claude/app-shell-probe` at `a5d2568b9` (PR 584), the diff from `1b7707083` read whole before the fix's
Result; W2 read against §9.4 of `docs/native/evidence/app-shell-options.md` at `claude/app-shell-probe-theory` `fc261c2eb`
(its §9.4 W rows unchanged since `612754b11`). Paths under `lab/devices/app-shell-probe/`.

**Reproduced (measured, 2026-12-21, this cloud container: 4 cores, JDK 21, Gradle 8.14.3, AGP 8.13.2, the README's SDK
commands, `platforms;android-37.0` revision 2 and `build-tools;35.0.0`, Maven Central through the README's mirror script).**
`gradle assembleDebug testCleartextAllowedDebugUnitTest`: exit 0, both APKs (1,303,620 and 1,303,612 bytes), `EchoServerTest`
6 tests, 0 failures. Merged manifests and `aapt2 dump badging`: `targetSdkVersion` 37 and `compileSdkVersion` 37 in both
builds, `usesCleartextTraffic="true"` in `cleartextAllowed` only. `node smoke.mjs`: exit 0 in HeadlessChrome (24 sizes
exact in loads 1-2, none in load 3). Function only: Python echo and page-side stand-ins; no Kotlin path but `EchoServer`
runs off a device, so the new `targetSdk` field is compiled, not exercised; rates are not a measurement. Nothing on a phone.

**Mutants of this review's own (measured), each against `smoke.mjs`:** `probe.js:111` the port posting the `Uint8Array`;
`probe.js:117` the reply proxy posting it. Both killed at load 1 (that carrier's four sizes get no echo), not incidentally
at load 3 as before the fix.

**Closures.** B1 closed: `app/build.gradle.kts:8,12` compile and target 37; `MainActivity.kt:68` records
`applicationInfo.targetSdkVersion` beside `SDK_INT`; README's `sdkmanager` line and build note updated. W2 against §9.4 as
written ("as W1, no cleartext config, app targeting the current API level"; E "opens on Android 17+, refused below"): the
`cleartextDefault` build now meets the setup, and a row carrying both `sdkInt` and `targetSdk` reads against E on either side
of 17 without the ambiguity B1 named. m1 closed (README §The row). m2 closed (`smoke.mjs:21-25`, mutants above). n1 closed
(README §Run), but see n1 below. No product or server code; `comment_budget.sh` ok. No blocker.

**m1. README §Build: "a plain `compileSdk = 37` fails with "Failed to find target with hash string 'android-37'"" is not
true here.** With the same SDK (only `platforms;android-37.0` installed) and `compileSdk = 37`, `assembleDebug
testCleartextAllowedDebugUnitTest --rerun-tasks --no-configuration-cache` exits 0, both APKs build, 6 tests pass (measured);
AGP prints "We recommend using a newer Android Gradle plugin to use compile SDK version 37.0", which the `release(37)` form
does not. *Fix:* say the form avoids that warning, or drop the sentence; the build line itself is right.
**n1.** README §Run's map of loads to checks leaves out I0, which every row answers (`features`).
**n2.** README §Build: "the current level, which the cleartext default is judged at" states as fact what B1 found no source
for (device or target); "the level W2's setup names" is what is known.
**n3.** README §Run: the blank line before " Desktop smoke test" was removed and the line starts with a space, so the
paragraph renders inside list item 3.

Not merged. The line doc (`docs/lines/native.md`, "owed: the review of the second fixes") is on the PR's branch, which this
review does not push; its next writer moves the owed item to the phone run.

## Resume

2026-12-21 17:08 UTC: build redone from README: SDK android-37.0 + build-tools 35.0.0, both APKs (1,303,620 / 1,303,612 B), 6 tests pass, merged manifests + aapt2 badging targetSdk 37, compileSdk 37, cleartext only in allowed. Next: node smoke.mjs, m2 mutants, plain compileSdk=37 check, findings.
2026-12-21 17:06 UTC: diff 1b7707083..a5d2568b9 read whole (worktree /tmp/claude-0/probe); drafts: README 'Desktop smoke test' para lost its blank line (joins list item 3), 'judged at' target unsourced, n1 mapping omits I0. Next: SDK per README to ~/android-sdk, gradle build+tests with mirror init, manifests, smoke, mutants.
2026-12-21 17:05 UTC: claimed. Next: the brief.

## Result

Blind review of PR 584's second fixes (`claude/app-shell-probe` a5d2568b9): B1, m1, m2, n1 of APP-SHELL-PROBE-FIX-REVIEW closed; no blocker; one minor, three nits (§Findings). Not merged.
Reproduced (measured, 2026-12-21, this cloud container: 4 cores, JDK 21, Gradle 8.14.3, AGP 8.13.2, `platforms;android-37.0` + build-tools 35.0.0 by the README's commands, its mirror script): both APKs build, 6 unit tests pass; manifests and aapt2 show target and compile SDK 37, cleartext allowed in one build only; desktop smoke exit 0 (function only: Python echo and page-side stand-ins; the new targetSdk field compiled, not exercised; nothing on a phone).
Mutants of this review's own: the port and the reply proxy posting the Uint8Array, each killed at load 1.
W2 against the theory's §9.4 as written: the cleartext-default build now targets the current level, and each row records both the phone's and the app's level.
m1: README says a plain `compileSdk = 37` fails; here it builds and passes, with only an AGP warning. n1: I0 missing from §Run's map; n2: an unsourced "judged at"; n3: the smoke paragraph renders inside list item 3.

In plain words: the last blocker is gone. Both builds of the probe app are now built for Android 17's API level, as the
prediction about loopback cleartext requires, and every row will say which level the app targets and which the phone runs,
so a refused socket cannot be misread. I rebuilt everything from the README, reran the desktop smoke test, and broke the
page's two message carriers on purpose: the smoke test now catches each at once. What is left is wording in the README
(one build note that turned out not to be true here, and three small edits), none of which affects the phone run. The probe
is ready for the owner's phone; it is not merged.
