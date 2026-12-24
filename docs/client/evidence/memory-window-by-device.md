# How much memory the view may hold, and whether it should follow the device

**Question** (the owner, 2026-12-24): why is the memory window fixed at 256 MiB (`client/view/controller.js`, `VIEW_MEMORY`)
and not set by what the device has and what else runs beside the tab; is there data?

**Known before this page.** The number is **assumed**, not measured ([`what-a-view-asks-for.md`](what-a-view-asks-for.md),
*M, the budget*); `navigator.deviceMemory` was named as an input and never built; that page says a frame let go is freed
only at a collection, so the tab's resident memory was not bounded by the window. Since 2026-12-03 frames are transferred
`ArrayBuffer`s by default ([`navigation-memory.md`](navigation-memory.md) §7.2), which V8 counts as external memory.

## 0. The decision and the protocol (pre-registered, 2026-12-24, before any counted run)

**Decides:** the window is (a) the constant, (b) fixed by device class, or (c) adapting while it runs, in the browser and
in an app.

**Outcomes and what each leads to.**

1. The tab's memory is the window plus a base that does not grow with it, and a cell over its limit dies without the page
   seeing anything first: the browser gives nothing to adapt *to* while running, so (a) or (b); (b) only if the sources
   (§1) give a device-class signal on the browsers that matter.
2. The tab's memory grows past window plus base (garbage between collections, decoder heaps that grow): the window does not
   bound the tab, and a bound on the rest comes before any choice among (a)–(c).
3. A page-visible signal precedes the kill (an allocation that throws, a pressure event): (c) is buildable on that signal.
4. A larger window buys no wait on a scroll or a near return: (a) at a small constant, whatever the device.

**Fixture.** The largest tomosynthesis series of the demo set, `dbts_b_max` (53 frames of 3328×4096, 10 of 16 bits:
26.0 MiB a decoded frame, 1 378 MiB the series, *derived*), its optimal-quality view `dbts_b_max-q8-g1` and its exact
series, both served from this container over loopback (no link impairment: the waits are the decode's and the paint's,
not a network's). Windows 64, 128, 256, 512, 1 024 MiB (2, 4, 9, 19, 39 frames, *derived*), set by rewriting
`VIEW_MEMORY` in the served `controller.js` (no product change; the rig counts the rewrite was served to page and worker).

**Rig** (`lab/view-memory/run.mjs`). Per visit a fresh headless Chromium inside its own cgroup v1 memory group with limit
L of 512, 1 024, 2 048 or 4 096 MiB, swap off, and beside it in the same group **a load**: a process holding L/4 touched,
for another app. The viewer's worker view: the fill; 2 s at rest; a scroll 1 → 52, one step each 100 ms after the last
paint, each step's wait to its paint; a return 5 frames back (`N − 6`); a jump to frame 0; 8 s of cine; 3 s after. The
group's memory (`memory.usage_in_bytes`, its peak, `failcnt`, OOM kills) and each process's PSS at each phase;
`performance.measureUserAgentSpecificMemory()` at rest (the page is cross-origin isolated). Cells (L × window) in
`lab/order.mjs`'s order, a round each; 3 rounds.

**Predictions** (*theory*, before any row):

* P1. At rest the group holds about load + 450 MiB (browser, GPU, renderer, decoders) + the window; ±150 MiB.
* P2. L = 512 MiB (384 for the browser): every window dies or fails to open; 1 024: windows to 256 live, 1 024 dies;
  2 048: all but 1 024 live; 4 096: all live.
* P3. A death is the kernel's kill of the renderer (`crash`), with no exception and no event in the page before it.
* P4. During cine, frames decoded past the window and let go pile up until a collection: the peak exceeds rest by up to
  about 300 MiB at any window.
* P5. The scroll's median step wait does not change with the window; the return 5 back is a hit (one paint, under 50 ms)
  from 256 MiB (9 frames) up and a decode below; the jump to 0 is a miss at every window (39 frames at most of 53).

**Refuted by:** P1 a rest that grows by more than the window between cells; P3 a `RangeError` or a `failed` event before
the kill; P5 a scroll median that falls with the window by more than its spread.

**Limits, stated now.** A cgroup's limit is not a phone's: a phone has compressed swap, other apps that the system kills
before the tab, a GPU that shares memory, and per-process limits (§1); this container's four cores and no GPU (software
GL). The times are this container's, quoted only between cells interleaved on it.

## 1. What a page and an app can know (*sources*, read 2026-12-24)

Every quote, its address and its date: [`raw/memory-window-by-device-sources.md`](raw/memory-window-by-device-sources.md)
(browser support from MDN's browser-compat-data, snapshot 2026-12-24; Chrome 159, Firefox 162, Safari on iOS 27.3, so the
two latest iOS versions are 26 and 27; no memory API below has any Safari version). The few quotes the fetch tool
summarised are marked there.

| signal | Chrome desktop | Chrome Android | Safari iOS 26, 27 | Firefox | what it gives |
| --- | --- | --- | --- | --- | --- |
| device memory, `navigator.deviceMemory` | yes | yes | no | no | a class: "a floating point number coarsened to a power of two value"; from Chrome 147 "1, 2, 4, and 8" on Android, 2 to 32 elsewhere; HTTPS only |
| memory free now | none | none | none | none | — |
| `performance.memory` | yes, non-standard | yes | no | no | the JS heap only |
| a tab's own use, `measureUserAgentSpecificMemory()` | yes (89) | yes | no | no | JS and DOM, not the GPU; needs cross-origin isolation; resolves at a collection |
| a memory-pressure event the page sees | none | none | none | none | the proposal never shipped; Compute Pressure is "the central processing unit" only |
| discard, kill | "Aw, Snap!", discards; "not observable by developers at the time" | the system kills the renderer by its priority | the web content process killed; its limit undocumented | unloads least-recently-used tabs (on by default on Windows and macOS) | after the fact only: `document.wasDiscarded`, Chrome |
| an allocation that fails | `RangeError` ("Array buffer allocation failed"); `memory.grow` gives −1 | same | same (spec) | same | the one in-page sign, and only when the process is not killed first |
| GPU memory | no query; WebGPU's `GPUOutOfMemoryError` and `device.lost` | same | WebGPU from 26 | WebGPU on Windows | a failed allocation or a lost device, not a size |

**In an app.** iOS: `os_proc_available_memory()`, "the number of bytes the app may allocate before it hits its memory
limit", "advisory information only"; the memory warning; a `WKWebView`'s pages render in a separate process whose limit
Apple does not document, its death heard as `webViewWebContentProcessDidTerminate`. Android: `getMemoryClass()` (MB),
`ActivityManager.MemoryInfo` (`availMem`, "should not be considered absolute"; `lowMemory`), `isLowRamDevice()`;
`onTrimMemory` delivers only `UI_HIDDEN` and `BACKGROUND` on API 34 to 37 (the running levels "not notified since API
level 34"); a `WebView`'s renderer death is `onRenderProcessGone`. **So an app sees the device's free memory and a warning;
a page sees, on Chrome only, a power-of-two class, and on every browser nothing before it is killed.**
