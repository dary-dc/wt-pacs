# Memory signals a web viewer and an app can read: official sources

Researched 2026-12-24 (web only). Every quote is verbatim from the URL beside it. "read 2026-12-24" means the page
had no date, or I did not use its date. Browser support comes from MDN's browser-compat-data (BCD) API
(`https://bcd.developer.mozilla.org/bcd/api/v0/current/<key>.json`, snapshot `2026-12-24T00:02:11Z`, BCD 8.1.14).
In BCD, `false` means "not supported in any version".

At this snapshot the current releases are Chrome 159 (desktop and Android), Firefox 162 (desktop and Android), and
Safari on iOS 27.3 (released 2026-12-14). **iOS 26 exists, and iOS 27 is now the latest.** So "the two latest" are
26 and 27, not 18 and 26. No API below has Safari or iOS support in any version, so the version question changes
nothing.

Where a quote was paraphrased by the fetch tool and I could not get the raw text, I say so. Quotes taken from source
code or raw HTML that I downloaded and searched are exact.

---

## 1. Device memory: `navigator.deviceMemory` and `Sec-CH-Device-Memory`

**Spec**: W3C Device Memory, https://www.w3.org/TR/device-memory/. It is now a **W3C Discontinued Draft dated
20 October 2026**: "Publication as a Discontinued Draft implies that this document is no longer intended to advance
or to be maintained."
- Algorithm: "Let deviceMemory be physicalDeviceMemory / 1024.0." The value rounds to the nearer power of two: "If
  physicalDeviceMemory − lowerBound ≤ upperBound − physicalDeviceMemory, then deviceMemory's value is lowerBound."
- Clamping: "If deviceMemory < minimumLowerBound, then deviceMemory is minimumLowerBound." / "If deviceMemory >
  maximumUpperBound, then deviceMemory is maximumUpperBound." The bounds are "implementation-defined".
- Privacy: "the reported value is rounded to a single significant bit".
- Secure context: "will only be available to HTTPS secure contexts". The IDL is `[SecureContext]`,
  `[Exposed=(Window,Worker)]`.
- Header: Sec-CH-Device-Memory "indicates the client's approximate amount of device memory (RAM) in GiB".
  `Sec-CH-Device-Memory = sf-decimal`.

**MDN**, https://developer.mozilla.org/en-US/docs/Web/API/Navigator/deviceMemory (last modified Nov 6, 2026):
"A floating point number coarsened to a power of two value, clamped to implement-defined limits." It is also marked
"Limited availability" and "available only in secure contexts".

**Chrome 147 changed the values**, https://developer.chrome.com/release-notes/147 (read 2026-12-24): "Android: 1, 2,
4, 8" / "Others: 2, 4, 8, 16, 32" / "These values replace the old values of 0.25, 0.5, 1, 2, 4, and 8, which have
grown outdated." BCD carries the same note on `api.Navigator.deviceMemory`: "From Chrome 147, reported values are 2,
4, 8, 16, and 32." (desktop) and "From Chrome 147, reported values are 1, 2, 4, and 8." (Android and WebView).

**Support (BCD)**

| key | Chrome | Chrome Android | WebView Android | Firefox / Firefox Android | Safari / Safari iOS |
|---|---|---|---|---|---|
| `api.Navigator.deviceMemory` | 63 | 63 | 63 | no | no |
| `http.headers.Sec-CH-Device-Memory` | 97 | 97 | 97 | no | no |

What it means for us: on Chrome, the value is a device class (≤8 on Android, ≤32 on desktop, power of two). It says
nothing about memory that is free now. Firefox and Safari do not have it.

## 2. Memory free now

**No web API reports free system memory or a per-tab budget. None was found in any spec or on MDN.**

The only number is `performance.memory`. It is Chrome-only, non-standard, and covers only the JS heap.
https://developer.mozilla.org/en-US/docs/Web/API/Performance/memory (last modified Aug 21, 2026):
- It is marked "Deprecated" and "**Non-standard:** This feature is not standardized."
- "The API is only available in Chromium-based browsers."
- `jsHeapSizeLimit`: "The maximum size of the heap, in bytes, that is available to the context."
- `totalJSHeapSize`: "The total allocated heap size, in bytes."
- `usedJSHeapSize`: "The currently active segment of JS heap, in bytes."
- BCD support: Chrome 7, Chrome Android 18, WebView 4.4. Firefox and Safari: no.

It does not cover ArrayBuffer backing stores, WASM memory, decoded images or GPU memory. That inference is mine,
from "JS heap" in the definitions; MDN does not list what is excluded.

## 3. A pressure signal

**Compute Pressure measures CPU only.** https://www.w3.org/TR/compute-pressure/ is a W3C Candidate Recommendation
Draft dated 21 November 2026. "The specification currently defines the valid source types as the central processing
unit". `"cpu"` "represents the average pressure of the central processing unit across all its cores." The fetched
text never mentions memory. Its "serious" state mentions thermals: "The system may be throttling as a countermeasure
to reduce thermals." BCD for `api.PressureObserver`: Chrome 125 (desktop only). Chrome Android, WebView, Firefox and
Safari: no.

**Memory Pressure proposal (WICG)**, https://raw.githubusercontent.com/WICG/memory-pressure/master/explainer.md
(read 2026-12-24): "The intent of this API is to expose the memory pressure events received by the system to web
applications." The explainer has no status line, and BCD lists no browser that ships it. **No shipped page-visible
memory-pressure event exists in any browser: not found.**

**`measureUserAgentSpecificMemory()`** returns a measurement (`bytes`, a `breakdown` with `attribution`, and
`types`), not a pressure signal. MDN: "`types`: An array of implementation-defined memory types associated with the
memory." The example shows `["DOM", "JS"]`. See §4.

**Page Lifecycle**, https://developer.chrome.com/docs/web-platform/page-lifecycle-api (published Dec 1, 2023, last
updated Oct 16, 2026):
- "Modern browsers today will sometimes suspend pages or discard them entirely when system resources are
  constrained."
- "A page is in the discarded state when it is unloaded by the browser in order to conserve resources."
- "The discarded state is not observable by developers at the time a page is being discarded." The transitions into
  discarded are listed as "(no events fired)".
- "From Chrome 68 the `document` object now includes a `wasDiscarded` property on desktop Chrome."
- `freeze`: "The page has just been frozen." `resume` is shown in an example whose comment reads "The page has been
  unfrozen."
- BCD for `api.Document.wasDiscarded` and `api.Document.freeze_event`: Chrome, Chrome Android and WebView 68.
  Firefox and Safari: no.

**Chrome's own posts on discarding:**
- https://developer.chrome.com/blog/memory-and-energy-saver-mode (Chrome 108 era, read 2026-12-24): "Chrome will
  proactively discard tabs that have been unused in the background for some time." Before Memory Saver, discarding
  happened only when "it was only done in situations where the system was under memory pressure." "If the user
  revisits that tab, the page will be reloaded automatically." It also says "it is possible to detect that a tab was
  discarded after a user returns to it and the page is reloaded". You can test this by "visiting `chrome://discards`
  in a separate tab or window". These quotes came through the fetch tool.
- https://developer.chrome.com/blog/tab-discarding (about 2015, Chrome 46): discarding happens "when it's detected
  that system memory is running pretty low". "If you navigate back to a tab that's been discarded, it'll reload when
  clicked."

## 4. A tab's own use: `performance.measureUserAgentSpecificMemory()`

- **Spec**, https://wicg.github.io/performance-measure-memory/ ("Draft Community Group Report, 28 May 2021"; "It is
  not a W3C Standard nor is it on the W3C Standards Track"). The IDL is tagged `CrossOriginIsolated`, and the
  algorithm asserts that "the current Realm's settings objects's cross-origin isolated capability is true". The spec
  only says "Start asynchronous implementation-defined memory measurement." It does not mention garbage collection or
  timing.
- **web.dev**, https://web.dev/articles/monitor-total-page-memory-usage (read 2026-12-24; fetch-tool quotes):
  - "It relies on cross-origin isolation, which a web page can activate by setting COOP+COEP headers."
  - "the API does not resolve the result promise immediately and instead waits for the next garbage collection."
  - The forced-GC timeout is "currently set to 20 seconds, though may happen sooner."
  - "The value includes JavaScript and DOM memory of all iframes, related windows, and web workers in the current
    process."
  - "Currently the API is supported only in Chromium-based browsers, starting in Chrome 89."
- **MDN**, https://developer.mozilla.org/en-US/docs/Web/API/Performance/measureUserAgentSpecificMemory (last
  modified Nov 30, 2025): "your document must be in a secure context and cross-origin isolated." "it's better to make
  periodic calls". The example calls it "once every five minutes at a random interval".
- **BCD**: Chrome, Chrome Android and WebView 89. Firefox, Firefox Android, Safari and Safari iOS: no.

What it means for us: it can be used only on Chrome, only with COOP+COEP, and its answer arrives seconds late (up to
about 20 s). It does not cover GPU memory, which web.dev does not mention.

## 5. What the browser does to a tab over its limit

**Chrome desktop: the sad tab.** Strings from Chromium source
(`components/new_or_sad_tab_strings.grdp` and `chrome/browser/ui/sad_tab.cc`, main branch, read 2026-12-24):
- `IDS_SAD_TAB_TITLE`: "Aw, Snap!". `IDS_SAD_TAB_MESSAGE`: "Something went wrong while displaying this webpage."
- After a repeated crash by out-of-memory: `IDS_SAD_TAB_OOM_TITLE`, "Not enough memory to open this page". The source
  comment says: "Only Windows has OOM sad tab strings."
- Its messages: "Try closing other tabs or programs to free up memory." / "Try exiting other programs to free up
  memory."
- The error line: "Error code: <ERROR_CODE>".
- Termination kinds that produce an OOM sad tab: `TERMINATION_STATUS_OOM`, `TERMINATION_STATUS_EVICTED_FOR_MEMORY`,
  `TERMINATION_STATUS_PROCESS_WAS_KILLED_BY_OOM`.

**Chrome on Windows: the renderer's job memory limit is effectively unbounded.**
`sandbox/policy/win/sandbox_win.cc` (read 2026-12-24): `case Sandbox::kRenderer: // Allow up to 1 TB for the
renderer process. return 1024 * GB;` (64-bit builds). What actually stops a tab is system memory, not a fixed cap.
For other platforms, no per-renderer cap was found.

**V8: a failed ArrayBuffer allocation throws a RangeError.** The language spec,
https://tc39.es/ecma262/ (CreateByteDataBlock), says "If it is impossible to create such a Data Block, throw a
RangeError exception." V8 (`src/builtins/builtins-arraybuffer.cc`, `src/common/message-template.h`) raises it with
`NewRangeError(MessageTemplate::kArrayBufferAllocationFailed)`, message `"Array buffer allocation failed"`. MDN's
ArrayBuffer() page (last modified Oct 26, 2026) lists RangeError only for sizes that are too large or negative. It
does not mention allocation failure.

**Chrome desktop discarding** is covered in §3: no event before it, then a reload and `document.wasDiscarded === true`
after.

**Chrome on Android: renderer priority and the low-memory killer.** Chromium source,
`content/public/browser/android/child_process_importance.h`: "Each importance results in a service binding with
different service binding flags to tell the priority of the renderer process to Android system." Its values are
`NORMAL`, `NOT_PERCEPTIBLE`, `MODERATE` and `IMPORTANT`. Android's memory-management page,
https://developer.android.com/topic/performance/memory-management (last updated 2026-09-21), says the kernel "uses the
low-memory killer (LMK) to do this", and: "Background apps are first to be killed, and system processes are last to
be killed." I found no official Chrome text describing what a page sees after its Android renderer is killed.
`wasDiscarded` is in BCD for Chrome Android 68, but the Chrome docs quote above says "on desktop Chrome".

**Safari on iOS (WebKit).** No webkit.org blog post on web-content memory limits was found. No Apple document states
the web content process's jetsam limit: **not found**. The "A problem repeatedly occurred" reload text appears in
Safari's closed UI, so I could not find it in an official source: **not found**.

WebKit's own source does have footprint thresholds. `Source/WTF/wtf/MemoryPressureHandler.cpp` (main, read
2026-12-24):
- iOS policy thresholds: `s_conservativeThresholdFraction = 0.5`, `s_strictThresholdFraction = 0.65`.
- Their base: `baseThreshold(std::min(3 * GB, ramSize()))`.
- On reaching those thresholds WebKit releases memory internally (`releaseMemory(Critical::Yes…)`). No page-visible
  event is fired.
- A separate kill path logs "Unable to shrink memory footprint of process (%zu MB) below the kill thresold (%zu MB).
  Killed".
- That kill path is compiled only under `ENABLE(PERIODIC_MEMORY_MONITOR)`, which is on for the GTK, WPE, Windows and
  PlayStation ports. I could not confirm that it applies on iOS, where Apple's jetsam (§8) governs.

**Firefox desktop: tab unloading.** Firefox source docs, `browser/components/tabbrowser/docs/tab-unloading.md` via
https://searchfox.org/firefox-main/source/browser/components/tabbrowser/docs/tab-unloading.md (read 2026-12-24):
- "Tab Unloading is a feature that automatically unloads tabs to prevent Firefox from crashing due to insufficient
  memory when the system's available memory is low."
- "Firefox basically unloads tabs in least-recently-used order, excluding tabs playing media, using
  Picture-in-Picture, or using WebRTC."
- If no tab can be unloaded, the browser "triggers the internal memory-pressure warning allowing the browser's
  subsystems to reduce their memory use". That warning is internal and is not exposed to pages.
- `about:unloads` shows the order.
- `browser/app/profile/firefox.js`: `#if defined(XP_MACOSX) || defined(XP_WIN) pref("browser.tabs.unloadOnLowMemory",
  true); #else … false`. So it is **on by default on Windows and macOS, off on Linux**.

The Hacks post, https://hacks.mozilla.org/2021/10/tab-unloading-in-firefox-93/ (Oct 5, 2021), says an unloaded tab
"will be automatically reloaded when it is next selected." **Firefox has no `wasDiscarded` (BCD), so the page cannot
tell after the fact.**

**Firefox Android (GeckoView).** `GeckoSession.java`, `ContentDelegate.onKill`: "The content process hosting this
GeckoSession has been killed. The GeckoSession is now closed and unusable." … "no state is preserved". That is
visible to the embedding app, not to the page.

**What the page sees, on every browser:** nothing before the kill or discard. After it:
- a sad tab (Chrome), or the tab simply reloads;
- `document.wasDiscarded` on Chrome only;
- an allocation that fails while the tab is still alive throws a RangeError (ArrayBuffer, WASM; see §6).

## 6. WASM memory

WebAssembly JS API, https://webassembly.github.io/spec/js-api/ (Editor's Draft, 11 December 2026), §8 limits:
- "The maximum size of a 32-bit memory is 65,536 pages (4 GiB)."
- "The maximum size of a 64-bit memory is 262,144 pages (16 GiB)."
- "In practice, an implementation may run out of resources for valid modules below these limits."

Failure modes:
- `grow`: "If store is error, throw a RangeError exception." The constructor: "If allocation fails, throw a
  RangeError exception."
- Out of memory (§7.2): "A failed allocation of a large table or memory may either result in a RangeError, as
  specified in the Memory grow() and Table grow() operations returning -1 as the memory.grow instruction UA-specific
  OOM behavior".
- Core spec, https://webassembly.github.io/spec/core/exec/instructions.html (WebAssembly 3.0, 2026-12-11): memory.grow
  will "or fail, returning −1. Failure must occur if the referenced memory instance has a maximum size defined that
  would be exceeded. However, failure can occur in other cases as well. In practice, the choice depends on the
  resources available to the embedder."

MDN, https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/Memory/grow (May 14, 2026),
gives RangeError "If the current size added with `delta` exceeds the Memory instance's maximum size capacity." Pages
are "64KiB in size".

iOS or Safari WASM memory limits: **not found** in any official source.

## 7. GPU memory

**No web API reports GPU memory, in WebGL or WebGPU.** In WebGPU, https://www.w3.org/TR/webgpu/ (updated 16 November
2026), `GPUAdapterInfo` exposes only `vendor`, `architecture`, `device`, `description`, `subgroupMinSize`,
`subgroupMaxSize` and `isFallbackAdapter`. The limits are per-object, not a memory budget: "maxBufferSize … 268435456
bytes (256 MiB) The maximum size of size when creating a GPUBuffer."

**WebGPU reports allocation failure.** "GPUOutOfMemoryError is a subtype of GPUError which indicates that there was
not enough free memory to complete the requested operation. The operation may succeed if attempted again with a lower
memory requirement (like using smaller texture dimensions), or if memory used by other resources is released first."
A page catches it with `pushErrorScope("out-of-memory")`.

**WebGPU device loss**: `enum GPUDeviceLostReason { "unknown", "destroyed" }`. MDN GPUDevice.lost (Jun 18, 2025): "a
Promise that remains pending throughout the device's lifetime and resolves with a GPUDeviceLostInfo object when the
device is lost". That quote came through the fetch tool. BCD for `GPUDevice.lost`: Chrome 144 (desktop; the note
lists platform limits), Chrome Android 121, Firefox 141 (Windows; macOS on Apple silicon later), Safari 26 and Safari
iOS 26.

**WebGL context loss**: MDN, https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/webglcontextlost_event
(Oct 26, 2026): "fired if the user agent detects that the drawing buffer associated with a WebGLRenderingContext
object has been lost." I could not fetch the Khronos WebGL spec (HTTP 403), so I quote nothing from it.

## 8. iOS app

All quotes are from Apple's documentation JSON, `developer.apple.com/tutorials/data/documentation/...`, read
2026-12-24.

- **`os_proc_available_memory()`**, iOS 13.0+, https://developer.apple.com/documentation/os/os_proc_available_memory:
  - "The number of bytes the app may allocate before it hits its memory limit."
  - "The returned value corresponds to the current memory limit minus the memory footprint of your app at the time of
    the function call."
  - "Memory limits can change during the app life cycle and don't necessarily correspond to the amount of physical
    memory available on the device."
  - "Use the returned value as advisory information only and don't cache it."
- **`UIApplication.didReceiveMemoryWarningNotification`**: "A notification that posts when the app receives a warning
  from the operating system about low memory availability."
- **`applicationDidReceiveMemoryWarning(_:)`** (iOS 2.0+): "If your app does not release enough memory during
  low-memory conditions, the system may terminate it outright."
- **Jetsam**, https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports:
  - "if memory pressure continues because apps haven't relinquished enough memory, the system frees memory by
    terminating applications to reclaim their memory. This is a jetsam event".
  - The `per-process-limit` reason: "The process crossed the resident memory limit imposed by the system on all apps."
  - "If the system jettisons your app due to memory pressure while the app is visible, it will look like your app
    crashed."
- **`com.apple.developer.kernel.increased-memory-limit`** (iOS 15.0+): it tells the system "that some of your app's
  core features may perform better by exceeding the default app memory limit on supported devices". "An increased
  memory limit is only available on some device models. Call the os_proc_available_memory function to determine the
  amount of memory available."
- (Related) `com.apple.developer.kernel.extended-virtual-addressing` (iOS 14.0+): "the app may access an extended
  address space." This raises address space, not the memory limit.
- **WKWebView runs web content in a separate process.** `webViewWebContentProcessDidTerminate(_:)` (iOS 9.0+): "Web
  views use a separate process to render and manage web content. WebKit calls this method when the process for the
  specified web view terminates for any reason."

  Inference, not documented by Apple: `os_proc_available_memory()` and the entitlement apply to the app process, not
  the WebContent process. **No Apple doc found that states the WebContent process's limit.**

## 9. Android app

- **`ActivityManager`**, https://developer.android.com/reference/android/app/ActivityManager (last updated
  2026-12-17):
  - `getMemoryClass()` "Return the approximate per-application memory class of the current device. This gives you an
    idea of how hard a memory limit you should impose on your application to let the overall system work best. The
    returned value is in megabytes".
  - `getLargeMemoryClass()` "the space available for memory-intensive applications".
  - `getMemoryInfo()`: "polling is not recommended and ComponentCallbacks2.onTrimMemory(int) is the preferred way to
    do this."
  - `isLowRamDevice()` (API 19): "currently it generally means something with 1GB or less of RAM."
- **`ActivityManager.MemoryInfo`** (last updated 2026-12-17):
  - `availMem` "The available memory on the system. This number should not be considered absolute".
  - `lowMemory` "Set to true if the system considers itself to currently be in a low memory situation."
  - `threshold` "The threshold of availMem at which we consider memory to be low and start killing background
    services and other non-extraneous processes."
  - `totalMem` (API 16), `advertisedMem` (API 34), `freeMem` ("Added in API level 37").
- **`ComponentCallbacks2.onTrimMemory`**, https://developer.android.com/reference/android/content/ComponentCallbacks2
  (last updated 2026-12-17):
  - **Deprecated in API 35**, "Apps are not notified of this level since API level 34": `TRIM_MEMORY_COMPLETE`,
    `TRIM_MEMORY_MODERATE`, `TRIM_MEMORY_RUNNING_MODERATE`.
  - **Not deprecated**: `TRIM_MEMORY_UI_HIDDEN`, `TRIM_MEMORY_BACKGROUND`, `TRIM_MEMORY_RUNNING_LOW`,
    `TRIM_MEMORY_RUNNING_CRITICAL`.
  - **New in this doc revision**: for RUNNING_LOW and RUNNING_CRITICAL, "Starting in API level 38, this signal is
    repurposed to indicate per-app memory pressure against system-imposed limits. Prior to API level 34, this level
    signaled device-wide memory pressure. Apps are not notified of this level in API level range 34-37."
  - RUNNING_LOW: "the running process has breached its manifest-defined memory budget or is approaching its
    system-imposed app memory limit".
  - RUNNING_CRITICAL: "the running process has reached its system-imposed app memory limit … and may be terminated by
    the kernel at any point".
  - So on API 34–37 an app gets only UI_HIDDEN and BACKGROUND. API 38 brings back a per-app pressure signal.
- **WebView renderer**, https://developer.android.com/develop/ui/views/layout/webapps/managing-webview (last updated
  2026-12-15):
  - "The renderer process for a WebView object can go away, either because the system stops the renderer to reclaim
    necessary memory or because the renderer process crashes." Override `onRenderProcessGone()` (API 26+). "If the
    method returns false, the app crashes if the renderer process crashed, or the system stops the app if the system
    stopped the renderer process."
  - `setRendererPriorityPolicy()`: "By default, the renderer has the priority RENDERER_PRIORITY_IMPORTANT regardless
    of whether the WebView object is visible. At this priority, the renderer has the same priority as your app's main
    process."

---

## Signal × platform

Key: "yes" = shipped (BCD or the official doc). "no" = not supported in any version (BCD `false`). "none" = no such
API exists.

| signal | Chrome desktop | Chrome Android | Safari iOS 26/27 | Firefox desktop | Firefox Android | what it gives |
|---|---|---|---|---|---|---|
| `navigator.deviceMemory` / `Sec-CH-Device-Memory` | yes (63 / 97) | yes | no | no | no | RAM class in GiB, power of 2; Chrome ≥147: desktop 2–32, Android 1–8; HTTPS only |
| free memory now | none | none | none | none | none | — |
| `performance.memory` | yes (deprecated, non-standard) | yes | no | no | no | JS heap only: used / total / limit |
| `measureUserAgentSpecificMemory()` | yes (89) | yes (89) | no | no | no | JS+DOM bytes for the process; needs COOP+COEP; resolves at next GC, ≤~20 s |
| Compute Pressure | yes (125) | no | no | no | no | CPU only (and thermals); no memory |
| page-visible memory-pressure event | none | none | none | none | none | the WICG proposal never shipped |
| `freeze` / `resume` | yes (68) | yes (68) | no | no | no | lifecycle, not memory |
| `document.wasDiscarded` | yes (68) | yes (68, per BCD) | no | no | no | after the fact only: "was discarded, now reloaded" |
| allocation failure | RangeError (ArrayBuffer, WASM grow); `memory.grow` −1 | same | same (spec) | same (spec) | same (spec) | the only in-page sign of a limit, and only if the tab is not killed first |
| WASM maximum | 4 GiB (32-bit), 16 GiB (64-bit) per spec | spec | spec; iOS-specific limit not found | spec | spec | ceiling only; may fail earlier |
| GPU memory query | none | none | none | none | none | — |
| `GPUOutOfMemoryError` / `GPUDevice.lost` | yes (lost: 144) | yes (121) | yes (26) | yes (141, Windows) | no | allocation failure / device loss |
| `webglcontextlost` | yes | yes | yes | yes | yes | context lost (support not taken from BCD here) |
| what the browser does past the limit | sad tab "Aw, Snap!" / OOM; discards under pressure; Memory Saver | LMK kills the renderer, by binding importance | WebContent process jetsammed; limit undocumented | unloads LRU tabs (on by default on Windows and macOS, off on Linux) | content process killed (`onKill`, app-side) | |
| **App: iOS** | | | `os_proc_available_memory()`, memory warning, jetsam, increased-memory-limit entitlement, `webViewWebContentProcessDidTerminate` | | | bytes left before the app's limit; no limit for WKWebView content |
| **App: Android** | | `getMemoryClass` / `getLargeMemoryClass` (MB), `MemoryInfo.availMem/lowMemory/threshold`, `isLowRamDevice`, `onTrimMemory` (API 34–37: UI_HIDDEN and BACKGROUND only; API 38: per-app RUNNING_LOW and CRITICAL), `onRenderProcessGone`, `setRendererPriorityPolicy` | | | | class, live device-wide availability, pressure callbacks |

### Not found or not confirmed
- The iOS WebContent jetsam limit. No Apple or webkit.org page states it.
- Safari's "A problem repeatedly occurred" text in an official source.
- An iOS-specific WASM memory limit.
- What an Android Chrome page sees after its renderer is LMK-killed, beyond the BCD wasDiscarded entry.
- The Khronos WebGL spec text (HTTP 403).
- The WICG memory-pressure repository's status (GitHub API not accessible from this session; the raw explainer was
  read).
