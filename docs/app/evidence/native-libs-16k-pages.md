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
