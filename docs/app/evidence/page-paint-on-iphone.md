# Does anything still stand against our page painting in a WKWebView on an iPhone?

*Written 2026-12-26 by one session.* Labels as [`../README.md`](../README.md) gives them: **source** (quoted), **read**
(code or source read at the commit named), **measured** (a run, its fixture named), **derived**, **theory**. Base:
`claude/app-docs-gather` `863b412e6`; the page checked is PR 796's, `claude/safari-bitmap-handoff` `4836f5ec9` (the
bitmap hand-off, form B: WebKit alone; reviewed, no blocker, not merged).

**Decides:** whether route A's condition on the iPhone, "viable if WebKit paints the page on a real Apple GPU (not
known)", is removed or replaced by a named one. *Leads to:* the condition rewritten wherever the app's pages repeat it.

## 1. Each call of the painter, against WebKit's documents

The painter (`client/paint/paint-worker.js` at `4836f5ec9`, *read*): the page transfers its canvas to the view worker
(`transferControlToOffscreen`, `client/view/view.js:53`); in WebKit the worker takes a `bitmaprenderer` context on it,
draws WebGL2 on an `OffscreenCanvas` of its own (`R16UI` texture, `RED_INTEGER`/`UNSIGNED_SHORT`, a `usampler2D`
shader, `alpha: false`, `preserveDrawingBuffer: false`), and ends each paint with
`transferFromImageBitmap(transferToImageBitmap())` (`:205–236`).

| call | first in WebKit | the words |
| --- | --- | --- |
| WebGL2 (integer textures are core WebGL2) | Safari 15 | MDN browser-compat-data `api.WebGL2RenderingContext`, Safari 15, iOS Safari and WKWebView "mirror" Safari (*source*, read 2026-12-26) |
| `transferControlToOffscreen`, `OffscreenCanvas` in a worker, its `bitmaprenderer` context, `transferToImageBitmap` | Safari 16.4 | "Support for Offscreen Canvas 2D operations shipped in Safari 16.4." (webkit.org/blog/14445, *source*); BCD 16.4 for each (*source*) |
| WebGL2 on an `OffscreenCanvas` | Safari 17 | "Now, Safari 17.0 for macOS Sonoma, iPadOS 17 and iOS 17 adds support for WebGL in Offscreen Canvas" (webkit.org/blog/14445, *source*) |
| `ImageBitmapRenderingContext.transferFromImageBitmap` | Safari 11.1 | BCD (*source*) |

So the page's paint needs **iOS 17 or later** (*derived*). Neither document names WKWebView apart from Safari: on iOS
both are the system's WebKit framework (App Store guideline 2.5.6, §4), and BCD records WKWebView as mirroring Safari
(*source*). One difference found in the record is not WebKit's: Cordova disabled `OffscreenCanvas` on iOS by itself
("it looks like we actually already unconditionally disable OffscreenCanvas in Cordova on iOS", WebKit bug 253431
comment 11, *source*), a shell's choice that ours does not make (`lab/viewer-shell/ios/Shell.swift`, *read*). Lockdown
Mode takes WebGL2 and WebAssembly from WKWebView (*measured*, iOS 26.5 simulator, `features-by-route.md` §7), as before.

## 2. The hold's path in WebKit's source, on a real GPU

Read at WebKit `main` on 2026-12-26 (raw files; the commit is not pinned, as the repository's API was not open to this
session), beside the reading at Safari 27.2's own branch in
[`where-safari-holds-the-asks.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-bitmap-handoff/docs/client/evidence/where-safari-holds-the-asks.md)
§14. *Theory*, read and not run, unless a run is cited.

* **The held call is the transferred WebGL canvas's commit.** `OffscreenCanvas::commitToPlaceholderCanvas` calls
  `context->commitToPlaceholder(...)` and, when that returns false, `context->surfaceBufferToImageBuffer(...DisplayBuffer)`
  (`WebCore/html/OffscreenCanvas.cpp`). WebGL's `commitToPlaceholder`, the zero-copy hand to the compositor, is built only
  under `USE(COORDINATED_GRAPHICS)` and takes only a dma-buf (`WebGLRenderingContextBase.cpp`, "Only a dma-buf stays
  valid…"): the Linux ports'. On Apple's platforms the commit still reaches `surfaceBufferToImageBuffer`, whose
  `buffer->flushDrawingContext();` under "FIXME: Remote ImageBuffers do not flush the buffers that are drawn to a buffer."
  is the synchronous call to the GPU process where §15 there found the worker waiting (*read*).
* **The 15 s** is `constexpr Seconds defaultTimeoutDuration = 15_s;` in `WebProcess::gpuProcessTimeoutDuration()`
  (`WebKit/WebProcess/WebProcess.cpp`), with no platform condition; its end makes the UI process terminate the GPU
  process and every WebGL context is lost (§14 (1) there).
* **Nothing in that path names a virtual GPU** (*read*): no condition on the GPU, the virtual machine or the platform
  between the commit and the timeout. §15 there measured the GPU process idle during the hold, a reply never sent, not a
  slow GPU (*measured*, GitHub's `macos-15` and `macos-26`). So whether a real Apple GPU holds is **not decided by the
  source** for the transferred WebGL canvas, as §14 (2) said; nothing read spares a device.
* **The hand-off does not take that path on any GPU** (*derived* from *read*). `transferToImageBitmap` reaches
  `WebGLRenderingContextBase::transferToImageBuffer`: it makes its buffer, prepares, copies the display buffer and paints
  it, with no `flushDrawingContext`. The transferred canvas then holds a `bitmaprenderer` context, whose commit takes
  `ImageBitmapRenderingContext::surfaceBufferToImageBuffer`, which returns its own buffer with no flush and no read of
  WebGL (`WebCore/html/canvas/ImageBitmapRenderingContext.cpp`). The call that held is not made. Measured where it can
  be: on both macOS images the hand-off never held and no context was lost ([`bitmap-hand-off.md`](https://github.com/dary-dc/wt-pacs/blob/claude/safari-bitmap-handoff/docs/client/evidence/bitmap-hand-off.md) §8).

**WebKit's own record** (searched 2026-12-26, not exhaustive): no report of this hold, as §14 (3) there found; bug 249367
(2022, "[ iOS ] …/offscreencanvas.transferrable.w.html is a flaky failure", RESOLVED CONFIGURATION CHANGED), a test of
the transfer itself; bugs 274300/274301
(Safari 17.4.1, macOS and iOS), rendering stops after a canvas is passed between workers, which ours never does;
bug 290042 ("`fillText` after `transferControlToScreen` for canvas doesn't draw", RESOLVED FIXED, 296714@main), 2D.
None bears on the hand-off's calls.

## 3. The check: PR 796's page in the iOS app shell (pre-registered 2026-12-26, by the session that runs it)

*Decision*: whether the hand-off's paint, which only Safari on macOS has run, also paints in a WKWebView on iOS. Behaviour
only: the simulator renders through the runner's virtual GPU; no time from it is an iPhone's.

*Rig*: `lab/viewer-shell/ios` at `4836f5ec9` (a WKWebView on the scheme `viewer://app/`, the page's WebSocket to
`lab/loopback-relay`, `series-server --raw-quic`), patched only by `lab/viewer-shell/ios/paint-check.patch` on this
branch: a screenshot after each visit, a third check visit with `?check=cine`, and `serve.sh`'s copy of
`app-session.js` dropped (the `app` client is not in that tree, and `LINK=ws` loads only `ws-session.js`). Workflow
`.github/workflows/iphone-paint-corrected.yml`: GitHub's `macos-15`, the iPhone 16 simulator on iOS 18.6 and 26.2, the
demo's first set `dbts_a1` (56 frames) as `scripts/demo-series.sh` makes it; three rounds, each: `first`, `again` (the
viewer check: fill, exactness, a held step, a window change, two asks, frames 0, 28, 55 and 55 under another window read
back against a CPU paint of the decoded samples), `cine` (the same with a 1.5 s cine), `return` (`drive.js`'s steps,
the slider to the last slice, the app sent away 15 s and back). *Lacks*: a real GPU, a phone, the product's own transport
in the app (route A's QUIC part), the readbacks read the drawing buffer before the hand-off (the screenshot shows the
screen); `--raw-quic` behind a loopback relay.

*Predictions* (theory): the hand-off is taken (the shell's user agent has `AppleWebKit` and no `Chrome/`, so
`holdsAtRead` is true; the rows carry the user agent); every check holds 3 of 3 on both runtimes, every read-back's worst
|Δ| 0, cine shows more than 3 frames, the return's jump paints 56/56, each screenshot shows the series' picture.
**Refuted** by a check failed, an inexact frame, a context loss, a blank canvas in a screenshot, or a step over 10 s.
A setup run (51981166691) started before this section was pushed and stopped at the server's macOS build (its
Linux-only `TCP_USER_TIMEOUT`, which `lab/safari-draws/macos_build.py` replaces); the first counted run, 51983094253, stopped before
any visit: that tree's `serve.sh` copies `client/transport/ts/dist/app-session.js`, which the tree no longer builds. The
patch drops that copy; the counted run is the next.

**Result, run 51984312184** (rig `583a5a434`, 2026-12-26, `macos-15`, Xcode 16.4, iPhone 16 on iOS 18.6 and 26.2, three
rounds; *measured*, behaviour only; rows, the toolchain and two screenshots in
[`page-paint-on-iphone/run-51984312184/`](page-paint-on-iphone/run-51984312184/), `table.txt` by `table.py`):

| visit | iOS 18.6 | iOS 26.2 |
| --- | --- | --- |
| `first`: 56 received, 56 exact, 4 read-backs worst \|Δ\| 0, held step and window change painted | 3 of 3 | 3 of 3 |
| `again`: the same | 3 of 3 | 3 of 3 |
| `cine`: the same, and the cine | 3 of 3, 15 frames shown in 1.5 s each | 3 of 3, 15 each |
| `return`: the jump to the last slice, back after 15 s away | **not run**: 0 of 3, the page refused `?fill=0` | the same |

* **The hand-off was taken**: the shell's user agent is "Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X)
  AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148" (iOS 26.2 says `18_7`), so `holdsAtRead` is true (*derived*);
  the renderer string "Apple GPU". No check row names an error or a lost context; the screenshots show the series'
  picture on the screen (the cine's at frame 15 of 56), the screen read where Safari's on macOS could not be.
* Each check visit ended within 50–165 s, the 15 s linger and the app's install included; no step's time is quoted.
* **The return visit did not run**: the rig's URL `?fill=0` is refused by this tree ("?preset= names the data usage"),
  so no jump and no return from the background was checked. The patch now opens `?preset=on-demand`; the next run is
  the same visits again, all counted.

**Result, run 51992983584** (rig `3351618a1`, the same fixture and rounds; *measured*, behaviour only; rows in
[`page-paint-on-iphone/run-51992983584/`](page-paint-on-iphone/run-51992983584/)):

| visit | iOS 18.6 | iOS 26.2 |
| --- | --- | --- |
| `first`, `again`: exact, read-backs worst \|Δ\| 0 | 6 of 6 | 6 of 6 |
| `cine` | 3 of 3; 13, 15, 15 frames in 1.5 s | 3 of 3; 15 each |
| `return`: the jump to 56/56 and five steps back painted; away 15 s, back, frame 28 asked and painted | 3 of 3 | 3 of 3 |

No step of a return visit, jump or back from the background, waited 10 s or more (the longest 4.5 s, the first ask after
the return; behaviour on a simulator, no phone's time). No error, no lost context, in either run. The two rig faults met
(the `app-session.js` copy and `?fill=0`) are in PR 796's older copy of `lab/viewer-shell` alone: the copy on
`claude/app-docs-gather` already opens `?preset=on-demand` and builds the `app` client, so nothing is owed for them.

## 5. Verdict, with its scope

**Nothing found in WebKit's documents or source stands against the page painting by the bitmap hand-off in a WKWebView
on an iPhone running iOS 17 or later.** The condition "if WebKit paints the page on a real Apple GPU" is replaced by a
named one: **the page paints by the hand-off (PR 796, or a form of it)**, because the call that held the runners, the
transferred WebGL canvas's commit, is made on Apple's platforms whatever the GPU, and nothing in the source spares a
device (*read*). With the hand-off the page painted every frame exact, stepped, jumped, played cine and came back from
the background in the iOS shell on iOS 18.6 and 26.2, 36 of 36 check visits and 6 of 6 returns over two runs, with the
picture on the screen (*measured*, behaviour only).

*Scope*: GitHub's `macos-15` and its virtual GPU, the iPhone 16 simulator, iOS 18.6 and 26.2 (iOS 17 by the documents
only); one 56-frame series; the page's WebSocket through a loopback relay, not route A's QUIC part; no real GPU, no
phone, no time. Lockdown Mode still leaves the page without WebGL2 or WebAssembly.

## 6. For the owner

The app's pages said the iPhone depended on whether Apple's engine would draw our viewer on a real iPhone, because on
GitHub's test Macs Safari froze for about 15 seconds. That freeze now has a known place: it happens when Safari reads
back the picture from a canvas handed to a worker, and Apple's engine's own code does that the same way on every Apple
device, so a real iPhone would not be spared by its better graphics chip. The fix already reviewed (PR 796) hands each
picture to the screen another way, which skips that read entirely; on the test Macs it never froze. Here the same fixed
viewer ran inside our small iPhone app on Apple's simulators, two iOS versions, three rounds each, twice: every picture
was exact, stepping, jumping, cine and coming back after 15 seconds away all worked, and the screenshots show the image.
So the condition is now plain: the iPhone app needs PR 796 (or its idea) merged, an iPhone on iOS 17 or later, and a
reader not in Lockdown Mode. Elsewhere in the world nothing changes this: even in the EU and Japan, Apple's permission
for other engines covers browsing websites, not a page shipped inside our own app, so on the iPhone our page always runs
in Apple's engine. What a simulator cannot show, how fast it is on a real phone, is still owed.

## 4. Route A's engine, by system

| system | the engine route A's page runs in | the words |
| --- | --- | --- |
| iPhone, every region | WebKit, through `WKWebView`: our shell is one (`lab/viewer-shell/ios/Shell.swift`, *read*) | "Apps that browse the web must use the appropriate WebKit framework and WebKit JavaScript. You may apply for an entitlement to use an alternative web browser engine in your app." (App Store Review Guidelines 2.5.6, *source*) |
| iPhone, EU (iOS 17.4+) and Japan (iOS 26.2+) | still WebKit for our page (*derived*): the Embedded Browser Engine Entitlement is for in-app browsing, and "In-app browsing is the display of content dynamically from the web that would be accessible and work within a web browser app. This doesn't include content embedded within or only obtainable via the app." (Apple, *Using alternative browser engines in the EU* and *…in Japan*, *source*). Both also ask the app be distributed in that region only, pass 90% of Web Platform Tests and 80% of Test262 on a device, and ship each new engine version within 15 days (*source*) | as left |
| Android | the system's WebView, a Chromium engine updated apart from the app: "`WebView` runs on a Chromium-based engine with separate processes and native code" (developer.android.com, *WebView*, *source*) | as left |
| Android, in the app | GeckoView: "GeckoView is a standalone library that you bundle with your application"; "the engine that powers Firefox" (mozilla.github.io/geckoview, *source*); no iOS form named | as left |

So on the iPhone route A's page paints in WebKit, whatever region: §1–§3 are the whole question there (*derived*).
