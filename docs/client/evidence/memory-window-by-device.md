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

## 2. Where the tab's memory goes, and 3. what it does under a limit (*measured*, 2026-12-24)

Rows: [`lab/view-memory/rows/rows.jsonl`](../../../lab/view-memory/rows/rows.jsonl), 3 rounds × 20 cells, the rig of §0 at
`827e9a812` (the page pushed before the first counted row), the product at `claude/release-v0` `8d8f81d40`; summary by
`lab/view-memory/summary.py`. *Tab* is the group's memory less the load (every Chromium process, page cache included);
ranges over the rounds. Every visit's `controller.js` was served rewritten to page and worker (2 of 2).

| limit (MiB) | window (frames) | lived | died | tab at rest | tab's peak in cine | of it, the view worker's JS | scroll median (ms) | back 5 (ms) | jump to 0 (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 512 | any | 0/15 | in the fill | — | — | — | — | — | — |
| 1 024 | 64 (2) | 0/3 | in the cine | 482–483 | — | 53 | — | — | — |
| 1 024 | 128 (4) | 0/3 | in the return or jump | 613–614 | — | 105 | — | — | — |
| 1 024 | 256–1 024 | 0/9 | in the fill | — | — | — | — | — | — |
| 2 048 | 64 (2) | 3/3 | — | 481–483 | 748–798 | 53 | 79–100 | 196–240 | 172–177 |
| 2 048 | 128 (4) | 3/3 | — | 614 | 824–846 | 105 | 80–90 | 209–252 | 223–278 |
| 2 048 | 256 (9) | 3/3 | — | 756–757 | 950–1 011 | 235 | 76–88 | 35–39 | 207–230 |
| 2 048 | 512 (19) | 3/3 | — | 1 043–1 045 | 1 269–1 395 | 495 | 78–88 | 34–48 | 217–543 |
| 2 048 | 1 024 (39) | 0/3 | in the fill | — | — | — | — | — | — |
| 4 096 | 64 (2) | 3/3 | — | 483–484 | 753–821 | 53 | 88–102 | 194–238 | 169–199 |
| 4 096 | 128 (4) | 3/3 | — | 614–616 | 773–824 | 105 | 90–93 | 258–295 | 208–237 |
| 4 096 | 256 (9) | 3/3 | — | 758 | 990–1 085 | 235 | 80–92 | 34–40 | 199–259 |
| 4 096 | 512 (19) | 3/3 | — | 1 044–1 045 | 1 298–1 379 | 495 | 72–86 | 30–38 | 222–354 |
| 4 096 | 1 024 (39) | 3/3 | — | 1 582–1 584 | 1 713–1 843 | 1 015 | 75–86 | 18–43 | 206–263 |

**Where it goes, at rest** (4 096 MiB, PSS by process, MiB): the browser, network, storage and zygote processes 200–220 and
the GPU process 151–153 at every window (Chromium's own, software GL, about 355); the renderer 339 at 2 frames to 1 414 at
39, of which the view worker's JavaScript memory (`measureUserAgentSpecificMemory`, the held frames) 53 to 1 015 and the
rest 286–399: the page, the decoders' native and WASM buffers and the media stack, **not split further** here (the
decoders' JS is 1 MiB; their heaps sit outside what that API counts). The two downloaders' JavaScript is 3–6 MiB together
(the API names them by one URL): a second downloader's memory is not where the tab's goes. The coded frames sit in OPFS on
disk, not in memory, where OPFS is offered (`client/transport/cache.js`; its 256 MiB in-memory form only where it is not).

**So** (*derived* from the rows): the tab ≈ 430 MiB + 1.08 × the frames held at rest, and a cine adds 130–330 MiB above
that at every window: frames decoded past the window and let go, until a collection. **The claim of
[`what-a-view-asks-for.md`](what-a-view-asks-for.md) *M* that a frame let go waits for a collection still holds; that it
leaves the tab unbounded no longer does**: transferred frames bring a collection within about ten 26 MiB frames here
(*measured* on this series only; the shared frames of [`navigation-memory.md`](navigation-memory.md) §7 grew to 9 GiB).

**Predictions.** P1 held (rest 430 + window). P2 refuted at 1 024 MiB: no window lived, the 2-frame window's cine peak
(about 790) over the 768 left beside the load; held at 512, 2 048, 4 096. P3 held: every death was the kernel's OOM kill of
the renderer (`Target crashed`, `oom_kill` 1–2), no `failed` event and no exception in the page before it, in 33 of 33.
P4 held (130–330). P5 held: the scroll's median step is 72–102 ms at every window (decode-bound: a 26 MiB frame decoded in
about 80–100 ms here), the return 5 back a hit from 9 frames (18–48 ms) against a decode below (194–295 ms), and the jump
to frame 0 a miss at every window (169–543 ms).

**What more memory buys, on this series.** Only returns within the window: about 180 ms a frame revisited, *measured* here
(a decode against a paint). Past 9 frames nothing in this path changed; a reader who goes back and forth over more than
9 frames would gain from 19 or 39, which no cell measured. The coded frames are already on the device, so a decoded frame is
worth one decode, not a fetch.

**Limits.** One series (26 MiB frames; a 4 MiB frame of `dbts_a1` fits 64 frames in the same 256 MiB); one container with
four cores, no GPU and no swap; a cgroup's limit, which kills the largest process in the group, not a phone's system,
which compresses memory, kills background apps first and has its own per-process limit (§1). The browser's own 355 MiB is
headless Chromium's on Linux. **No number here is a phone's**: the cells say where the tab's memory goes and how it fails,
not which window a phone survives.

## 4. The forms, simplest first (*theory*, from §1–§3)

| form | lines (estimate) | what it cannot see | how it goes wrong |
| --- | --- | --- | --- |
| (a) the constant, 256 MiB | 0 | the device; other apps | a device with less than about 1.1 GB for the tab dies in a cine on a 26 MiB-frame series (§3: rest 760, peak up to 1 085); a large device gains nothing past near returns |
| (b) by device class: `deviceMemory` × a share, else the constant | about 5 | everything on Safari and Firefox (no `deviceMemory`, §1); what else runs; Chrome's class is a power of two, at most 8 on Android | a class that is too coarse: an 8 GiB phone with heavy apps open gets the large window; and on iPhone, where limits are tightest, it changes nothing |
| (c1) shrink when hidden, grow back on return | about 10 | a kill while visible | a hidden tab is the first the system takes, so it is the cheap case; the return re-decodes up to the window (about 180 ms a frame here) |
| (c2) shrink when an allocation fails | about 15 | the kill, which comes first (§3, P3: 33 of 33 kills, no exception) | it never fires where it matters; where it does fire, a tab already at its edge |
| (c3) shrink on a system warning | an app only (iOS memory warning, `os_proc_available_memory`, Android `MemoryInfo`), §1 | in a browser: no such signal on any browser (§1) | a window that shrinks and grows in turn as the warning comes and goes: needs a hold (grow back no sooner than a minute, by one step) |

## 5. What a visit's report should add, so real devices answer it

`navigator.deviceMemory` where offered; the window in frames and MiB, and the series' bytes a decoded frame; at the load's
end on Chrome, `measureUserAgentSpecificMemory()`'s total (the page is already isolated); `document.wasDiscarded`; and,
since a killed tab sends nothing, **a flag the next load in the same tab reads**: the previous load in this tab started
and never reached `pagehide` (`sessionStorage`, one boolean). The last is a choice for the owner: the report's rule is
"no stored identifier, so two loads never link" ([`what-a-load-report-sends.md`](what-a-load-report-sends.md)); a boolean
links nothing but is stored.

## 6. The shortest phone check (for the owner)

One sitting, on each phone at hand (the low-memory Android first, then the iPhone): open `dbts_b_max-q8-g1`, then
`dbts_b1-q8-g1` and `dbts_a1-q8-g8-cut`, each at the default 256 MiB; scroll to the end, back 5, play 10 s; then the same
with three heavy apps opened before the page. Per series: did the tab reload or show its crash page (Chrome's "Aw, Snap!",
Safari's reload), and Chrome's `chrome://discards` or the phone's memory screen before and after. About 20 minutes a
phone, no tool but the page. A reload on any series at 256 MiB is what makes (b) or a smaller constant worth building.

## 7. Recommendation and result

**Keep the constant for now; build the report's fields (§5) and the hidden-tab shrink (c1) if the owner wants one form of
(c); decide (b) on the phone check.** Why: a page sees no free memory and no warning in any browser, and is killed without
an exception (§1, §3), so the only adaptive forms a page can build react to being hidden or to Chrome's power-of-two class;
the class is absent on Safari, where limits are tightest; and more memory buys only near returns (§3). The constant is
**not** shown safe: on this container a tab with less than about 1.1 GB died in a cine at 256 MiB on the largest series, and
at about 800 MiB at any window, so the phone check (§6) is what says whether a phone's tab stands where the container's did.
*Recommendation provisional on §6.* In an app (§1), (c3) is buildable on the system's own numbers; nothing of it is built.

**In plain words, for the owner.** The 256 MiB was a guess, and it still is: no phone has been measured. What the browser
lets a page know is almost nothing: Chrome says roughly how much memory the phone has (1, 2, 4 or 8 GiB), Safari and Firefox
say nothing, and no browser warns a page before it kills it. In the lab, the viewer uses about 430 MB plus the window, and
up to 330 MB more while playing; with too little memory the tab simply dies, in the open or in the play, with no chance to
shrink first. A bigger window only helps when the reader goes back a few slices; scrolling forward is as fast with 2 frames
held as with 39. So adapting while it runs cannot work in a browser except when the tab is hidden; a window by Chrome's
class is five lines but helps neither iPhone nor Firefox. Run the twenty-minute phone check first: if a phone reloads at
256 MiB, choose a smaller constant or the Chrome class; if none does, keep it.
