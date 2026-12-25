# Are our Android trials' native libraries built to load on 16 KB memory pages?

*Opened 2026-12-25 by the queue's worker session, at the coordinating session's brief, from the phone sitting of the same
day: Android 16 on the phone showed an "App Compatibility" notice over the Compose trial at every launch, naming
`libcompose_app_core.so` and `libdecode.so` as having LOAD segments not aligned to 16 KB (and
`libandroidx.graphics.path.so` and `libjnidispatch.so`, "Unknown error"). A fix, not a measurement: behaviour only, on
an Android emulator on GitHub's runners; no time from it is a phone's.*

## The decision

Only that no native library of ours, in any Android trial, is built so that a 16 KB page system opens it in its
compatibility mode.

| outcome | what it leads to |
| --- | --- |
| every 64-bit library of every trial's APK aligned, the control refused by name, the picture exact on a 16 KB system | the build fixed in each job; the check stays in each job so no later build regresses |
| one of ours still unaligned | its build line changed until it is |
| a library of others unaligned | a version that is aligned, or named below as owed |

## What the platform says (sources, read 2026-12-25)

From Android's page *Support 16 KB page sizes* (`developer.android.com/guide/practices/page-sizes`), quoted:

* "Beginning with Android 15, AOSP supports devices that are configured to use a page size of 16 KB (16 KB devices). If
  your app uses any NDK libraries, either directly or indirectly through an SDK, then you will need to rebuild your app
  for it to work on these 16 KB devices."
* The store: "all apps targeting Android 15 (API level 35) and higher must support 16 KB memory page sizes on 64-bit
  devices on Google Play. Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you
  won't be able to release these updates."
* The NDK: "NDK version r28 and higher compile 16 KB-aligned by default." For r27 and lower: "use the following linker
  flags: `-Wl,-z,max-page-size=16384` `-Wl,-z,common-page-size=16384`".
* The tip: "If you update your tools to the latest versions (AGP version 8.5.1 or higher and NDK version r28 or higher)
  and use 16 KB-compatible prebuilt dependencies, then your app is 16 KB compatible by default".
* The check: "Check the output lines to ensure that the load segments don't have values less than `2**14`." For RELRO,
  a library is compliant if "No `GNU_RELRO` segment exists", or "The `GNU_RELRO` end address is 16 KB aligned", or "No
  writable data follows `GNU_RELRO` in the same `LOAD` segment"; the risk: "This typically happens if the `.so` file
  was built with NDK toolchain r27 and lower without enabling the relevant flags."
* The packaging: "16 KB devices require apps that ship with uncompressed shared libraries to align them on a 16 KB
  zip-aligned boundary. To do this, you need to upgrade to Android Gradle Plugin (AGP) version 8.5.1 or higher."
* The notice: "The package manager runs an app in 16 KB backcompat mode when the following conditions are met: If the
  app has ELF files (with an `.so` extension) with a LOAD segment alignment of 4 KB. If the zipped APK has uncompressed
  ELF files that are 4 KB ZIP aligned." and "the app displays a warning when it's first launched saying that it's
  running in 16 KB backcompat mode."
* The emulator: "Google APIs Experimental 16 KB Page Size Intel x86_64 Atom System Image"; the SDK lists it as
  `system-images;android-36;google_apis_ps16k;x86_64` (Google's `sys-img2-3.xml`, read 2026-12-25).

Libraries of others in the Compose trial: JNA's `CHANGES.md` (read 2026-12-25) has "Fix calls to jnidispatch on Android
with 16KB page size" under 5.16.0 and "(part 2)" under 5.17.0, the version the trial pins. `androidx.graphics:graphics-path`'s
release notes say nothing of page size (read 2026-12-25).

## Why ours were not aligned

Every Android job that built `libcompose_app_core.so`, `librn_app_core.so` and `libdecode.so` used NDK 27.1.12297006
(`compose-app.yml`, `rn-app.yml`, `app-client-cost.yml`, `app-shell-phone-cell.yml` (the phone's kit),
`change-old-connection.yml`, `idle-session-redial.yml`; `lab/rn-app/android/build.gradle`'s `ndkVersion`). Cargo links
the core through the NDK's clang and `decoders.sh` links the decoders with it, passing no page-size flag, so both take
the NDK's default: 4 KB on r27 (*measured*, the control below: every LOAD at `0x1000`). Flutter's job already used
28.2.13676358; Tauri's takes the runner's newest NDK. Nothing in the decoders' CMake or Meson sets the page size.

## The fix

The NDK raised to 28.2.13676358, Flutter's, in each of those six jobs and in the React Native project: the official
page's default, so no flag is added and no build line differs by trial. What it removes: the two NDK versions the
trials carried. A check, `lab/devices/aligned_16k.py`, reads every 64-bit `.so` of an APK and fails by the library's
name when a LOAD segment is aligned below `0x4000`, when writable data shares the 16 KB page where `GNU_RELRO` ends, or
when an uncompressed library is stored off a 16 KB boundary of the APK. It runs before each install: in the Compose
jobs after Gradle, in `run.sh` for React Native, Flutter, Tauri and the page-kept shell. Its test,
`aligned_16k_test.py`, runs in the gate on synthetic ELFs and APKs, the source's four RELRO examples among them; four
mutants each failed it.

The RELRO rule is the loader's, not the source's three conditions read literally: `graphics-path` 1.0.1's RELRO is
padded to `0x6000`, past its LOAD's end at `0x5fd0`, with the next writable LOAD at `0x9fd0`, on a later 16 KB page.
By the conditions read literally it fails; nothing writable shares its last page, and the 16 KB system ran the app
with no notice and `pageSizeCompat=0` (below). The first form of the check refused it (run 51851699063); the rule was
corrected and a test of that shape added (`9e673db6c`).

## Results (*measured*, behaviour only)

Fixture: the demo set `dbts_a1` (56 frames), `system-images;android-36;google_apis_ps16k;x86_64`, fingerprint
`google/sdk_gphone16k_x86_64/emu64xa16k:16/BE2A.250530.026.F3`, emulator 37.3.10.0, `getconf PAGE_SIZE` 16384 in each
job, on GitHub's `ubuntu-24.04` runners, workflow `native-libs-16k.yml`. Software paint (SwiftShader); one emulator per
trial; two rounds of each visit kind.

| trial (run) | libraries read | check | on the 16 KB system |
| --- | --- | --- | --- |
| Compose, NDK r28 (51854051442) | `libcompose_app_core`, `libdecode`, `libjnidispatch` (JNA 5.17.0), `libandroidx.graphics.path`; x86_64 and arm64-v8a | 8 of 8 aligned | no `PageSizeMismatchDialog` in the log, `pageSizeCompat=0`; 4 of 4 visits pass, frames exact |
| Compose, NDK r27, the control (51854051442) | the same, x86_64 ours | `libcompose_app_core` and `libdecode` refused by name: four LOADs at `0x1000`, RELRO end shared with writable data | `AppWarnings: Showing PageSizeMismatchDialog`, `pageSizeCompat=4`; the notice on screen ([`launch-control.png`](native-libs-16k-pages/run-51854051442/launch-control.png)): "This app isn't 16 KB compatible. ELF alignment check failed. This app will be run using page size compatible mode." |
| React Native 0.81.6, NDK r28 (51849472681) | ours and 10 of React Native's own (`libreactnative`, `libhermes`, `libc++_shared` …), x86_64 | 12 of 12 aligned | 4 of 4 visits pass |
| Flutter 3.50.4, NDK r28 (51849472681) | `libflutter_app_core`, `libdecode`, `libflutter`, `libapp`, x86_64 | 4 of 4 aligned | 4 of 4 visits pass |
| Tauri 2.13.1, the runner's NDK 30.0.16248370 (51849472681) | `libviewer_tauri`, x86_64 | aligned, at each of its 20 installs | three arms of 10 visits: first frame 10, 10 and 9 of 10, the jump, the scroll and the return from the background 10 of 10; fill and the second visit 0 of 10, as on the 4 KB image in [`viewer-in-tauri.md`](../../native/evidence/viewer-in-tauri.md) (its Android fill 0 of 3, \|Δ\| 1): not moved by the page size |

React Native's and Flutter's rows were read by the check's first form, the stricter RELRO rule; they pass either.

Limits: x86_64 only on the emulator (the arm64-v8a libraries are read by the check, not run); the probe launches each
APK once without a visit, so 10 s later the launcher is on top for the fixed APK (the app ends with no visit to make) and
the dialog for the control; whether the notice appears is read from the system's log and the package's
`pageSizeCompat`, both of which differ between the arms. No phone ran here.

Raw rows: [`native-libs-16k-pages/`](native-libs-16k-pages/) (each run's check output, launch lines, the log lines,
the package's state, the verdicts).

## Not on this branch (owed)

* **The lean ring** (`claude/link-ring-lean`): `link-ring-lean.yml` builds `libviewer_shell_carrier.so` with NDK
  27.1.12297006, so it is unaligned by the control above (*derived*); the same one-line raise and the check owed there.
* **The all-Rust app** (`claude/rust-app-trial`, `claude/rust-app-drag`): `rust-app.yml` takes the newest NDK the SDK
  lists, r28 or later, so ours should be aligned (*theory*); Skia's prebuilt library in it is not read: the check owed there.
* The page-kept shell on this base bundles no library of its own (its `build.gradle.kts` has no `jniLibs`); the check
  in its `run.sh` holds it so.

## Verdict

On this branch no native library of ours, in Compose, React Native, Flutter or Tauri, is built so that a 16 KB system
opens it in compatibility mode, and every library of others these four ship passes too; the old build is refused by
the check by name and drew the notice on the same system. Scope: one emulator image, x86_64 run, arm64-v8a read.

Whether the phone's costs of the sitting's A3 could move by it: they could, since there the Compose app ran in compat
mode, which the system marks as a different way to load the app (*theory*, not measured here).

## For the owner

Android phones from Android 15 on may use 16 KB memory pages; an app whose compiled parts are laid out for 4 KB pages
runs in a compatibility mode and shows a notice at each launch, and from 1 February 2027 Google Play refuses updates
of such apps. Ours were laid out for 4 KB because the trials were built with an older Android toolkit (NDK r27). They
are now built with r28, where 16 KB is the default, and every trial's build checks each compiled part before
installing it and stops by name if one is wrong. On a 16 KB emulator the old build showed the very notice the phone
showed, and the new one shows none and draws the pictures exactly. Two trials on other branches (the lean ring, the
all-Rust app) still need the same change and check.
