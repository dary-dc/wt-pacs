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
   (`8966591b1`). The shell then serves the page over loopback (above). What it costs the route, *scope: this shell
   at WebViews 133 and 162*: served through `shouldInterceptRequest`, the client did not start its decoders. *Corrected
   2026-12-23 (this said an Android shell cannot serve this client from `shouldInterceptRequest` or
   `WebViewAssetLoader`):* the rows do not show which context fetched which file (`decoder.js` is logged served once
   with 1, 2 or 3 decoders asked, and `client/viewer/list.js` `VIEWER_CODE` names `decoder.js` and `frame-buffer.js`
   among the files the list preloads), so the nested worker's bypass is derived, not shown, and no source was found.
   The smallest check that would show it, not run: a page on `appassets.androidplatform.net` starting a module worker
   inside a worker, with one static import, each intercepted path logged.

## Results, 2026-12-23 (measured, behaviour only)

The protocol above was pushed at `b2b0bf444`, before any run; its one correction (Android's origin) at `e2e6652ac`,
before the counted Android run. **Counted runs**: iOS, run 51244816959 at `3426e7a67` (no iOS file changed after it),
rows [`viewer-in-app-shell/run-51244816959-3426e7a67/`](viewer-in-app-shell/run-51244816959-3426e7a67/); Android, run
51261537959 at `e2e6652ac`, rows [`viewer-in-app-shell/run-51261537959-e2e6652ac/`](viewer-in-app-shell/run-51261537959-e2e6652ac/).
`python3 lab/viewer-shell/verdict.py` on both gives the table. *Added 2026-12-23:* the iOS run was started as a setup
run (`3426e7a67`'s message) and named counted after its rows were read (`4c497dac0`); no selection is seen, as the
iOS setup run at `f452cea5c` gives the same table cell for cell. Every visit wrote its row; no miss, no content or render
process lost. *Corrected 2026-12-23 (this said "no visit timed out"):* one fill stalled, iOS 18.6 round 3 *again*
(below). Fixtures as §The fixture: Xcode 16.4, the iOS 18.5 SDK, `macos-15`; Android 16
`BE2A.250530.026.F3`, WebViews 133.0.6943.137 (*stock*) and 162.0.8232.0 (*snapshot*).

| pass | iOS 18.6 | iOS 26.2 | Android, stock 133 | Android, snapshot 162 |
| --- | --- | --- | --- | --- |
| first frame | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| fill, painted = decoded | 3 of 3 | 3 of 3 | **0 of 3**: 56 of 56 exact, every read-back worst \|Δ\| **1** | **0 of 3**: the same |
| jump | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| scroll | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| second visit from the cache | **0 of 3**: none read from the cache | 3 of 3 | 0 of 3 by the rule: 56 of 56 from the cache, exact; the read-backs as above | 0 of 3, the same |
| back from the background, a frame asked | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |

Beside the passes (*measured*): no page was cross-origin isolated on iOS (as `ios-shell.md` i1) or on stock 133; the
snapshot's was, through the allowlist. Every frame that arrived passed its digest. *Corrected 2026-12-23 (this said
every frame of every visit, and iOS 18.6 "still fills exact"):* **one counted fill stopped short**, iOS 18.6 round 3
*again*: `received 51`, `exact 51` of `n 56`, `fillMs null`, status "received 52, exact 52 … filling", the third
read-back `{"error": "never arrived", "i": 55}`, so the check waited out its `deadline=300`. The pass's cell does not
move (that pass is 0 of 3 on iOS 18.6 for its cache), but a fill that stops is a failing part with a cause of its own.
Beside it, the same runtime's round-1 *first* fill took 48 410 ms where every other iOS fill of this run took 2 to 9 s.
The run's `relay.log` holds three `session ended: connection lost: timed out` and five WebSocket resets, unstamped, so
none can be tied to a visit; the server's log went to a file the job did not keep. Cause not found: §Rerun. After each return the asked frame
came over the wire (the status line's count rose by one), so the loopback socket or its redial carried it.

**The two failures and their causes.**

* **iOS 18.6 keeps no cache across a relaunch.** `typeof FileSystemFileHandle.prototype.createWritable` is
  `"undefined"` there and `"function"` on iOS 26.2 (*measured*, every check row). `client/transport/cache.js` writes
  each frame's file through `createWritable`, so on 18.6 `seriesDir` throws and the store falls back to memory, which a
  relaunch loses (*derived*, from the code). *Source*: MDN's compatibility data,
  `api/FileSystemFileHandle.json` (fetched 2026-12-23): `createWritable`, `"safari": {"version_added": "26"}`,
  `safari_ios` mirroring it; `createSyncAccessHandle` (a worker's synchronous handle) `"version_added": "15.2"`. So
  on an iPhone below iOS 26 the page in a shell, like Safari, caches nothing between visits; the page fills from the
  wire instead (8 of 9 fills exact and whole; the ninth stalled, above).
* **On the emulator every read-back differs by one level from the CPU reference** (frames 0, 28, 55 and 55 windowed,
  both WebViews, every visit), while iOS's Apple GPU and desktop Chromium's SwiftShader (setup above) gave 0. The
  renderer is "Android Emulator OpenGL ES Translator (Google SwiftShader)": the emulator's own GL path. *Corrected
  2026-12-23 (this offered a rounding difference in that translator as the theory):* the read-backs are at zoom 1 but
  at the emulator's DPR, `1082x2273` device pixels, about 2.63 per CSS pixel, so the painter filters at fractional
  positions; there [`client/paint/README.md`](../../../client/paint/README.md) already measures "at most 1 code on fit
  and zooms 2 and 0.5" on SwiftShader, and its exact cells are 1:1 at DPR 1 and 2 only. So Δ 1 is inside the
  painter's own measured bound at a non-integer DPR, not a cost of the route; the protocol's rule (worst 0) still
  fails it, as written. A phone's GPU at such a DPR may differ by 1 as well (the README: "the fractional zooms are
  unproved"). The digests say the decoded pixels are exact.

**Verdict, scope: two iOS simulator runtimes on one Mac runner, one x86_64 Android 16 emulator with two WebViews, CI,
one HTJ2K series.** The product's viewer page, unchanged but for its start-up guard, runs in both systems' web views
over the loopback relay: it opens, fills exact, jumps, scrolls, comes back from the background and asks a frame. What
the route costs, as found: on iOS, the start-up guard (the app-scheme page is never isolated) and, below iOS 26, the
cache between visits; on Android, this shell could not serve the page through `shouldInterceptRequest` at WebViews 133
and 162 (setup run 5, cause derived), so it serves it over loopback. The emulator's paint differs by one level, inside
the painter's measured bound at a fractional DPR, not a route cost (*corrected 2026-12-23*). One fill of 24 on iOS
18.6 stalled, not again in the rerun; cause not found (§Rerun). The relay needed the opening ask (setup 1) before any of it worked. No time here is a phone's.

## Rerun, iOS, 2026-12-23: the stalled fill

*Named before it ran.* The iOS visits of §The visits and the passes, as written: 3 rounds, iOS 18.6 and 26.2, the same
fixture. **Counted: the `ios` job's run on the commit that adds this section** (its message opens `[ios]`; the Android
job does not run on it). What changed is lab logging only, to place a stall: the relay writes one line per event,
stamped in Unix seconds and numbered by WebSocket session (opened with its opening ask, each frame from the server,
each item to the page, each message from the page, the end and its error); the server's own log, stamped, is kept
(`host/server.out`); each row carries its visit's `start` and `end`. A stall is then placed by frame: not from the
server, from the server but not to the page, or to the page but not counted by it.

**Results** (*measured*, behaviour only; Xcode 16.4, `macos-15`, the fixture above). Run 51267646542 at `8c013addc`,
rows, the relay's log and the server's under
[`viewer-in-app-shell/run-51267646542-8c013addc/`](viewer-in-app-shell/run-51267646542-8c013addc/);
`lab/viewer-shell/verdict.py` gives the table, `lab/viewer-shell/sessions.py` each relay session against its visit.

| pass | iOS 18.6 | iOS 26.2 |
| --- | --- | --- |
| first frame | 3 of 3 | 3 of 3 |
| fill, painted = decoded | 3 of 3 | 3 of 3 |
| jump | 3 of 3 | 3 of 3 |
| scroll | 3 of 3 | 3 of 3 |
| second visit from the cache | 0 of 3: none read from the cache | 2 of 3 read, **1 missed** (below) |
| back from the background, a frame asked | 3 of 3 | 3 of 3 |

* **The stall did not recur.** Every fill's relay session carried the 56 frames from the server and all 56 to the
  page (12 sessions; no frame from the server left unforwarded), and every observed fill counted 56 of 56 exact with
  read-backs worst 0. Across the four iOS runs on this page (two counted, two setup), **1 of 24 fills on iOS 18.6
  stalled, and none of 23 on iOS 26.2; cause not found.** The slow round-1 first fill on 18.6 came again, shorter
  (14 865 ms against 3 to 11 s for the other fills here; between visits on one runner only, no phone's time). What
  would find it: a run that repeats it with this logging, which places the stop by frame; more rounds on iOS 18.6
  raise the chance of one.
* **One visit missed, the harness's.** iOS 26.2 round 1 *again*'s row is byte-equal to the *first* visit's: the
  harness read the previous visit's `check.json` before the relaunched app had removed it, and the app was stopped
  before it reported. Its relay session opened with no opening ask and carried no frame (*derived*: the page was
  reading from the cache, as in rounds 2 and 3, whose sessions carried none either); not counted as a pass. Fixed in
  the lab: both `run.sh` remove the last visit's files before each launch. No earlier row is a copy (checked over
  every run's rows).
* **The relay's "timed out" lines are the return visits'.** In round 1 on both runtimes, the return's QUIC session
  ended `connection lost: timed out` (the server's log says the same) after the page sat in the background, and the
  page dialled a new socket for the frame asked after the return (1 frame, painted); in rounds 2 and 3 one socket
  carried the whole visit. That is §Predictions' "a socket the system closed in the background is dialled again",
  holding; no fill session timed out.

## In plain words, for the owner

We put the real viewer page, the one the browser shows, inside two tiny test apps: one on Apple's iPhone simulator,
one on an Android emulator, both on GitHub's machines, and fed it pictures through a small local relay standing in
for the app's own network part. On both, the page opened the demo's breast tomosynthesis series, loaded all 56
pictures intact, jumped and scrolled, survived being sent to the background and brought back, and fetched a new
picture afterwards. So the plan of keeping our web client inside an app does not fail on the web views themselves.
Three things need a word. On iPhones before iOS 26 the app would not keep pictures between visits, because that
Safari version lacks the file-writing call our cache uses; the page still works, it just downloads again. On Android
the app must serve the page from a little local web server rather than the usual "intercept" hook, because our
decoder threads' files slip past that hook. And on the Android emulator the drawn picture was one brightness step off
from the reference, probably the emulator's graphics, not the phone's; a real phone should be checked. To get this far
we also fixed the relay, which ignored the page's first request. One more thing, after review: once in 24 loads on the older
iPhone system the download stopped five pictures short; we ran the iPhone half again with the relay logging every
picture it passed on, and it did not happen again, so its cause is still unknown and the logging is in place for the
next time. The Android brightness step turned out to be the drawing code's own known rounding when the screen's pixel
density is not a whole number, already recorded for it, not something the app adds. **Owner's decisions:** whether the client's start-up
check may drop its isolation requirement for app shells (the iOS shell needs it), and whether the cache should gain a
path for iOS below 26 (`createSyncAccessHandle` in the downloader's worker, available since 15.2), or accept no cache
there.

## On a phone: the commands (2026-12-24)

*Written by the row that builds them, before any phone run; nothing here has run on a phone.* §The visits and the
passes, §The page and `verdict.py`'s rules run **as written**, the phone in place of the emulator. What the phone
changes, each said:

1. **The shell is the kit's**, not built at the sitting: `viewer-shell-dbts_a1.apk` from the `app-shell-phone-cell`
   job, built by the steps `android/run.sh` runs (`serve.sh`'s site for `dbts_a1`, `LINK=ws`, `drive.js`), installed by
   `APK=`. The shell has no native code, so the one APK serves arm64 and the emulator alike. Its SHA-256 and the
   series it bundles are in the kit's `SHA256SUMS`; the laptop serves those same series files, so a visit's digests
   are checked against the bytes the APK was built for.
2. **The host is the laptop** the phone is on by USB: the release's `series-server --raw-quic` and `lab/loopback-relay`
   on its loopback, the phone reaching the relay through `adb reverse`, as the emulator did. No lab host: the native
   phone plan's §A is corrected to this (2026-12-25, its reasons there): the relay must sit where `adb reverse` ends, and
   the passes read the page's digests and paints, which the server's host does not enter (*theory*).
3. **One web view**: the phone's own, labelled `phone`; the snapshot arm is not run (a user build does not take
   another provider).
4. Each row carries its visit's `start` and `end` on the laptop's clock, the relay's log's clock, for the void rule.
5. **The return visit opens `?preset=on-demand`**, the preset `?fill=0` named: the release refuses `?fill`
   ("error: refused: ?fill — ?preset= names the data usage: on-demand, nearby, wider, whole-series", *measured* in the
   emulator's dry run below), so every return visit failed before it painted. The same preset, by its current name;
   `ios/run.sh` alike.

**Void** (the native phone plan's A1): a *first* or *return* visit whose window holds no relay session that carried a
frame to the page (`sessions.py`), reported and not counted; *again* reads from the cache by design and is not voided
so. A round with a void visit is run once more (`ROUNDS=1`, a new `OUT`); still void, that pass gives no verdict.

```bash
# the laptop, this branch at the cell's commit; the phone on USB, Wi-Fi on, mobile data off, screen unlocked
gh run download RUN -R dary-dc/wt-pacs -n phone-kit -D kit && (cd kit && sha256sum -c SHA256SUMS)
cargo build --release -p series-server && (cd lab && cargo build --release -p loopback-relay)
bash client/transport/ts/build.sh --product
adb shell dumpsys webviewupdate | grep -i 'current webview package' | tee phone-webview.txt
APK=kit/viewer-shell-dbts_a1.apk OUT=phone/vs lab/viewer-shell/android/run.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json phone
python3 lab/viewer-shell/verdict.py phone/vs/rows.jsonl
python3 lab/viewer-shell/sessions.py phone/vs/rows.jsonl phone/vs/host-phone-ws/relay.log
```

About 30 minutes (*theory*, 9 visits). The emulator's dry run of these commands: §Dry run on the emulator.

### Dry run on the emulator

**The kit** is run 51681425642's `phone-kit` artifact at `50d3fc189` (`gh run download 51681425642 -R dary-dc/wt-pacs -n phone-kit`); its SHA-256 sums, `viewer-shell-dbts_a1.apk` `f6709e07…`, `kept-dbts_a1.apk` `b8292c9b…`, `kept-dbts_b_max.apk` `857f4daa…`, `compose.apk` `c1e92278…` (its libraries for `arm64-v8a` and `x86_64`, `compose-libs.txt`) and the series beside them, in full in [`viewer-in-app-shell/dry-run-51681425642-50d3fc189/SHA256SUMS`](viewer-in-app-shell/dry-run-51681425642-50d3fc189/SHA256SUMS). A run's artifacts expire: a later sitting rebuilds the kit by pushing to this branch, and quotes the new sums. *Corrected 2026-12-25:* the sitting's kit is now run 51823578306's at `faa0c1e09` (`gh run download 51823578306 -R dary-dc/wt-pacs -n phone-kit`): the earlier kits' page kept dialled the emulator's `10.0.2.2` for its relay, which a phone does not have, and is now told `127.0.0.1` at launch (`client-cost-emulated.md` §On a phone, item 3); its sums, `viewer-shell-dbts_a1.apk` `3f0536e6…`, `viewer-shell-fallback-dbts_a1.apk` `8d19aa86…`, `kept-dbts_a1.apk` `e4794641…`, `kept-dbts_b_max.apk` `8acfb16a…`, `compose.apk` `e34126cf…`, in full in [`../../app/evidence/client-cost-emulated/relay-at-launch-51823578306-faa0c1e09/SHA256SUMS`](../../app/evidence/client-cost-emulated/relay-at-launch-51823578306-faa0c1e09/SHA256SUMS).

*Measured, behaviour only*: run 51681425642 at `50d3fc189`, one round, the image's WebView 133.0.6943.137 on the
emulator of §The fixture, the kit's APK installed by `APK=`, unrooted (`adb shell whoami` is `shell`); rows in
[`viewer-in-app-shell/dry-run-51681425642-50d3fc189/`](viewer-in-app-shell/dry-run-51681425642-50d3fc189/). First frame, jump, scroll and the return's asked frame
hold; *fill* and *again* fail by the rule only on the read-backs' worst |Δ| 1, as §Results found on this emulator
(56 of 56 exact, *again* 56 of 56 from the cache). `sessions.py` places a relay session carrying frames in *first*
(56 to the page) and *return* (8), none in *again*: the void rule reads as written. The run before it (51674105573 at
`c34a2fc01`) found the return's `?fill=0` refused (item 5).

## A network that drops UDP (the native phone plan's A5, 2026-12-25)

*Decides* (the plan's A5, from the decision page §5): whether the page's WebSocket serves, inside the app, a reader whose
network drops UDP. *Form, as the plan writes it:* the shell as in §On a phone, the series server's UDP port dropped by a
firewall rule the commands add and remove (`android/udp_dropped.sh`, `iptables` on the laptop, which serves the frames:
item 2), 5 first visits, behaviour only. *Void:* the cell, when the server's log shows a QUIC session (`session path`):
the rule did not hold. **Corrected 2026-12-25:** the shell is the fallback form (§The fallback form below), the plan's
first form failing by construction (what follows); the rule, the void rule and the 5 visits unchanged. **Corrected
again 2026-12-25** (§The server told at launch): the kit's APK told its server at launch, no build at the sitting; the
page's WebTransport met by a bound, silent port (`DROP=port`, no sudo) in place of the rule, which agreed with it on
the emulator and stays for CI; the void rule and the 5 visits unchanged.

**The commands are §The fallback form's** (*superseded 2026-12-25*: this block ran the `ws` APK,
`APK=kit/viewer-shell-dbts_a1.apk`, and `sessions.py` on the relay's log; with `udp_dropped.sh` now serving the fallback
form by default, it would sit that APK against the fallback form's server and fail as below). Sudo on the laptop, a
Linux one: another system's firewall is not written here.

**Whether the shell lets the page fall back to its WebSocket** (*read* in the code at this branch): **it does not.**

1. The shell's transport file (`serve.sh`) names `client ws` and, as `ws_url`, the loopback relay; the viewer hands the
   WebSocket fallback to the `ts` client only (`client/viewer/head.js`: `fallback: client === "ts" ? CLIENTS.ws[0] :
   undefined`).
2. The page's one WebSocket ends at the relay, the stand-in for the native part, whose leg to the server is QUIC
   (`lab/loopback-relay`, `quinn`'s `connect_with`). The drop cuts that leg; the page's WebSocket stays open to a relay
   with nothing behind it.
3. The shell's page may dial nothing else: its `Content-Security-Policy` is `connect-src 'self' ws://127.0.0.1:*`
   (`MainActivity.kt` `HEADERS`), so neither WebTransport nor a `wss:` to the server is allowed; and `serve.sh`'s server
   has no `--websocket`.

So A5 as written answers "a visit that does not" by construction (*theory*): it tests the lab shell, not the claim that
the page's own WebSocket reaches the server over TCP. That claim needs a shell whose page holds the product's `ts`
client with its fallback and may reach the server (connect-src, a `--websocket` server): a change to the lab shell,
put to its own row before A5 is sat: §The fallback form.

### Dry run on the emulator, UDP dropped

*Measured, behaviour only*: run 51691446433 at `78eec708a`, the emulator and kit of §On a phone's dry run rebuilt at that
commit (WebView 133), `udp_dropped.sh` as above, `iptables` on the runner. The rule was in place before the first visit
(`-A INPUT -p udp -m udp --dport 4433 -j DROP`) and gone after the last (`-P INPUT ACCEPT` alone); the server's log held
no QUIC session, so the cell is not void (**corrected 2026-12-25:** that file was empty whatever passed: the server logs
to stdout, `server.out`, which the void rule did not read and the artifact did not carry; §The fallback form). **5 of 5 visits not exact, 0 frames received**: each page stayed on `client ws`,
re-dialled the relay 14 times a visit on average (70 relay sessions), and every relay session ended "30 s, QUIC
handshake: timed out" with nothing from the server. As read in the code: the page's WebSocket to the relay opens, its
leg to the server is the one dropped, and nothing falls back. The runner's step output, the rule's lines and
`sessions.py`'s 70 lines: [`viewer-in-app-shell/udp-dropped-51691446433-78eec708a/step.txt`](viewer-in-app-shell/udp-dropped-51691446433-78eec708a/step.txt)
(the run's artifact did not carry the cell's own files; the workflow now uploads them). §On a phone's visits in the same
run held as in its dry run above (`vs-verdict.txt` there). *Scope:* one emulator, one web view; a phone's web view is
the same code here (the CSP and the transport file are the shell's, not the system's).

### The fallback form (2026-12-25)

*What changes, nothing else:* `LINK=fallback` in `serve.sh` writes the transport file the product's host writes for a
page with WebTransport: `client ts` (so `head.js` gives it the WebSocket fallback), `wt_url` `https://SERVER_HOST:4433/`
and `ws_url` `wss://SERVER_HOST:4433/`, the server's own; the server is started with `--websocket` and
`--allow-origin http://127.0.0.1:47200` (the shell's page origin, not the host it dials). The shell reads that file and,
for a `ts` client only, adds its two origins to `connect-src` (`MainActivity.kt` `serverOrigins`); every other form's
headers are as before. The relay still starts and nothing dials it. `udp_dropped.sh` runs this form by default, with
`DROP=0` the same 5 visits with no rule; the viewer check's result now carries `overWebSocket`, the consumer's own
flag (`lab/viewer/check-view.js`). *Behaviour expected (theory):* no rule, every visit over WebTransport; the rule in
place, the first dial to WebTransport fails unreached, the downloader dials `ws_url` and every visit is exact over the
WebSocket (`client/transport/downloader.js` `dialEither`).

**Does the shell's `onReceivedSslError` cover the `wss:` dial?** *Read*, Chromium at `main` 164ed35e6dc1 on 2026-12-25,
not the emulator's 133 (the run below is the check). The lab's certificate is self-signed and names `localhost` and
`127.0.0.1`, so a `wss:` to it fails verification; `serverCertificateHashes` covers WebTransport only. The path, quoted:

1. `services/network/websocket.cc`, the handshake's error goes to the page's observer:
   "`impl_->url_loader_network_observer_->OnSSLCertificateError(url, net_error, ssl_info, fatal, ...)`".
2. `content/browser/websockets/websocket_connector_impl.cc`, that observer is the frame's:
   "`storage_partition->CreateURLLoaderNetworkObserverForFrame(frame_id)`"; a dedicated worker's socket names its
   ancestor frame (`dedicated_worker_host.cc`: "`ancestor_render_frame_host->GetGlobalId()`").
3. `content/browser/ssl/ssl_manager.cc`, with a frame and no remembered decision:
   "`GetContentClient()->browser()->AllowCertificateError(web_contents, cert_error, ssl_info, request_url,
   is_primary_main_frame_request, fatal, ...)`"; the one test before it, `ShouldDenyRequestOnCertificateError`, is
   content's default in WebView ("`return false;`", not overridden in `aw_content_browser_client.cc`).
4. `android_webview/browser/aw_content_browser_client.cc`, WebView's `AllowCertificateError` hands every request to
   the app: "`client->AllowCertificateError(cert_error, ssl_info.cert.get(), request_url, ...)`", and
   `aw_contents_client_bridge.cc` calls the Java side's `allowCertificateError`, which reaches `onReceivedSslError`.

So (*read*) the shell's `handler.proceed()` admits the `wss:` dial as it admits a page load; its event names the
error (`certificate refused by the WebView: ...`). A run where the WebSocket fails its handshake refutes this.

**The cost on a phone** (*theory*; **corrected 2026-12-25**, §The server told at launch below): the phone's page must
reach the laptop's UDP 4433 when no rule is in place, and `adb reverse` carries TCP only, so `SERVER_HOST` is the
laptop's address on the Wi-Fi the phone is on. *Was:* that address written into the APK's transport file, so the APK
built on the laptop at the sitting, one Gradle build per command; the laptop has no Gradle and no Android SDK, so it
could not. *Now:* the kit's fallback APK, told the server's whole transport file at each launch. The rule names no
interface, so it drops the phone's datagrams on the laptop's Wi-Fi as it drops the emulator's on loopback. A page on
`127.0.0.1` dialling a private address passes Chromium's local network checks (loopback is the most private space;
*not read* for WebView 133).

```bash
# as §On a phone (the kit downloaded, series-server, loopback-relay and the ts client built on the laptop), the phone also
# on the laptop's Wi-Fi; ADDR the laptop's address there; no Gradle, no Android SDK but adb, no sudo
APK=kit/viewer-shell-fallback-dbts_a1.apk SERVER_HOST=ADDR DROP=0 OUT=phone/udp-passing lab/viewer-shell/android/udp_dropped.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json phone
APK=kit/viewer-shell-fallback-dbts_a1.apk SERVER_HOST=ADDR DROP=port OUT=phone/udp lab/viewer-shell/android/udp_dropped.sh kit/dbts_a1.sbnd kit/dbts_a1.metadata.json phone
```

*Superseded 2026-12-25*, the same two with no `APK=`, `GRADLE=` set and `DROP=` unset (the firewall rule, sudo). On the
phone no rule is in place for the `DROP=0` arm, so its `rule.txt` reads "no rule"; `DROP=port`'s reads the silent port.
The emulator run's `udp-passing/datagrams.txt` comes from an `ACCEPT` rule the workflow adds there to count the
datagrams that reach the port, a counter with no verdict of its own. *Corrected 2026-12-25:* the kit's certificate is
no longer the visits' (`serve.sh` `CERT=` is gone); each `serve` call makes one, `-days 2`, and the launch extra names
its hash, so a kit older than two days still serves (*theory* until the run below).

### The fallback form on the emulator (2026-12-25)

*Measured, behaviour only*: run 51713146988 at `bcfcb8866` (the form's `54d92e3af` with another row's cost fix), the
kit's `viewer-shell-fallback-dbts_a1.apk` built with `SERVER_HOST=10.0.2.2`, the emulator and WebView 133.0.6943.137 of
§Dry run on the emulator, 5 first visits with no rule then 5 with it. Rows:
[`viewer-in-app-shell/fallback-51713146988-bcfcb8866/`](viewer-in-app-shell/fallback-51713146988-bcfcb8866/).

| | visits exact | over |
|---|---|---|
| no rule | 5 of 5, 56 of 56 frames each | the WebSocket, 5 of 5 |
| UDP 4433 dropped | 5 of 5, 56 of 56 frames each | the WebSocket, 5 of 5 |

The rule was in place before the dropped visits and gone after (`rule.txt`, `rule-after.txt`). Each visit's shell
event reads "certificate refused by the WebView: 3, accepted (the lab's own)" (3, `SSL_UNTRUSTED`) and the web view's
log "net_error -202" (`ERR_CERT_AUTHORITY_INVALID`) once a visit (`logcat-tls.txt`): the `wss:` path read above holds on
this emulator. **So the page's own WebSocket reached the server over TCP and every visit was exact with UDP dropped.**
**Not shown: that the form uses WebTransport when it can.** With no rule every visit also went over the WebSocket, and
its first picture came sooner than with the rule (not interleaved, so no time is quoted), so WebTransport failed at
once rather than waiting out a drop; its error is not in the rows. Nor is the void rule read: `udp_dropped.sh` counted `session path` in `server.log`,
empty here as in every earlier cell, the server's lines being on stdout. Both fixed at `ea09aeea6` (the rule reads
`server.out`, which the artifact now carries; a counting rule says how many datagrams reached the host with no drop).
*Scope:* one emulator, one web view; no time here is a phone's.

**Run again, 51720059534 at `ea09aeea6`** (same fixture; rows:
[`viewer-in-app-shell/fallback-51720059534-ea09aeea6/`](viewer-in-app-shell/fallback-51720059534-ea09aeea6/)): the same
10 of 10 exact over the WebSocket. With no rule, 20 datagrams to UDP 4433 reached the host (`datagrams.txt`) and the
server logged two QUIC handshakes a visit, each "aborted by peer: ... 46: certificate unknown" (`server.out`, 10 of
10): **WebTransport reached the server and the page refused its certificate.** The cause, read in the code: `serve()`
makes a new certificate at every call, so the kit's APK names, in its bundled transport file, the hash of the
certificate made when the kit was built, not the one its visits serve. The `ws` form is untouched by this (its relay
takes the hash at the visit); a phone build made at the sitting is too (one `serve` call writes both). With the rule,
no QUIC session at the server (`session path` 0, now read from `server.out`): not void. Each visit's first `wss:`
handshake also ends "CertificateUnknown" at the server before the shell's `proceed()` lets the next one through (5 of
5 visits; `server.out`), one TLS round trip more per visit on this certificate (*theory* for its cost). Fixed at the next
commit: the kit carries the fallback APK's certificate (`kit/fallback-cert/`) and its visits serve it (`serve.sh`
`CERT=`); the cell is run again. (*Superseded 2026-12-25* by §The server told at launch: the certificate is the visit's
own and the APK is told its hash.)

**Run again, 51725595071 at `1c68c3048`**, the kit's certificate served (same fixture; rows:
[`viewer-in-app-shell/fallback-51725595071-1c68c3048/`](viewer-in-app-shell/fallback-51725595071-1c68c3048/)):

| | visits exact | over | QUIC sessions at the server | `wss:` handshakes refused |
|---|---|---|---|---|
| no rule | 5 of 5, 56 of 56 frames each | WebTransport, 5 of 5 | 5 | 0 |
| UDP 4433 dropped | 5 of 5, 56 of 56 frames each | the WebSocket, 5 of 5 | 0 (not void) | 5, one a visit, before `proceed()` |

The rule was in place before the dropped visits and gone after; with no rule, 26 902 datagrams reached the server's
port. **Verdict (behaviour only):** in the fallback form the page inside the app dials WebTransport when UDP passes and,
when it is dropped, falls back to its own WebSocket to the server and gets every frame exact. So A5 can be sat as a test
of the decision page's §5 claim, in this form, with the phone's APK built at the sitting (§The cost on a phone above; *corrected 2026-12-25:* the kit's APK, told its
server at launch, §The server told at launch).
*Scope:* one emulator image, WebView 133, one series (`dbts_a1`, 56 frames), first visits only, a firewall drop on the
host (not a network that drops UDP on its way); nothing here is a phone's time or a phone's web view.


**In plain words, for the owner.** The lab app could not show whether the viewer falls back to a WebSocket inside an
app, because its page only ever talked to a local stand-in that itself needed UDP. The new form lets the page talk to
the server directly, as the product's own page does. On the emulator, with UDP open the page used WebTransport every
time; with UDP blocked it switched to the WebSocket every time, and all 56 images arrived intact in every visit. Two
lab faults came out on the way and are fixed: the check that should void a run read an empty log, and the prebuilt
app named a different certificate from the one its server used. The phone test (A5) can now be run in this form; on
a phone the app has to be built at the sitting with the laptop's Wi-Fi address.

### The server told at launch (2026-12-25)

*Decides:* whether A5 runs from the kit alone, on a laptop with no Gradle and no Android SDK but `adb`. *Read* at
`1a046b39a`: the fallback APK carries two things of its server, both in its transport file (`wt/dev-transport.json`,
written by `serve.sh`): `SERVER_HOST`, and the hash of a certificate made `-days 2`. An APK told only the address would
still refuse a server started two days after the kit.

*What changed, at `1e233139e`, lab code only:*

1. The shell takes one optional launch extra, `transport`, the **whole transport file**, and serves it in place of its
   own asset of that path (`AssetServer`); it also feeds the `connect-src` origins. No address field, no parsing beyond
   the origins the shell read already; absent, the APK's own file as before. `run.sh` passes the file `serve` wrote for
   the visit's server on every start (`--es transport '…'`, single-quoted on the device's shell: the file holds no
   single quote); `TRANSPORT=FILE` passes another, `TRANSPORT=none` nothing. Only the launches carry it: the return
   visit's relaunch from home does not (not used by A5, first visits only).
2. The kit's fallback APK is built with `SERVER_HOST=192.0.2.1` (a documentation address, RFC 5737), so a visit that
   is exact was served by the extra. The kit carries no certificate and no key (`kit/fallback-cert/` and `serve.sh`'s
   `CERT=` removed).
3. `udp_dropped.sh` with `APK=` needs `adb`, `openssl`, `git`, `python3` and the three builds of §On a phone; its first
   line names what is missing. `DROP=port` (the default) meets WebTransport with silence and no sudo: `serve`'s
   `WT_PORT` puts UDP 4434 in `wt_url`, where a socket is bound (so no ICMP "port unreachable" answers) and never read;
   `ws_url` is the server's. `DROP=rule` is the firewall rule as before (sudo); `DROP=0` neither.
4. **The server's binary is the laptop's own build** (`cargo build --release -p series-server` and the relay, as §On a
   phone's commands already run), not the kit's: one fewer file to trust, and no runner's glibc assumed on the laptop.

*Predictions (theory; the brief's, pushed in its queue file before this run):* no extra, the page dials `192.0.2.1`
and no visit is exact; a wrong hash, WebTransport refused and every visit exact over the WebSocket; the extra with
nothing dropped, every visit over WebTransport; dropped by the rule or met by the silent port, every visit exact over
the WebSocket, with no QUIC session at the server in either (to the page both are silence). If rule and port agree,
the port is the sitting's form and the rule stays for CI; if they differ, the rule stays and the difference is said.
*Dry run*, the existing job: 5 visits each for `DROP=0`, `rule`, `port`, then one with no extra and one with a hash of
zeros; the step fails unless the counts are 5, 5, 5, 0 and 1.

*Measured, behaviour only*: run 51802860263 at `1e233139e`, the emulator and WebView 133.0.6943.137 of §Dry run on the
emulator, the kit's `viewer-shell-fallback-dbts_a1.apk` (`8a37588a…`, its bundled file naming `192.0.2.1`, read from
the APK) started by `udp_dropped.sh` with `SERVER_HOST=10.0.2.2`, a new certificate at every arm. Rows, the kit's
`SHA256SUMS` and the step's counts: [`viewer-in-app-shell/launch-51802860263-1e233139e/`](viewer-in-app-shell/launch-51802860263-1e233139e/).

| arm | visits exact | over | QUIC sessions at the server | `wss:` handshakes refused |
|---|---|---|---|---|
| `DROP=0`, the extra | 5 of 5, 56 of 56 frames each | WebTransport, 5 of 5 | 5 | 0 |
| `DROP=rule` (UDP 4433 dropped) | 5 of 5, 56 of 56 each | the WebSocket, 5 of 5 | 0 (not void) | 5, one a visit |
| `DROP=port` (UDP 4434 silent) | 5 of 5, 56 of 56 each | the WebSocket, 5 of 5 | 0 (not void) | 5, one a visit |
| no extra (`TRANSPORT=none`) | 0 of 1 | none: "the downloader failed to start: Opening handshake failed." | 0 | 0 |
| a hash of zeros | 1 of 1, 56 of 56 | the WebSocket | 0; 2 handshakes "certificate unknown" | 1 |

With no rule, 26 656 datagrams reached UDP 4433 (`datagrams.txt`); the rule was in place for its arm and gone after.
**So the extra carries the server** (the baked address serves nobody, and every visit given the extra was exact on a
certificate made at that arm) **and its hash** (a wrong one turns WebTransport to the WebSocket), through `adb shell`'s
two shells intact. **The silent port and the rule agree** in every cell, so `DROP=port` is the sitting's form (no sudo)
and the rule stays for CI. No time is quoted: the arms ran one after another on a runner, not interleaved. *Scope:* one
emulator image, one web view, `dbts_a1` (56 frames), first visits; the silent port is silence at the laptop, not a
network that drops UDP on its way; nothing here is a phone's. *Not checked:* the laptop's own firewall on 4434 (it would
only make the silence a drop); a kit older than two days (*theory*: the certificate is the visit's, so its age is not
the kit's); the commands on a laptop with no SDK (the review row follows them).

**In plain words, for the owner.** The phone test A5 needed the test app built on the laptop at the sitting, because the
app had the server's address and its certificate baked in, and the laptop cannot build Android apps. Now the app is
told its server each time it starts, so the app from CI works with any laptop and any fresh certificate. On the
emulator it behaved exactly as before: WebTransport when UDP is open, the WebSocket with every image intact when UDP is
blocked, whether blocked by a firewall rule or by a port that never answers; without being told its server the app
reaches nothing, and told a wrong certificate it falls back to the WebSocket. The sitting needs no sudo and no Android
build tools: the kit, `adb`, and the server built on the laptop.
