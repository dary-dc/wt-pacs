# How much memory the native client may use, read from the device while it runs

**Question** (the owner, 2026-12-24): *"a fixed number for the memory of the decoded frames is wrong; it has to follow what
the device has available at that moment, other applications included, and count what we use ourselves in decoding,
transport and painting."* **Decides:** the memory rule of the native client (`client/native`, paused since 2026-11-15:
nothing here is built), and what of it a page in a browser can have. A design, no code, nothing run. Written 2026-12-24.

**Known before this page** ([`../../client/evidence/memory-window-by-device.md`](../../client/evidence/memory-window-by-device.md),
"the browser page" below): a browser tells a page neither its free memory nor a warning, and kills a tab with nothing seen
first (33 of 33 kills in one container); an app is told both. The native window's store holds `--budget` bytes, 64 MiB by
default (`client/native/src/window.rs`), whatever the device.

## 1. What each system tells an app (*sourced*, read 2026-12-24)

Each quote is verbatim from the page named. iOS and Android quotes, with their addresses and dates, are in
[`../../client/evidence/raw/memory-window-by-device-sources.md`](../../client/evidence/raw/memory-window-by-device-sources.md)
§8–§9; the others are read here.

| system | room now | this app's own limit | the warning | ignored, the system |
| --- | --- | --- | --- | --- |
| iOS 13+ | `os_proc_available_memory()`: "The number of bytes the app may allocate before it hits its memory limit." | the same call: "the current memory limit minus the memory footprint of your app"; "Memory limits can change during the app life cycle" | `didReceiveMemoryWarningNotification` | jetsam: "the system frees memory by terminating applications"; "it will look like your app crashed" |
| Android | `ActivityManager.MemoryInfo.availMem`, "should not be considered absolute"; `threshold`, where the system will "start killing background services" | `getMemoryClass()`, "how hard a memory limit you should impose"; from API 38 a per-app limit (below) | `onTrimMemory`: API 34–37 only `UI_HIDDEN` and `BACKGROUND`; API 38: `RUNNING_LOW`, "approaching its system-imposed app memory limit", and `RUNNING_CRITICAL` | `RUNNING_CRITICAL`: "may be terminated by the kernel at any point" |
| Windows | `GlobalMemoryStatusEx`: `ullAvailPhys`, "physical memory that can be immediately reused without having to write its contents to disk first"; `ullAvailPageFile`, "The maximum amount of memory the current process can commit" | none per app: the commit limit, "the sum of physical memory and all page files combined" | `CreateMemoryResourceNotification`: `LowMemoryResourceNotification`, "Available physical memory is running low"; "a system-wide event" | pages to disk; at the commit limit, "the system and processes might not get committed memory. This condition can cause freezing, crashing" |
| macOS | none documented per app: `os_proc_available_memory` lists iOS, Mac Catalyst and others, not macOS; `ProcessInfo.physicalMemory`, "The amount of physical memory on the computer in bytes." | none documented | `DISPATCH_SOURCE_TYPE_MEMORYPRESSURE`: "monitors the memory pressure of the system"; `…_WARN`, "at the warning stage"; `…_CRITICAL`; `…_NORMAL`, "has returned to normal" | compresses, then swaps: "inactive apps in memory are compressed, making more memory available to active apps" (Activity Monitor guide); a kill: not found in an official page |
| Linux | `/proc/meminfo` `MemAvailable`: "An estimate of how much memory is available for starting new applications, without swapping." | only inside a cgroup: `memory.max`, "Memory usage hard limit", less `memory.current` | PSI, `/proc/pressure/memory`: "A trigger describes the maximum cumulative stall time over a specific time window", waited on with `poll()` | in a cgroup at `memory.max`, "the OOM killer is invoked in the cgroup" |

Addresses: `learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/ns-sysinfoapi-memorystatusex` (updated 2024-02-22),
`…/api/memoryapi/nf-memoryapi-creatememoryresourcenotification` (2025-07-01),
`learn.microsoft.com/en-us/troubleshoot/windows-client/performance/introduction-to-the-page-file` (2026-02-19);
`developer.apple.com/documentation/dispatch/dispatch_source_type_memorypressure`, `…/os/os_proc_available_memory`,
`…/foundation/processinfo/physicalmemory` (the documentation's JSON), `support.apple.com/guide/activity-monitor/view-memory-usage-actmntr1004/mac`
(no date); `docs.kernel.org/filesystems/proc.html`, `…/accounting/psi.html`, `…/admin-guide/cgroup-v2.html`.

**So** (*derived*): every system gives a native app a number for the room now and a warning; only iOS (and Android from API
38) gives the app's *own* limit; on the desktops the room is the whole machine's, shared with every other app. **In an app
shell the page is another process** (WKWebView's web content, Android's WebView renderer): iOS's own-limit call measures the
app, not that process, whose limit Apple does not document; Android's `availMem` is the device's, so it covers both.

## 2. What we use ourselves, by part (*derived* from the code at `claude/release-v0` `c5089e005`; nothing measured)

A frame of `P` samples decodes to `s` bytes (2 a sample over 8 bits, else 1). For `dbts_b_max` (3328×4096, 16 bits):
`P` = 13.6 M, `s` = 26 MiB. The native window's defaults: `--budget` 64 MiB, `--credits` K = 4, decoders N = `min(3, cores)`.

| part | what holds it | bytes | `dbts_b_max`, defaults | known how |
| --- | --- | --- | --- | --- |
| transport | quinn's receive credit (`Windows::default`: 6 MiB a stream, 15 MiB the connection) and one unread event (`held` 1) | ≤ 15 MiB + one coded frame | ≤ 15 MiB + one coded frame | code; quinn's own buffers past the credit not read |
| coded frames waiting for or in a decoder | the jobs channel, K, and each decoder's job while it decodes, N | (K + N) coded frames | 7 coded frames | code |
| decoders' scratch | each decoder's `Vec<i32>`, which "grows to the first frame's size" and never shrinks (`decode.rs`) | N × 4P | 3 × 52 = 156 MiB | code; [`../README.md`](../README.md) §6 names it, 54.5 MB |
| AV1 decoders' second copy | on an AV1 series, each decode collects the offset samples into another `Vec<i32>` before narrowing (`decode.rs` `payload`; `copies()` counts it), freed after | N × 4P while all decode | 3 × 52 = 156 MiB on `dbts_b_max-q8-g1`; 0 exact | code |
| decoders' own heaps | OpenJPH's and dav1d's (an AV1 group's reference frames) | not known | not known | **cheapest measurement:** the process's peak resident memory with N = 1, 2, 3 on one series, store 0 |
| decoded frames not yet taken | the decoded channel, K credits | K × s | 4 × 26 = 104 MiB | code |
| decoded frames held | the store, by byte budget | the budget | 64 MiB (2 frames) | code |
| the painter | per paint, a texture of the frame's samples (s) and the target (width × height × 4), dropped after; the surface's 2–3 buffers | about s + 3 × the window's pixels × 4 | 26 + about 47 MiB at 2560×1600 | code; whether the driver frees at once: not known |
| the page and its web view (app shell A only) | the browser's processes and the page | about 430 MiB + 1.08 × the frames held, in headless Chromium on Linux | — | *measured* there, the browser page §3; a WebView's: not known |
| the process | the binary, wgpu and its driver, the runtime | not known | not known | the same measurement, store 0 and no series open |

**So** (*derived*): on the largest series at the defaults the frames held are about 64 of some 410 MiB we hold (plus eight coded
frames), a sixth; on its AV1 form, of some 570 MiB, a ninth. The decoders' scratch, on AV1 their second copy, and the frames
waiting for credits are each larger than the store. A rule that budgets only the store
does not bound us; the rule below counts every part it can name and measures the rest once (the cheapest measurement
above). On a 512 × 512 CT series (`s` = 0.5 MiB) every part but the process and the painter's surface is under 5 MiB.

## 3. The rule, simplest first (*theory*)

**Our use.** `U = T + (K + N)·c + d·N·4P + K·s + painter + base + store`, where `T` is the transport's 15 MiB and one coded frame,
`c` a coded frame, `d` the copies a decode makes (`copies()`: 1, 2 on AV1) and `base` the process's and decoders' own, measured
once per platform (§2). Only the store and N, K move while a series is open.

**The room.** `R`, read from §1: iOS `os_proc_available_memory()`; Android `availMem − threshold` (API 38: and nothing past
`RUNNING_LOW`); Windows `min(ullAvailPhys, ullAvailPageFile)`; macOS not given per app: `physicalMemory` ÷ 4 at the start,
then only the pressure events; Linux `MemAvailable`, and `memory.max − memory.current` where a cgroup sets one.

**The floor.** Eight frames in whole groups, `⌈8 ÷ G⌉ × G` frames (G the series' group length, 1 for an exact series; a group is
decoded whole), with one decoder and one credit: `floor = T + 2c + d·4P + s + painter + base + ⌈8 ÷ G⌉·G·s`. For `dbts_b_max`:
208 MiB of frames, 374 MiB with the rest (15 + 52 + 26 + 73 + 208), plus three coded frames and `base`; 426 MiB on its AV1 form.

**The budget.**

1. *At the open of a series:* the store gets `½ (R + what we hold now) − (U − store)`, at least the floor's frames, at most the
   series. The half leaves the other half to the apps beside us and to the system (**assumed**; §5 is what sets it); on iOS `R`
   is the app's own limit, shared with no app, so its share is set apart in §5 (*theory*). The
   decoders and credits start at their defaults only if the store keeps at least the floor beside them; else N and K start at 1.
2. *Read again:* at each series' open, on return to the foreground, on every warning, and before the store grows. Not on a
   timer: Android says "polling is not recommended".
3. *On a warning* (or `R` read below the last budget's need): the store halves at once, down to the floor, the farthest frames
   let go first as the store does now, each freed once its cache write ends; with the native cache (`--cache`; the default has
   none) a frame let go costs a decode (about 180 ms on this series in the browser page, *measured* there), without it a fetch.
4. *Growing back, without swinging:* no sooner than 60 s after the last warning, and by one floor's frames a minute, while each
   read still gives the step room under rule 1. A warning during growth halves again and restarts the 60 s.
5. *Below the floor* (rule 1 or 3 gives less): shed in this order, each a step the reader can feel but not a crash: decoders
   to 1 (frees `d·4P` each, two frames' worth, four on AV1), credits to 1, then the store to the frame shown and the group being decoded.
   The viewer says so in one line ("low memory: fewer frames kept"). If even one frame, one decoder and the painter do not
   fit `R`, the series is not opened and the viewer names the memory it needs. Killed by the system is the one outcome the
   rule exists to avoid.
6. *Hidden* (`UI_HIDDEN`, the iOS app in the background, the window minimized): the store goes to the floor; the system takes
   hidden apps first (the browser page §4, c1).

**What it removes**: `--budget`'s fixed 64 MiB as the default; the decoders' scratch held at its largest forever (rule 5 frees
it with the decoder); and the AV1 decode's second copy, its offset mapped straight into `narrow` as the HTJ2K path does (`d` = 1,
156 MiB less at the defaults on `dbts_b_max-q8-g1`).

**What is left out, simplest first:** a separate budget per viewport (the store already is one per window); a learnt share in
place of ½; reading the GPU's memory (no system above gives an app its own; on phones it is the same memory, counted in `R`).

## 4. The browser: the least change worth making (*theory*)

A page reads none of §1's numbers and no warning (the browser page §1). The one change worth making: **the page takes its
memory window's bytes from its host when it has one** (an app shell, which reads §1 and sends a number over the local link),
else the constant 256 MiB, as now. About three lines in `client/view/controller.js` and a field on the local link; not built.
It follows the device on Android (`availMem` covers the WebView's renderer, §1) and on the desktops; **on iOS it does not**:
the app's own limit is not the web content process's, so there the host can pass only its warnings (the page halves its
window, as rule 3). `navigator.deviceMemory` stays out: Chrome only, a power of two, at most 8 on Android, absent on Safari
(the browser page §1). In a plain browser nothing changes; the browser page's phone check (§6 there) still decides its constant.

## 5. The test that would refute the rule (*pre-registration owed*, nothing run)

A real phone filled by other apps, the browser page's §6 sitting made native: on the low-memory Android phone at hand and on
an iPhone, the native core under an app shell (or the window, where one runs), `dbts_b_max` exact and `dbts_b_max-q8-g1`;
arms interleaved in a seeded order: the fixed 64 MiB, a fixed 512 MiB, and the rule (on iOS also with its share of `R` at 1 in
place of ½); each with 0, 3 and 6 heavy apps opened
first from a fixed list. Per visit: open, scroll to the end, back 5, a cine of 10 s; log each read of `R`, each warning, the
budget, N and K, the process's resident memory, whether we were killed, and how many of the other apps the system killed
(Android: the background list before and after).

**The rule is refuted if** it is killed in any visit where its last read left the floor room; or it costs the other apps more
kills than the fixed 64 MiB; or the budget halves and grows back more than twice in a minute; or with no apps beside it the
rule holds no more frames than 64 MiB does (then it buys nothing). **The cheapest first step**, on a computer: §2's
measurement (peak resident memory by part, N = 1–3, store 0), which turns `base` and the decoders' heaps from *not known*
into numbers.

## 6. Limits

No device run; no number here is a phone's. §2 reads the code, not a running process; quinn's, OpenJPH's, dav1d's and the
GPU driver's own memory are named, not sized. macOS gives no per-app room and Apple documents no kill on memory; iOS does
not document the WebView's limit (the browser page's sources, §8). The ½ share, the 60 s hold and the growth step are
**assumed**, set by §5. The native path is paused by the owner (2026-11-15): this designs its rule, builds nothing.

## 7. Recommendation and result

**Adopt the rule of §3 as the native client's memory design, provisional on §5: count every part of our own use, take half
the room the system reports, read it again on open, foreground, warning and growth, halve on a warning and grow back one floor
a minute after a minute's quiet, shed decoders and credits before going under eight frames, and refuse to open rather than be
killed. For the browser, only a budget its host may pass (§4).** It serves the value statement by keeping the reader's viewer
alive on a phone with other apps open, at the cost of re-decoding frames it let go.

**In plain words, for the owner.** You are right that a fixed number is wrong for an app, and an app can do better: every
phone and computer tells an app how much memory is free and warns it when memory runs short (iPhones even say how much this
app may still use). The rule is: at the start, take half of what is free; when the system warns, drop half of the frames
kept at once; grow back slowly once things are quiet; and if memory is very short, keep fewer helpers and fewer frames, and
finally say "not enough memory" instead of crashing. Counting our own use showed something new: on the largest series the
decoded frames we keep are only about a sixth of what the app holds (a ninth on its compressed AV1 form, where each decoder
keeps a needless second copy the build removes); the decoders' working memory and the frames queued for display are larger,
so the rule counts them too. A web page cannot do any of this, because the browser tells it nothing; the
one useful change is to let an app that hosts the page tell it the number, which works on Android and computers but not on
iPhone. None of it is built, and the half and the timings are guesses until a phone filled with other apps tests them (§5).
