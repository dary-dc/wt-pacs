# ROUTE-A-DOWNSIDES-REVIEW: findings

*Blind review, 2026-12-27, of `docs/app/evidence/route-a-downsides.md` on `claude/route-a-downsides` `ffd7ff39d` (draft
PR 1072 into `claude/app-docs-gather`). This session wrote none of the work. Read, not run: S1–S24 fetched again
2026-12-27 19:00 UTC (Android's reference pages as HTML, Apple's through their documentation JSON, WebKit raw at
`283b9ea4d`); nothing built.*

## What holds

* **Every quote opened.** Each quoted string was searched, whitespace and typographic quotes normalised, in the
  source it names: all 40 found verbatim in S1–S24 or in WebKit at `283b9ea4d`. The four quoted from linked pages ("to
  reclaim necessary memory", "availableMemory is clamped to the jetsam limit", "all processes for a particular app",
  Play's "primary purpose is to …") are in *RR*, *PK* and *RC* as cited. The declarations (S17) are as quoted:
  `@MainActor class WKWebView`, `@MainActor protocol WKURLSchemeHandler`, `@MainActor protocol WKScriptMessageHandler`,
  `protocol WKURLSchemeTask` (no `@MainActor`). S22 reads "Last Updated: October 16, 2026". S3's table gives the four
  Google channels "≥ Q, Has GMS", Stable the default.
* **WebKit, read as cited.** `WKURLSchemeTask.mm:40-48`: every task call (`didReceiveResponse`, `didReceiveData`,
  `didFinish`, `didFailWithError`, both redirects) goes through `callOnMainRunLoopAndWait`. `process-entitlements.sh`:
  no `increased-memory-limit` for any process (the web content process gets `com.apple.private.memorystatus`, line 457,
  which is not it). `ProcessTerminationReason.h:33-49` as listed. `NavigationState.mm:1315-1344` delivers every reason
  to `webViewWebContentProcessDidTerminate` when the private method is absent.
* **The repository's lines.** `MainActivity.kt:251-255` (returns `true`, writes the visit, loads nothing),
  `Shell.swift:266` (logs only), `client/native/Cargo.toml:35` (`wtransport` 0.7, `quinn`, `ring`), the three
  `configChanges` manifests and `app-shell-probe`'s lack of one: as stated.
* **Merged onto `claude/app-docs-gather` (`90916d34f`) in a scratch tree:** `docs/lines/app.md` 12 276 bytes (under
  12 288); `check_links.py` 3 unresolved before and after, the same three (`docs/cloud-queue.md` ×2,
  `docs/av1/queue.md:180`), none from this change; comment budget passes. Only the page, the README's two lines and
  the line doc changed.

## B1 (blocker): the iPhone's web content process has a WebKit kill limit of 2 GB a page, not "7 GB plus 1 GB a page"

The page (§1, *The iOS limit*) and its Result say WebKit kills its web content process above
`ramSize() > 16 * GB ? 15 * GB : 7 * GB` plus a GB a page (`WTF/wtf/MemoryPressureHandler.cpp:111-130`), "above a phone's
RAM, so jetsam ends it first", and that no figure is stated. At `283b9ea4d` that code does not run on Cocoa (*read*):

* `MemoryPressureHandler::shrinkOrDie` is reached only from the periodic monitor, which `WebProcess.cpp:576-595`
  starts only under `#if ENABLE(PERIODIC_MEMORY_MONITOR)`. `PlatformEnable.h:513-515` defaults it to 0;
  `PlatformEnableCocoa.h` does not define it, nor do `Source/WebKit/Configurations/FeatureDefines.xcconfig` or
  `Source/WebCore/Configurations/FeatureDefines.xcconfig`; `OptionsGTK.cmake:134` and `OptionsWPE.cmake:88` turn it on.
  So the cited thresholds are the Linux ports'.
* What runs on iOS is the UI process's `MemoryFootprintMonitor` (`PlatformEnableCocoa.h:1017-1018`,
  `ENABLE_UIPROCESS_PERIODIC_MEMORY_MONITOR 1` except Mac Catalyst; started in `WebProcessPoolCocoa.mm:400-416`).
  `UIProcess/MemoryFootprintMonitor.cpp:54` polls every `30_s`; `:62-73` on an iPhone sets one limit for a foreground
  page, a background page and a pageless process: `configurationWithLimit(2 * GB)`, with the comment, verbatim:
  "On iOS, the jetsam limit can be 1.5GB (soft), 2GB (hard), or global Mach task limit based on device. Default to 2GB
  here to be safe." Desktop-class devices (iPads, `:89-93`) and a process that reports more than 3 GB available
  (`WebProcessProxyCocoa.mm:163-169`, the very lines *RR* §5 quotes) move to `kern.max_task_pmem` (`:76-83`). A page
  over the limit gets `didExceedActiveMemoryLimit` / `…Inactive…` (`:324-335`), which `WebProcessProxy.cpp:2918-2929`
  answers with `requestTermination(ProcessTerminationReason::ExceededMemoryLimit)`: the app sees
  `webViewWebContentProcessDidTerminate`.

**Why it blocks.** The brief asks for "what memory limit on iOS for the web content process"; the page answers with a
mechanism that is off on iOS and concludes "not found" where WebKit's own source gives 2 GB a page and a jetsam figure
of 1.5 GB soft, 2 GB hard (a comment in WebKit's source, *read*; Apple's documentation still states none; which iOS
release ships this monitor is not read). It also corrects *RR* §5 ("Apple states no figure"; the room "can be neither read
nor raised" holds, now with a number). The derived entitlement claim holds and is sharpened: WebKit's own limit on an
iPhone is 2 GB a page whatever the app is entitled to. A 30 s poll means a spike between polls meets jetsam first
(*derived*). For ROUTE-A-PROCESS-GONE: `memoryLimitForTesting` on the process pool's configuration (`:402-412`) is
WebKit's own lever to force this kill (private; a simulator only, *theory*).

## Minors (none blocks)

* **m1. The first version's own link has downsides the page leaves out.** The page sends item 4 to the loopback
  WebSocket but does not list its costs, already read in *PK* §1 ("Ports other apps can dial", *corrected 2026-12-25*)
  and in `shell-capacitor.md` (Android's cleartext leave for loopback). A line in §4 linking them, and a row in the table.
* **m2.** §1's private reasons list four; the header has a fifth,
  `_WKProcessTerminationReasonExceededSharedProcessCrashLimit` (iOS 18.2, `WKNavigationDelegatePrivate.h:48`).
* **m3.** `docs/lines/app.md`'s new entry says "a draft PR into this branch": PR 1072. Its trim of the S23 entry
  dropped "from that run's kit" from what is owed; harmless, but the kit is the sitting's input.

## One more downside on each system (looked for, sourced)

* **Android: 16 KB pages for our native library.** S25 `developer.android.com/guide/practices/page-sizes`, verbatim:
  "all apps targeting Android 15 (API level 35) and higher must support 16 KB memory page sizes on 64-bit devices on
  Google Play. Starting February 1, 2027, if your app updates don't support 16 KB memory page sizes, you won't be able to
  release these updates." and "NDK version r28 and higher compile 16 KB-aligned by default. … To support compiling 16
  KB-aligned shared libraries with Android NDK version r27 or lower, use the following linker flags: -Wl,-z,max-page-size=16384
  -Wl,-z,common-page-size=16384". The lab's Android builds pin `NDK_VERSION: 27.1.12297006`
  (`.github/workflows/app-client-cost.yml:61`, `app-shell-phone-cell.yml:70`, `change-old-connection.yml:70`) and no file
  in `lab/`, `client/` or `.github/` sets `max-page-size` (*read*, grep). Whether rustc's Android target aligns to 16 KB
  without the flag is **not read**; `readelf -lW` on the built `.so` decides it. A native app has it too; a page in the
  browser does not. Belongs in item 9 (upkeep) with Play's yearly target level (S26
  `support.google.com/googleplay/android-developer/answer/11926878`: "Starting August 31, 2026: New apps and app updates
  must target Android 16 (API level 36) or higher to be submitted to Google Play").
* **iOS: the page's cache gets a quarter of Safari's room in an app.** S27 `webkit.org/blog/14403/updates-to-storage-policy/`,
  verbatim: "Starting in Safari 17.0, and in WebKit apps for iOS 17, iPadOS 17 and macOS Sonoma: For a browser app, the
  origin quota is up to 60% of the total disk space. For other apps, the origin quota is up to 15%". The page's series
  cache (`client/transport/cache.js`) runs in the web view's store, so in route A on an iPhone it has up to 15 % of the
  disk against 60 % in Safari (*derived*; already in `docs/client/evidence/cache-in-opfs.md` §the quota table, not in
  this page). A native app keeps its own files under no origin quota; a page in Safari has 60 %. Belongs in item 7 or
  10, with the table's row.

## Verdict

Not ready to merge: B1. ROUTE-A-DOWNSIDES-FIX and ROUTE-A-DOWNSIDES-FIX-REVIEW appended. m1–m3 and the two downsides
above go into the same fix (each a line or two), since the fix reopens the page anyway.
