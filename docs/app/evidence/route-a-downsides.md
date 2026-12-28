# What route A costs or risks: the page kept whole in a web view, our Rust holding the connection

*Read 2026-12-27 by one session, from the platforms' own pages and WebKit's source at `283b9ea4d` (main, fetched
2026-12-27), on `claude/app-docs-gather` `90916d34f`. **Nothing was built or run for this page.** Labels as in
[`../README.md`](../README.md): **source** (quoted verbatim from the page named, §Sources), **read** (code read at the
commit named), **derived** (reasoned from those), **theory** (reasoned, not checked), **our reading** (a reason no
source states), **not found**. Pages already read are linked, not repeated: *RR*
[`resources-by-route.md`](resources-by-route.md), *PK* [`page-kept-whole.md`](page-kept-whole.md), *ST*
[`../how-the-app-is-stacked.md`](../how-the-app-is-stacked.md), *LS* [`link-share-or-pass.md`](link-share-or-pass.md),
*IM* [`iphone-memory-doors.md`](iphone-memory-doors.md), *RC* [`routes-compared.md`](routes-compared.md), *FT*
[`features-by-theory.md`](features-by-theory.md).*

Route A ([`../README.md`](../README.md) §A): the release's page runs whole in the system web view; a Rust library in the
app holds the QUIC connection and passes frames to the page by a link inside the phone. "A page in the browser" below
is the baseline 0 run in Chrome or Safari; "a native app" is route C, our Rust and native screens, no web view.

## The decision this serves

Whether route A's downsides, known in full, change the order in which routes are built (A first, the owner 12-25). An
item that a native app would not have, that the first version does not answer and that a phone could make frequent,
would argue for C on that system. None found here does by itself (§The table); two are owed a trial (items 1 and 4).

## 1. The page's process ended by the system

**Mechanism.** The page runs in a process apart from the app on both systems, which the system may end alone.

* **Android** (*source*, S1): `onRenderProcessGone` "Notify host application that the given WebView's render process
  has exited."; "The given WebView can't be used, and should be removed from the view hierarchy"; it returns "true if
  the host application handled the situation that process has exited, otherwise, application will crash if render
  process crashed, or be killed if render process was killed by the system." Why: `RenderProcessGoneDetail.didCrash()`
  "Indicates whether the render process was observed to crash, or whether it was killed by the system" (S2). The
  system kills it "to reclaim necessary memory", its priority by default the app's own (*RR* §5, 3j′, 3l′). For tests:
  "the application can call loadUrl("chrome://crash")" (S1).
* **iOS** (*source*, S10): "Web views use a separate process to render and manage web content. WebKit calls this
  method when the process for the specified web view terminates for any reason." The public method carries no reason.
  WebKit's private delegate does, `_webView:webContentProcessDidTerminateWithReason:` with
  `_WKProcessTerminationReasonExceededMemoryLimit`, `…ExceededCPULimit`, `…RequestedByClient`, `…Crash`,
  `…ExceededSharedProcessCrashLimit` (iOS 18.2) (*read*, S20; private, not for a store app: *our reading*). WebKit's own reasons are wider: `ExceededMemoryLimit`,
  `ExceededCPULimit`, `IdleExit`, `Unresponsive`, `Crash`, `ExceededProcessCountLimit` and more
  (`Shared/ProcessTerminationReason.h:33-49`, *read*).
* **The iOS limit, for the web content process** (*corrected 2026-12-27*). Said: WebKit kills its process above
  `ramSize() > 16 * GB ? 15 * GB : 7 * GB` plus a GB a tab (`WTF/wtf/MemoryPressureHandler.cpp:111-130`), above a
  phone's RAM, so jetsam ends it first, and no figure is stated. Refuted by WebKit's build flags: that code runs only
  under `ENABLE(PERIODIC_MEMORY_MONITOR)` (`WebProcess/WebProcess.cpp:576`), off by default
  (`WTF/wtf/PlatformEnable.h:513-514`) and set on only by the Linux ports, so those thresholds are not the iPhone's
  (*read*). What runs on iOS is the UI process's `MemoryFootprintMonitor` (`ENABLE_UIPROCESS_PERIODIC_MEMORY_MONITOR 1`,
  `WTF/wtf/PlatformEnableCocoa.h:1017-1018`): it polls every `30_s` and on an iPhone sets one limit,
  `configurationWithLimit(2 * GB)`, for a foreground and a background page alike, with the comment "On iOS, the jetsam
  limit can be 1.5GB (soft), 2GB (hard), or global Mach task limit based on device. Default to 2GB here to be safe."
  (`UIProcess/MemoryFootprintMonitor.cpp:53-73`, *read*). iPads, and a process that reports more than 3 GB available,
  move to the task limit `kern.max_task_pmem` (`:76-93`; `UIProcess/Cocoa/WebProcessProxyCocoa.mm:163-169`). Over the
  limit, WebKit ends the process as `ExceededMemoryLimit` (`UIProcess/WebProcessProxy.cpp:2918-2929`) and the app sees
  `webViewWebContentProcessDidTerminate` (*read*). **So**: on an iPhone the page's process is ended at 2 GB by WebKit,
  and the comment puts jetsam's own at 1.5 GB soft, 2 GB hard (a comment in WebKit's source, not Apple's documentation,
  which still states none); between two polls a spike meets jetsam first (*derived*). Which iOS release ships this
  monitor is **not read**.
* **Does the increased-memory entitlement reach the page's process?** The entitlement tells "the system that some of
  your app’s core features may perform better by exceeding the default app memory limit" (*source*, S11): it is the
  app's. The web content process is WebKit's own signed binary (`com.apple.WebKit.WebContent`), and WebKit's
  entitlement script grants it no `increased-memory-limit` (`Scripts/process-entitlements.sh`, grep: no hit, *read*).
  **So** (*derived*, Apple does not say it): the entitlement raises the app's limit, where route A keeps our Rust, and
  not the page's, where the frames and decoders sit.

**What is lost.** Everything the page holds: its script state, its WebAssembly heaps, the decoded frames and the canvas,
and its end of the link (*derived*). The app's Rust keeps its QUIC session (*derived*), so the reload re-asks over a
live connection, unless the system took the app too.

**How often.** Not documented on either system (**not found**). Under memory pressure, larger series make it likelier
(*theory*).

**Others.** A page in the browser has it too: Chrome and Safari show their own "page crashed" screen and reload
(*our reading*); the reader's tab is lost the same way. A native app has no second process to lose; its frames die only
with the app (item 2).

**The first version.** *PK* §8: iOS reloads the page in `webViewWebContentProcessDidTerminate` (~3 Swift lines),
Android makes a new web view in `onRenderProcessGone` (~8 Kotlin lines) (*theory*, counts). Today's lab shells only log
it: Android returns `true` and loads nothing, iOS logs "content process terminated" and leaves the view blank
(`lab/viewer-shell/android/app/src/main/kotlin/net/wtpacs/viewershell/MainActivity.kt:251-255`, `lab/viewer-shell/ios/Shell.swift:266`, *read*).
**Open:** the recovery, forced on an emulator and a simulator, is row ROUTE-A-PROCESS-GONE (queued).

## 2. The app's own process ended

**Mechanism.**

* **Android, background** (*source*, S6): "the system may destroy the application process while the user is away
  interacting with other apps. In such a case, the host activity is destroyed, along with any state stored in it. When
  the user relaunches the app, the screen is unexpectedly in a clean state." Cached processes "can be killed by the
  system at any time" (*ST* §1, G1).
* **Android, foreground**: a foreground process is "only killed as a last resort if memory is so low that not even these
  processes can continue to run" (*source*, S5). Two more ends particular to a web view: an unhandled renderer death
  kills the app (item 1, S1), and an update of the WebView package does (item 6, S4).
* **Android, rotation**: "by default the system destroys the host activity when such a configuration change occurs,
  wiping away any UI state stored in it" (*source*, S6). Not a process end, but the web view is destroyed with the
  activity and the page reloads, unless the manifest claims the change (*derived*). The lab's web view
  shells claim it (`android:configChanges="orientation|screenSize|…"`: `lab/viewer-shell`, `lab/page-through-our-proxy`,
  `lab/shells/react-native-page`, *read*); `lab/devices/app-shell-probe` does not.
* **iOS**: "If the system jettisons your app due to memory pressure while the app is visible, it will look like your
  app crashed"; in the background, `vm-pageshortage`: "The system experienced memory pressure and needed to free
  background process memory for the current foreground app" (*source*, S12). The watchdog "terminates apps that block
  the main thread for a significant time" (*source*, S13). On a memory warning: "If your app does not release enough
  memory during low-memory conditions, the system may terminate it outright" (*source*, S15).

**What is lost.** All of it: the connection, the relay, the page. Coming back is a cold start: a new handshake, the
page loaded again, the series asked again (*derived*). Where the reader was (series, frame, window) survives only if the
app saves it: UIKit restores "your views and view controllers from the preserved data" (*source*, S14), the page's
state not among them (*derived*); `WKWebView.interactionState` keeps "the current state of interaction" (*source*, S16),
whose content for a script's state is **not documented**.

**Others.** A native app has it too, identically. A page in the browser has the same on a phone, where the browser is
an app (*derived*). Route A's own share: its total memory is larger (item 7), which makes a kill under pressure likelier
(*theory*), and its app dies also for the page's reasons (items 1 and 6 on Android).

**The first version.** Nothing saved: a cold start re-opens the list (no saving step in *PK* §6's work list, *read*). The
reader's place in a series is the page's state, and the page already keeps what it keeps in the browser.
**Open:** whether the place should survive a kill; no source decides it, the owner's product choice.

## 3. The app suspended or frozen: QUIC, sockets, shared memory

Read in full in *PK* §8, not repeated: Android freezes a cached app 10 s after it is cached and closes its live
non-loopback TCP sockets when all its processes are frozen (A2, A3); iOS suspends the app about 5 s after it leaves and
may reclaim any socket, UDP included (I1, I3); WebKit holds a background web process at most `processSuspensionTimeout
{ 20_s }` (I4). The QUIC session dies of silence after 30 s, as the page's own does in a browser.

* **Shared memory, frozen** (*theory*): a mapping is memory, not a socket; nothing in the pages read closes it at a
  freeze or a suspension. Whether Android freezes the isolated renderer with the app is **not found** (A2 speaks of
  "all processes for a particular app"); on iOS the web content process is suspended on WebKit's
  timer, the app on UIKit's, so for up to the 20 s one side may write while the other sleeps (*derived* from I1, I4).
* **Others.** A page in the browser loses the same QUIC session, held by the browser instead. A native app loses the
  same socket and session; it has no link and no second process to bring back (*derived*).
* **The first version** (*corrected 2026-12-27*: it gave *PK* §8's re-bind as the first version's; that table is the
  loopback's form, which *PK* §1 at `c523860f46` keeps as the fallback). On the iPhone the scheme leaves no socket of
  ours to reopen at a return, only the network's own re-dial; on Android the frames cross no socket, but the page server
  stays a loopback socket in both designs (*PK* §1, the two designs' table, *derived*). The shared memory and its journal
  across a freeze: the bullet above, *theory*. The fallback keeps *PK* §8's table: an endpoint per page session, the
  relay closing the page's WebSocket when QUIC ends, the listener re-bound at the return (~12 Rust, 8 Kotlin, 9 Swift
  lines, *theory*). One emulator cell measured, of the loopback (*PK* §8). **Open:** on a phone, nothing; for the
  scheme, the port and the journal, no cell away and back.

## 4. Work crossing the app's main thread and the page's, link by link

*Corrected 2026-12-27:* titled "Work crossing the app's UI thread and the page's main thread, on the iPhone", it gave
the loopback WebSocket as the first version's link; the reviewed choice is *PK* §1 at `c523860f46`, and Android's
links are added.

**Mechanism, iPhone.** The app side: `WKWebView` is declared `@MainActor class WKWebView`, `WKURLSchemeHandler` `@MainActor
protocol`, `WKScriptMessageHandler` `@MainActor protocol` (*source*, S17's declarations); `evaluateJavaScript`'s
"completion handler always runs on the app's main thread" (*source*, S18). `WKURLSchemeTask` is not `@MainActor`, but
each of its calls runs `callOnMainRunLoopAndWait` (`UIProcess/API/Cocoa/WKURLSchemeTask.mm:40-48`, *read*; *FT* [w19]):
our network thread may call it, then waits until the app's main thread has run it. The page side: every door into
the page waits for the page's main thread but a WebRTC data channel ending in its worker (*IM* §Verdict, *measured* on
simulators).

**So** (*derived*): through the app's scheme, a frame crosses two main threads, the app's (where the reader's touches
land) and the page's (where the viewer's controller runs), and a busy one delays the next frame; through a loopback
WebSocket, neither of the app's, only the page's (Network.framework or our socket on our own thread, *theory*). A
blocked app main thread is also a watchdog kill (S13).

**Mechanism, Android** (*measured*, *PK* §1's S23 sitting, kit run 51923069213: one S23, Android 16, WebView 159, client
and server both on the phone over loopback, one series, two rounds; s of busy time a GiB, decode off / on). The port
pays Chromium's send on the app's UI thread at every message; the journal pays only the port's control and a wake to a
reader asleep (*PK* §1's table, *derived* from `AppWebMessagePort`).

| link | the app's UI thread | the renderer's main thread |
| --- | --- | --- |
| shared memory with its journal | 0.797 / 0.98 | 0.648 / 1.192 |
| shared memory, a notice a write | 1.207 / 1.188 (decode on: 1 round) | 0.683 / 1.148 |
| the message port | 1.227 / 1.549 | 0.663 / 1.192 |
| the loopback WebSocket | 0.069 / 0.089 | 0.569 / 1.247 |
| the page's own WebTransport (no app) | 0.104 / 0.134 | 0.544 / 1.212 |

**Others.** A page in Safari or Chrome: one main thread, the page's; the network is the browser's. A native app: one
main thread for the screen, the network on its own threads; no crossing.

**How often.** Each frame through the scheme or the port; through the journal, the wakes only (*derived*). On an
iPhone the delay's size is **not measured**; the page's main thread's cost a MiB on a simulator is below.

**The first version, link by link** (*PK* §1 at `c523860f46`; *corrected 2026-12-27*: it read "The loopback WebSocket
(*PK* §1), which crosses no app main thread (*derived*); the scheme is the fallback behind `TransportSession` (*PK*
§5)"). Each cost below is a reason against its link, stated; none changes the choice, which *PK* §1 makes on the
whole of its measures.

* **Android, shared memory with its journal**, where the web view offers it and the page reports itself isolated: the
  app's UI thread at 0.797 s a GiB decode off and 0.98 on, 11 to 12 times the loopback's 0.069 and 0.089; the
  renderer's main thread decode off 0.648 against the loopback's 0.569, decode on level (1.192 against 1.247)
  (*measured*, the S23 sitting above).
* **Android, else the message port**: the app's UI thread at 1.227 and 1.549 s a GiB, the most of the four links, 17
  to 18 times the loopback's (*measured*, the same). An app whose UI thread is blocked long is not answering the
  reader; Android's rule for it is **not read** here (§Fixtures).
* **iPhone, the app's scheme**: every frame through both main threads (above), the app's waiting in
  `callOnMainRunLoopAndWait`; the page's main thread pays **3.00 ms a MiB** to `fetch` a frame into an `ArrayBuffer`
  (*measured*, one iOS 27.2 simulator, run 52155015626, *IM* §Results; behaviour and ratios within that job, no
  iPhone's time). That run's review found the scheme's app building its 1 MiB frame at every fetch, inside the timed
  loop, so the 3.00 may be overstated (*theory*: 0.5 to 1 ms of it); a rerun with the frame built once is owed. The
  app's main thread's share is **not measured**.
* **iPhone on iOS 27, the named buffer** (not in the first version: its link is designed, *IM* §The named buffer as a
  link, *theory*, not built): live, one way, read on the page's main thread only, **1.19 ms a MiB** to turn into bytes
  against the scheme's 3.00, 0.4× (*measured*, run 52155015626, the same caveat); our worker cannot read it (*measured*,
  `typeof self.webkit` undefined). Each frame's notice and the page's answer are script messages, which pass the app's
  main thread, the bytes not (*derived*, S17). The page must not keep the string past its pass: a held string changes
  under it (*measured*). WebKit's next train shares only a span whose start and end are page-aligned, and otherwise
  hands the page a copy (*read* by that run's review at WebKit-7626.1.17.10.8, `wrapMapWithZeroedEdges`; not re-read
  here). iOS 26 has no app side to it: the scheme there.
* **The loopback WebSocket, the fallback on both**: no app main thread crossed (*derived* on iOS; *measured* on the S23,
  above). Its own costs, read before: ports other apps on the phone can dial, the relay's and on Android the page
  server's (*PK* §1, *Ports other apps can dial*), and on Android the cleartext leave for loopback
  (`android:usesCleartextTraffic="true"`, `lab/viewer-shell/android/app/src/main/AndroidManifest.xml:7`;
  [`shell-capacitor.md`](shell-capacitor.md)). **Open:** whether WebKit lets a page on the app's scheme open
  `ws://127.0.0.1` on a phone is **not documented** (*FT* [w21b]); the simulator trial is in §Results of the README.

## 5. Shared memory on Android: an alpha library, an allowlist, contents untrusted

* **Alpha, Android's definition** (*source*, S7): "Alpha releases are functionally stable, but may not be
  feature-complete. While a release is in alpha, APIs may be added, removed, or changed." A beta "cannot use
  experimental compiler features" and its "Dependencies on other libraries must be beta, rc, or stable versions. No
  alpha dependencies are allowed." `androidx.webkit.SharedArrayBuffer` is "Added in 1.19.0-alpha04" (S9); what keeps it
  alpha, **not found** (*LS*).
* **The allowlist's security note** (*source*, S8, `Profile.setCrossOriginIsolatedAllowlist`): "WebView does not enable
  this feature by default because WebView does not support renderer process isolation. By calling this API, you
  acknowledge that it is OK to relax this security guarantee and allow pages to use cross-origin-isolated APIs, for
  example SharedArrayBuffer even if they are running in a shared renderer process. For this reason, you should only use
  this API with origins you trust. You should also avoid using the wildcard matcher ("*")".
* **Contents untrusted** (*source*, S9): "Shared memory provides no notification when its contents change."; "Any web
  content that holds this buffer can write arbitrary data into it at any time. Treat the contents as untrusted input."
  **So** (*derived*): our Rust may not read a length or an offset back from the shared region without bounding it; a
  ring the page can write is a ring the page can corrupt.
* **Web views without it**: the feature is behind `WebViewFeature.WEB_MESSAGE_SHARED_ARRAY_BUFFER` (S9), so an older
  WebView has none; the version that first answers yes is in *LS* (WebView 159 and 162 tried).
* **Others.** A page in the browser has neither the allowlist nor this class. A native app shares memory within its own
  process with none of these terms.
* **The first version** (*corrected 2026-12-27*: it read "Does not use it: the loopback WebSocket (*PK* §1)."). It uses
  it, with its journal, where the web view offers the feature and the page reports itself isolated, else the message
  port (*PK* §1 at `c523860f46`, the order of fallbacks). So the three terms above are the first version's own on
  Android, reasons against it stated, not a change of it: a product way on an alpha (the README's owner choice 3 asks
  whether one may rest on it); an allowlist naming our page's origin only, never `"*"`; and every word read back from
  memory the page can write treated as untrusted. In the lab's carrier the journal's slot is a counter the page can
  write, taken modulo the slot count, and where a frame goes is kept in Rust, a place given back only if Rust holds it,
  not read back from the ring (`lab/viewer-shell/android/carrier/src/lib.rs:64-74`, `:98-205`, *read*), so a page that writes them can stall or spoil its
  own frames but not make our Rust write outside the mapping (*derived*). Its main threads' costs are item 4's.
  Nothing to fix now.

## 6. The web view updating apart from the app

* **Android** (*source*, S3): "Since Android Lollipop, WebView has been an updatable system component"; on devices with
  Google's services "Vendors … must use Google's provided WebView configuration … to ensure Google can deliver WebView
  updates to users". And (*source*, S4, `WebViewCompat.getCurrentWebViewPackage`): "If the WebView package changes, any
  app process that has loaded WebView will be killed. The next time the app starts and loads WebView it will use the new
  WebView package instead." So an update kills a running app, foreground or not (*source* says "any").
* **Which versions.** Android 10 and later: the standalone WebView, Stable by default, Beta, Dev and Canary selectable
  (S3's table); the oldest WebView of the page's floor is 120 ([`features-by-route.md`](features-by-route.md), corrected 12-24). How often: each update Play
  installs; the cadence is **not read** here.
* **iOS**: the web view is the system's WebKit and changes with iOS: "Safari 26.1 is available for iOS 26.1" and its
  notes list "Fixed a crash when an app uses WKWebView::loadRequest API on background threads" (*source*, S19); "On iOS,
  iPadOS, and visionOS, you can update to Safari 26.6 as part of the OS update" (*source*, S21). That `WKWebView`
  carries exactly Safari's engine on the same iOS: *our reading* (no Apple sentence found).
* **Others.** A page in the browser changes with the browser, the same engine; a native app's own code changes only
  when we ship it (its system libraries change with the OS).
* **Our answer.** The page already runs on every engine it meets in the browser, checked by the gate in headless
  Chromium; the app adds no engine of its own (*derived*). A kill at an update is item 2's cold start. **Open:** no
  trial of a WebView update under a running app; the source is plain enough that none is owed (*our reading*).

## 7. Two processes' memory against one

Measured on one emulator and read in full in *RR* §1, §4 and §5, not repeated: the app with the page kept used about
1.98× the memory at peak and 1.73× the processor of an app with no page (*measured*, an emulator, the network on the
test computer); on iOS nothing measured. What this page adds: on iOS the page's share sits in the one process whose
limit neither the app's call measures nor the entitlement raises, and which WebKit ends at 2 GB on an iPhone (item 1,
*read*, *derived*). **Open:** both systems on a
phone (*RR* §7's predictions).

**The page's disk, iOS** (*source*, S27): "Starting in Safari 17.0, and in WebKit apps for iOS 17, iPadOS 17 and macOS
Sonoma: For a browser app, the origin quota is up to 60% of the total disk space. For other apps, the origin quota is up
to 15% of the total disk space." The page's series cache (`client/transport/cache.js`) lives in the web view's store, so
in route A on an iPhone it has up to 15 % of the disk against Safari's 60 % (*derived*; the quota table is
[`../../client/evidence/cache-in-opfs.md`](../../client/evidence/cache-in-opfs.md)). A native app keeps its own files
under no origin quota.

## 8. Apple's review rules on an app that is mostly a web view

Quoted in *RC* §5, not repeated beyond the two that bear hardest (*source*, S22, "Last Updated: October 16, 2026"):
4.2 "Your app should include features, content, and UI that elevate it beyond a repackaged website. If your app is not
particularly useful, unique, or “app-like,” it doesn’t belong on the App Store."; 4.2.2 "Other than catalogs, apps
shouldn’t primarily be marketing materials, advertisements, web clippings, content aggregators, or a collection of
links." And 2.5.2 against code fetched at run time (*RC* §5), which a bundled page meets (*PK* §5). **Our reading:** our
page is an application, not a website, and the app adds what the browser cannot (the network's choice, noticing); how
a reviewer applies 4.2 to one app is not known (*RC* §Fixtures). Google Play's rule bears less: "We don't allow apps whose primary purpose is to ... provide a webview of a website
without permission from the website owner", and the site is ours (*RC* §5, R3). A native app meets 4.2 more plainly; a page in the browser meets no review.

## 9. Upkeep: what is new to us

* **Pieces**: two shells (Kotlin, Swift), the relay library in Rust, its JNI and Swift bindings, the page server inside
  the app (Android), the isolation allowlist and headers (*PK* §4, §5).
* **QUIC and TLS are ours to update**: the app carries `wtransport` 0.7 with quinn and `ring` (`client/native/Cargo.toml:35`,
  *read*), so a fix in QUIC, TLS or its cryptography reaches readers only when we ship an app; in a browser Chrome and
  Safari ship them (*derived*). The certificate check moves into our code too (*PK* §6 step 2).
* **Signing and stores**: Apple 99 USD a year, Play 25 USD once, keys as CI secrets the owner must allow (*PK* §5).
  Play's review: "Certain apps may be subject to extended reviews, which may result in review times of up to 7 days or
  longer in exceptional cases" (*source*, S23). Apple's phased release "will release your app's update gradually over
  7 days" to "users with automatic updates" (*source*, S24).
* **16 KB pages for our native library** (*source*, S25): "all apps targeting Android 15 (API level 35) and higher must
  support 16 KB memory page sizes on 64-bit devices on Google Play. Starting February 1, 2027, if your app updates
  don't support 16 KB memory page sizes, you won't be able to release these updates."; "NDK version r28 and higher
  compile 16 KB-aligned by default."; for r27 or lower, "-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384".
  Most of the lab's Android builds pin NDK `27.1.12297006` (`.github/workflows/app-client-cost.yml:61` and others;
  `shell-capacitor.yml` and `flutter-app.yml` pin r28) and no file in `lab/`, `client/` or `.github/` sets
  `max-page-size` (*read*, grep). Whether rustc's Android target aligns to 16 KB without the flag is **not read**;
  `readelf -lW` on the built `.so` decides it. On the S23 an Android dialog lay over the app in every visit of the
  links' sitting, which *PK* §1 puts to the carrier's library not being aligned to 16 KB pages (its cause not read
  here). Play's target level moves yearly too: "Starting August 31, 2026: New apps
  and app updates must target Android 16 (API level 36) or higher to be submitted to Google Play" (*source*, S26).
* **Old apps against a new server** (*derived*): a reader keeps the app version they installed; no source read forces an
  update. The server then answers the oldest app still in use, where today it answers one page it serves itself.
* **Others.** A native app has all of these and more (its own screens, decoder and painter). A page in the browser has
  none of them.
* **Our answer.** The first version adds nothing to `client/`, so the page and the app's page are one (*PK* §5).
  **Open:** the version rule between the app and the server. Nothing to fix today: no app is shipped, and the rule
  belongs with the server's raw QUIC first message (*PK* §6 step 1), not yet built.

## 10. What page and app lose against the browser

* **Updates at once.** In the browser the page updates on its next load; in the app it updates with the app, through
  each store's review and the reader's own update (item 9) (*derived*, *PK* §5).
* **No install.** In the browser a link opens the viewer; in the app the reader installs it first, and a link opens it
  only if the app claims the link's address (*theory*; deep links not read here).
* **The browser's own work**: its updates of QUIC and TLS (item 9), its crash screen (item 1), its memory accounting of
  one page among tabs.
* **What stays**: the page is the same file, so a reader with only a browser keeps the browser's viewer while it is
  served (*PK* §5, the way back). The direction under study ships no browser product (the queue's rule, mobile first);
  so what is lost is lost only to the reader who will not install.

## The table

*Corrected 2026-12-27:* its rows 3, 4, 4′ and 5 gave the loopback WebSocket as the first version's link (row 4
read "the loopback, no app main thread", row 5 "not used"); the first version is *PK* §1's at `c523860f46`.

| item | the browser's page has it | a native app has it | our answer (first version) | untested |
| --- | --- | --- | --- | --- |
| 1 page's process ended | yes, the browser reloads | no | reload (iOS) or a new web view (Android), *PK* §8 | the recovery (ROUTE-A-PROCESS-GONE); how often; which iOS ships WebKit's 2 GB limit |
| 2 app's process ended | yes (the browser is an app) | yes | a cold start; no place saved | whether the place should survive |
| 3 suspended, frozen | the same session lost | the same | the network's re-dial, no socket of ours for the frames (Android's page server still one); the fallback: *PK* §8's re-bind | everything on a phone; the scheme, port and journal away and back |
| 4 main threads, by link | one, the page's | none crossed | Android: the journal, the app's UI thread 0.80 / 0.98 s a GiB (the port 1.23 / 1.55), S23 sitting, run 51923069213; iPhone: the scheme, both main threads, the page's 3.00 ms a MiB (iOS 27's named buffer 1.19, not in the first version), simulator run 52155015626 | the scheme's 3.00 with its frame built once; the app's main thread's share; any of it on an iPhone |
| 4′ the loopback's own costs (the fallback) | no | no | *PK* §1's fixed port and bind check; cleartext to loopback only (Android) | another app on the port; loopback from the app's scheme on a phone |
| 5 shared memory | no | in-process, no terms | used with its journal where offered and isolated, else the port; our origin alone on the allowlist; nothing read back from it that can send our Rust outside the mapping (the lab's carrier, *read*) | — (an owner choice) |
| 6 web view updates | yes, with the browser | no (OS libraries only) | the page runs on every engine; a kill is item 2 | none owed |
| 7 two processes' memory | one page among tabs | one process | none | both systems on a phone |
| 7′ the page's disk (iOS) | 60 % of the disk | its own files, no origin quota | none | — |
| 8 Apple's 4.2 | no review | met plainly | the network's choice and noticing | a reviewer's reading |
| 9 upkeep | none | more | one page, no `client/` change | the version rule with the server |
| 9′ 16 KB pages (Android) | no | yes | none yet | `readelf -lW` on the built `.so` |
| 10 against the browser | — | the same | the page kept servable | — |

## Fixtures and limits

Pages and source only: Android's developer pages and Chromium's WebView document (S1–S9), Apple's documentation
through its data pages (S10–S19, S22–S24), WebKit at `283b9ea4d`. Not read: Android's crash and ANR rules beyond S5,
deep links, Play's update rules; iOS's per-device jetsam limits beyond WebKit's comment (none found before either). Nothing here is a phone's
behaviour; how often each item happens is not known for any.

## Sources (fetched 2026-12-27 UTC, verbatim where quoted)

* S1 `developer.android.com/reference/android/webkit/WebViewClient#onRenderProcessGone(...)`.
* S2 `developer.android.com/reference/android/webkit/RenderProcessGoneDetail`.
* S3 `chromium.googlesource.com/chromium/src/+/HEAD/android_webview/docs/webview-providers.md`.
* S4 `developer.android.com/reference/androidx/webkit/WebViewCompat#getCurrentWebViewPackage(...)`.
* S5 `developer.android.com/guide/components/activities/process-lifecycle`.
* S6 `developer.android.com/topic/libraries/architecture/saving-states`.
* S7 `developer.android.com/jetpack/androidx/versions`.
* S8 `developer.android.com/reference/androidx/webkit/Profile#setCrossOriginIsolatedAllowlist(...)`.
* S9 `developer.android.com/reference/androidx/webkit/SharedArrayBuffer`.
* S10 `developer.apple.com/documentation/webkit/wknavigationdelegate/webviewwebcontentprocessdidterminate(_:)`.
* S11 `developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.kernel.increased-memory-limit`.
* S12 `developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports`.
* S13 `developer.apple.com/documentation/xcode/addressing-watchdog-terminations`.
* S14 `developer.apple.com/documentation/uikit/preserving-your-app-s-ui-across-launches`.
* S15 `developer.apple.com/documentation/uikit/uiapplicationdelegate/applicationdidreceivememorywarning(_:)`.
* S16 `developer.apple.com/documentation/webkit/wkwebview/interactionstate`.
* S17 `developer.apple.com/documentation/webkit/wkwebview`, `…/wkurlschemehandler`, `…/wkscriptmessagehandler`
  (their declarations).
* S18 `developer.apple.com/documentation/webkit/wkwebview/evaluatejavascript(_:completionhandler:)`.
* S19 `developer.apple.com/documentation/safari-release-notes/safari-26_1-release-notes`.
* S20 WebKit `283b9ea4d`: `Source/WebKit/UIProcess/API/Cocoa/WKNavigationDelegatePrivate.h:43-48,101`,
  `Source/WebKit/Shared/ProcessTerminationReason.h`, `Source/WTF/wtf/MemoryPressureHandler.cpp`,
  `Source/WebKit/WebProcess/WebProcess.cpp:576-595`, `Source/WebKit/Scripts/process-entitlements.sh`,
  `Source/WebKit/UIProcess/API/Cocoa/WKURLSchemeTask.mm`, `Source/WTF/wtf/PlatformEnable.h`,
  `Source/WTF/wtf/PlatformEnableCocoa.h`, `Source/WebKit/UIProcess/MemoryFootprintMonitor.cpp`,
  `Source/WebKit/UIProcess/Cocoa/WebProcessProxyCocoa.mm`, `Source/WebKit/UIProcess/WebProcessProxy.cpp`.
* S21 `webkit.org/blog/18178/webkit-features-for-safari-26-6/`.
* S22 `developer.apple.com/app-store/review/guidelines/` (4.2, 4.2.2).
* S23 `support.google.com/googleplay/android-developer/answer/9859751`.
* S24 `developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases/`.
* S25 `developer.android.com/guide/practices/page-sizes`.
* S26 `support.google.com/googleplay/android-developer/answer/11926878`.
* S27 `webkit.org/blog/14403/updates-to-storage-policy/`.

## For the owner, in plain words

Route A puts our page inside the phone's own web view and lets our Rust hold the connection. Its particular price is
that the page lives in a second process the phone can end by itself. On both phones the app is told only afterwards,
and it must rebuild the page or, on Android, the app dies with it; today's lab apps only write it in a log, and the
row after this one builds and forces the recovery. On the iPhone that second process is where the pictures and
decoders sit; WebKit's own code ends it at 2 GB on an iPhone (corrected: we first read a limit that runs only on
Linux), and the extra-memory permission an app can ask for raises the app's limit, not that process's, by WebKit's own
files (Apple does not say either). On Android, an update of the web view from the Play Store ends any app
using it, ours included, by Google's own page; it is then a fresh start, as after any other kill. On the iPhone, the
app's custom address for the page passes every piece through the app's main thread and waits there, and the page's
own main thread spends about 3 ms on each megabyte it fetches (a simulator, perhaps less once its test is made fair);
the first version uses that address anyway, as the reviewed choice, with the local socket kept as the fallback
(corrected: this said the first version uses the local socket). On iOS 27 a buffer the app shares with the page costs
the page's main thread about 1.2 ms a megabyte instead; it is designed, not built. On Android the first version shares
memory with the page where the web view allows it, else passes messages: both put work on the app's own screen thread,
about 11 and 17 times what the local socket does on the S23, though less processor in all. That shared memory is an
early ("alpha") library whose own page tells us to treat its contents as untrusted and to allow it only for origins
we trust; our lab code already keeps a misbehaving page from making it write outside the memory (corrected: this said
the first version does not use it). Two smaller ones: on the iPhone the page's store gets up to 15 % of the disk in an app against 60 % in
Safari, and from February 2027 Google Play refuses updates whose native library is not built for 16 KB pages, which a
check on the built library decides. The rest is what any app pays: the phone may kill or freeze it, stores review and sign it, and the
connection's security fixes become ours to ship rather than Chrome's or Safari's. Against the browser, the reader must
install it and gets our updates later. None of these is a reason by itself to drop A for a fully native app; how often
any of them happens on a phone is not known.
