# Does the product's viewer run in an app shell's web view?

*Protocol written 2026-12-23 by one session, before any counted run, and pushed first (its commit is cited in §Results).
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on a simulator or an emulator only),
**not found**.*

## The decision

Every route that keeps the page rests on the system's web view, and no run had shown the product's own viewer in one
([`app-frameworks.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-frameworks/docs/native/evidence/app-frameworks.md)
§6, on `claude/app-frameworks`, PR 645: "If it fails, every route keeps only its interface form, which is a rewrite
around our Rust"). The probes before this one ran test pages ([`ios-shell.md`](ios-shell.md),
[`app-shell-emulator.md`](app-shell-emulator.md)); this runs the viewer itself.

| outcome, per system | leads to |
| --- | --- |
| every pass holds | the page-keeping routes stand on that system's web view as far as behaviour goes; what is left is a device's time and memory |
| a pass fails | that part is what the route costs on that system: its cause is named, and a fix row is appended where the cause is ours |
| the shell itself cannot run (no build, no boot) | nothing is learnt about the page there; the other system is still delivered |

## The page

The shipped viewer, `client/viewer/index.html` and every module it loads, byte for byte, but for **the start-up guard**:
`client/transport/consumer.js` refuses a page that is not cross-origin isolated, and on this branch alone it does not
(one `if`, removed). Why: an app-scheme page in WKWebView is never isolated (*measured*, `ios-shell.md` i1), and the
product's cine runs on a timer (`app-shell-options.md` §9.1). The page, its series' metadata and its transport file are
served by the app from its own bundle, with the headers `server/dev-server.py` sends the viewer and `connect-src` naming
`ws://127.0.0.1:*`: on iOS on the scheme `viewer://app/` (`WKURLSchemeHandler`); on Android from a server in the
app on `http://127.0.0.1:47200/` (`AssetServer.kt`), where the app also sends
`Document-Isolation-Policy: isolate-and-require-corp` and allowlists its origin where the WebView offers it, as
`app-shell-emulator.md`'s I1. *Corrected 2026-12-23, before the counted Android run:* this said Android served the page
at `https://appassets.androidplatform.net/` through `shouldInterceptRequest`; on that origin the page cannot start
(setup run 5 below), so the shell serves it over loopback instead. The transport file names the WebSocket client (`client: ws`) and the relay's
`ws://127.0.0.1:47100/`.

**The frames** come from the release's `series-server --raw-quic` on the host through `lab/loopback-relay` on the host's
loopback: the simulator shares the Mac's; the emulator reaches it through `adb reverse`. The relay stands in for an app's
native network part (`relayed-page-cost.md`).

**Lab parts, none in the product.** `?check=1` loads `lab/viewer/levers.js` and the viewer check's hooks (served
from the bundle as the dev host serves them); `lab/viewer-shell/drive.js`, injected by the shell, drives the return
visit by what a reader sees (`#number` reads `k / n` once frame k is painted).

## The fixture

The demo's first set, `dbts_a1`, as its exact series: 56 frames of 1142 × 1785, 12-bit, HTJ2K with digests, 67.8 MB,
made in CI by `scripts/demo-series.sh` from the public data `lab/av1/fetch_data.sh` pins. One series, one codec
(openjph's WASM decoder); no AV1 view, no pair.

* **iOS**: the iPhone 16 simulator, runtimes iOS 18.6 and iOS 26.2, the app built by `swiftc` against the runner's
  default Xcode on `macos-15` (`ios-shell.md`'s fixture).
* **Android**: one x86_64 Android 16 emulator (`google_apis`, `pixel_6`, SwiftShader), the image's WebView (*stock*), then
  Chromium snapshot 1779747's `SystemWebView.apk` made the provider (*snapshot*) (`app-shell-emulator.md`'s fixture).

## The visits and the passes

Each round, on each system: the app's data cleared; **first**, `?check=1` (the viewer check: a fill, exactness,
a held step, a window change, two asks, then the first, middle and last frame read back from the canvas and compared
with a CPU paint of their decoded samples); **again**, the app relaunched on the same data, `?check=1`; the data cleared;
**return**, `?fill=0` (the on-demand preset), drive.js's steps, the app sent away for 15 s (iOS: the Settings app
launched; Android: Home) and brought back, then one more step. After each check the page stays open 15 s before the app
is stopped, so the cache's trailing writes land (`client/transport/cache.js` `write` never waits on the fill: a page
closed at once kept 31 of 56 frames in desktop Chromium, setup run below). Three rounds; a pass holds when it holds in
3 of 3, and a mixed count is named as such. `lab/viewer-shell/verdict.py` applies these rules to the rows.

| pass | visit | rule |
| --- | --- | --- |
| first frame | first | no error, `firstShownMs` a number |
| fill, painted = decoded | first | 56 received, 56 exact, none inexact, no error; 4 read-backs (frames 0, 28, 55, and 55 under another window) each with worst \|Δ\| 0 against the CPU reference |
| jump | return | the slider set to the last slice: `56 / 56` painted within 20 s |
| scroll | return | five wheel steps back: each of `55 / 56` … `51 / 56` painted within 20 s |
| second visit from the cache | again | as *fill*, and all 56 read from the cache, none off the wire |
| back from the background, a frame asked | return | after the return, the slider to slice 28: `28 / 56` painted within 20 s |

## Predictions (theory)

* **iOS.** The page loads, decodes and paints: the app-scheme page is a secure context, reaches `ws://127.0.0.1`
  (`ios-shell.md` i3) and runs module workers; the decoders are single-threaded. **First frame, fill, jump, scroll: hold.**
  *Second visit*: not known: whether WKWebView gives a custom-scheme origin a persistent origin-private file system was
  not found; if it refuses, `cache.js` keeps bytes in memory, which a relaunch loses, and the pass fails on that cause.
  *Return*: holds; a socket the system closed in the background is dialled again by the downloader.
  Refuted by: any of the first four failing, a content process terminated, or the return's step not painted.
* **Android, stock (133).** Not isolated (no allowlist below 153), so the relaxed guard is what lets it start; every
  pass holds.
* **Android, snapshot (162).** Isolated through the allowlist; every pass holds; the guard is not needed there.

## Limits, stated before the runs

Behaviour only: no time from a simulator, an emulator or a CI runner is a phone's. A simulator's WebKit is not shown to
be a device's (`ios-shell.md` A1, A2); the emulator paints through SwiftShader. The server and the relay are on the
same host as the shell, over loopback: no network, no network change. One series, one codec, one window. The
background is the system's ordinary one for a few seconds, not a phone's hours, low memory or a locked screen; a
finger's scroll is not driven (the wheel and the slider are). The relay is a stand-in for an app's native part.

## Setup runs (before the counted run)

Setup runs fix the shells and the host's side, never the passes or the rules above.

*2026-12-23, desktop Chrome for Testing 159.0.8154.112, headless, SwiftShader, over the relay, a 4-core cloud container* (what the shells would have met):

1. **The relay carried no opening ask.** The viewer dials with `?ask=fill:0-55` on the WebSocket's URL and sends no
   `stream_frames` (`docs/WIRE.md` §The opening ask); the relay dropped the query, so the server waited for a control
   stream that never came ("accept control bidi: closed by peer", every 6 to 12 s) and the page painted nothing.
   `relayed-page-cost.md`'s arms did not use the opening ask, so its result stands. Fixed in `lab/loopback-relay`:
   the upgrade's `ask=` becomes the FoD message the raw QUIC mapping sends in its place (`stream_frames` or
   `request_frame`), tested.
2. **The viewer check's hooks named `SharedArrayBuffer` unguarded** (`lab/viewer/hooks.js`), which a page that is not
   isolated does not define: every check ended "SharedArrayBuffer is not defined". Fixed in the lab file; the product
   names it only behind a lab setting or the cine's `wait` source.
3. Then, not isolated, the guard relaxed: first visit 56 of 56 exact, read-backs worst 0; again, 56 of 56 from the
   cache with the page kept 15 s (31 of 56 when closed at once); return: jump, five scrolls and the ask each painted.

*2026-12-23, the CI runs before the counted ones* (rows under [`viewer-in-app-shell/`](viewer-in-app-shell/), one
folder per run's commit, `setup-<commit>`):

4. `7229143d3` (run 51213315427). iOS: the drive script, injected as a user script, was not yet defined when the shell
   called it on 4 of 6 return visits (jump and scroll not run); the shell now evaluates it itself. Android: every visit
   timed out with nothing kept, so the shell gained the page's console and status line (`f452cea5c`); then the page's
   files were missing from the app (a relative path at build), fixed at `3426e7a67`.
5. `3426e7a67`, `79e5286c3`, `25b077967` (runs 51244816959, 51250998006, 51256772601). **Android, both WebViews: the
   page loads from `https://appassets.androidplatform.net/` but the downloader never starts**, "decoder k crashed:
   undefined", where k is always the last of the decoders asked for (1, 2 or 3). Every file the decoder worker asks for
   reached `shouldInterceptRequest` but `client/decode/frame-buffer.js`, which only `decoder.js` imports and which
   was neither served nor refused: *derived*, the decoder is a worker started inside the downloader's worker, and its
   module imports bypass the app's interception, so they go to a host that does not exist and the module graph fails
   (a plain `error` event, no message). Not traced in Chromium's source; DevTools did not attach to the nested workers
   (`8966591b1`). The shell then serves the page over loopback (above). What it costs the route: an Android shell
   cannot serve this client from `shouldInterceptRequest` (or `WebViewAssetLoader`, which rides on it) while the client
   starts its decoders from its downloader.

## Results

*Not yet run.*
