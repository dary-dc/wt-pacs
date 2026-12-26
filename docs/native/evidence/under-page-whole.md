# The release's viewer over the app's view: form B whole (Android emulator, iOS simulator)

Form B of the app's routes: the page keeps its controls, the app holds the connection, the decoding and the paint, and
our Rust holds the connection. [`paint-under-page.md`](paint-under-page.md) showed it on a cut-down page (a slider and
a finger over frames already loaded). This page runs it with **the release's own viewer** (`claude/release-v0` at
`851d5130c`), its controls unchanged, the app connecting when the page connects, and a network change in a fill.
Behaviour only: no time from an emulator or a simulator is a phone's.

## Decision

**Do the release's viewer's controls work with no decoder, no transport and no paint in the page, across a network
change?**

| outcome | what it leads to |
| --- | --- |
| A. Every check below passes on both systems | form B is a whole route; its price is the list of what still crosses the link (§Results, the table) and what the page loads for nothing |
| B. Some control needs the picture or the transport in the page | that control is listed as B's price, with what it would take in the app |
| C. A gesture's frames are not all painted, or the picture does not show through at the page's rectangle | the app's view is fixed before B is judged |
| D. The fill does not end whole after Wi-Fi goes off in it | the native client's network change is owed before B ships (a fix row), whatever else passes |

## The way

* **The page** is the release's tree, served by the app from its own files (`lab/viewer-shell/whole/site.sh`). Two
  modules are replaced, by path: `client/view/view.js` by `lab/viewer-shell/whole/view.js`, the same class and methods
  `viewer.js` calls, each a JSON message to the app, and `client/decode/wasm-glue.js` by one line that builds nothing.
  `client/transport/`, `client/decode/` and `client/paint/` are left out, but three files the page's own modules
  import, or import on a path the visit does not take (`decode/depth-cut.js`; `paint/voi.js` and `paint/reference.js`, which
  `controller.js` imports only in a function the app's view never calls). The page's one change is a line of style,
  `html, body { background: transparent }`, without which its black covers the app's view (`index.diff` in the
  rows). The visit's driver (`drive.js`) is added as a second module; it dispatches the gestures on the page's own
  elements, so the viewer's handlers run unchanged.
* **The seam** is the view's own contract, `client/view/view.js` at the release: "`emit(type, event)` hears renderer,
  progress, shown, withheld `{i, reason}` and failed `{scope: frame | series | cache | worker, reason}`". The
  transport's contract (`client/contract/`) lies below it and is not reached: the app holds the session.
* **The app's view** (`lab/app-painter/src/whole.rs`): the page's messages in, the view's events out. `connect` dials
  the series with the native client (`client/native`, raw QUIC, `wt-pacs/1`); the link's data preset is honoured as far
  as on demand (each slice asked when shown) against the rest (the whole series filled); `show` paints the slice if it
  is held, `display` repaints it with the page's window, invert and pose, `exact` asks the slice's exact frame, which
  is painted once its digest matches. Each paint is read back and compared with the same frame painted off screen.
  A session that ends, or whose network the system has replaced, is dialled again at once while it owes frames: the
  native client sends no keep-alive, so a session idle 30 s is closed by its timeout (seen in the setup runs: the
  lossless frame, asked after it, never came). The app passes the system's news of a new default network (Android's
  `registerDefaultNetworkCallback`, iOS's `NWPathMonitor`) as the message `network` (§The network change, the fix).
  The native client's raw QUIC carries one series a session, so the optimal-quality view's exact series is on a second
  server and a second session (the page's own client asks both on one).
* **The picture's rectangle** is the page's: the view sends it whenever it has moved (at each show and display, and on
  a resize of the picture), and the app moves its own view there.
* **Android** (`WholeActivity.kt`): a `SurfaceView` moved to the page's picture rectangle, under a transparent
  `WebView`; the page's messages by `addWebMessageListener`, the app's by the listener's reply proxy, polled every
  100 ms for news (frames landed, progress). **iOS** (`Whole.swift`): a `CAMetalLayer` view at the same rectangle under
  a transparent `WKWebView`; the page's messages by a script message handler, the app's by `callAsyncJavaScript`.
* **Rust alone was not tried** (*theory*, sources read 2026-12-25). wry, the web view of Tauri, makes Android's web view
  through Kotlin it generates: "You need to set a few environment variables that will be used to generate the
  necessary kotlin files that you need to include in your Android application for wry to function properly", and
  "Your main Android Activity needs to inherit `AppCompatActivity`, preferably it should use the generated
  `WryActivity` or inherit it" (docs.rs, `wry`, §Android). A surface under that web view is a change to that generated
  activity's layout, in Kotlin, so the Android half cannot be Rust alone; the iOS half could be (wry makes the
  `WKWebView` from Rust), but a Rust-only iOS beside a Kotlin Android is two ways for one row. The trial's Kotlin and
  Swift are used, each a thin carrier: every decision of the view is in the shared Rust.

## Protocol

Pre-registered 2026-12-25, before the first counted run; setup runs carry `[setup]` and are not counted.

**Fixtures.** The demo's first set as `scripts/demo-series.sh` makes it in CI: its AV1 view at Q 8, G 1
(`dbts_a1-q8-g1`, a depth cut where the script names it so) served on port 4433, and its exact HTJ2K series
`dbts_a1` on 4434, two `series-server --raw-quic` on the runner, one certificate. Android: GitHub's `ubuntu-24.04`, one
x86_64 emulator, `android-36;google_apis`, `pixel_6`, `-gpu swiftshader_indirect`, the image's WebView, the servers at
`10.0.2.2`. iOS: GitHub's `macos-15`, iPhone 16 simulators on iOS 18.6 and 26.2, the servers at `127.0.0.1`. 3 rounds.

**Each visit** (`android/whole.sh`, `ios/whole.sh`): launch; the page opens the viewer as a reader's link would, with
`?drive=1`; the fill ends (or, on demand, at once); then, in order, **step** (the page's ArrowDown), **scroll** (one
finger 12 moves of 16 CSS px, a move a refresh), **jump** (the slider to ⌊2n/3⌋), **contrast** (the finger button to
window, one finger 10 moves of (8, 4) px, the button back), **zoom** (two fingers spread from 100 to 200 px in 10
moves), **pan** (two fingers 150 px apart moved by (40, 30) px in 10 moves), **reset** (the page's `0`), **cine**
(the cine button, 2 s, the button), **lossless** (the lossless button, then up to 30 s for its label); mark *before*
(the screen and the read-back); the app sent to Settings for 10 s and brought back; **step**; mark *return*. Visits:
`whole` (the default preset), `on-demand` (`?preset=on-demand`), and on Android `change` (as `whole`, Wi-Fi turned off
by `svc wifi disable` as soon as the page's status line counts a frame received, back on after *before*). Mutants in
round 1: `opaque` (the web view left opaque) and `drop` (every third show answered "painted" with no paint).

**Checks and predictions** (*theory*, from the release's `touch.js`, `slider.js`, `viewer.js` and `whole.rs`;
`whole/verdict.py`):

1. *Modules*: no file of `client/transport/`, `client/decode/` or `client/paint/` answered, but the three kept; the
   page's preloads of the rest are refused (404), listed.
2. *Gestures*, each against the messages it sends and the frames painted for it, 0 bytes differing from the off-screen
   paint, the slice number settled (no "· …"): step 1 show / 1 painted; scroll **24 / 24**; jump 1 / 1 at ⌊2n/3⌋;
   contrast **10 displays / 10**; zoom and pan **20 displays / 20** each (`touch.js` sets the pose on each finger's
   move, so two a move); reset 1 / 1; cine ≥ 10 shows, each painted; lossless 1 `exact`, the label "✓ Lossless", one
   frame painted from the exact series. On demand, the counts of shows hold, the frames painted may be fewer (a slice
   is painted when it lands, if still under the hand), the number settles.
3. *Picture through*: inside the app's view, outside each control's box (6 CSS px around), at least **99 %** of pixels
   within ±2 of the read-back on every channel; iOS between its status bar (62 pt) and home indicator (40 pt).
4. *Controls over*: in each control's box inside the view, at least **5 %** of pixels differing by more than 16.
5. *Every show painted*: the painter's paint count equals the `shown` events the page received marked painted.
6. *Away and back*: one repaint on return, painted, 0 bytes differing; no paint asked while away.
7. *Loaded*: every frame of the view held, none failed (on demand: fewer than all held).
8. *Change* (Android): at least one frame lands after Wi-Fi went off, the fill ends whole and nothing failed.
   **Prediction** (*theory*, `docs/native/evidence/native-migration.md`, "quinn's client socket is unconnected with no
   source address set, so a connection that does nothing may move by itself when the route moves"): the session moves
   to the mobile network by itself and the fill ends; refuted if the session ends or a frame fails.

Mutants are *killed* when `opaque` fails check 3 and `drop` fails check 5.

A gesture is *settled*, and the next begins, once the slice's number has no "· …", a `shown` has come back for each show
and display it sent (or 3 s pass with none) and no message has passed either way for 500 ms; at most 30 s. On Android
the emulator's "System UI isn't responding" dialog, when up before a visit, is answered "Wait" (as
[`paint-under-page.md`](paint-under-page.md)'s amended protocol does); both were set in the setup runs, before the
first counted run.

**Counted for the result**: per gesture, the messages each way and their bytes (JSON characters, all ASCII but the
label text); what the page loads and does not; the Kotlin, Swift and Rust added.

## Results

**Counted run**, CI 51821556002 at `de4753718`, 3 rounds; protocol pushed at `6a2a73422`, its settle rule and dialog
answer at `b5dbbfdf3`, both before it. *Measured*, behaviour only. Rows:
[`under-page-whole/android-run-51821556002-de4753718/`](under-page-whole/android-run-51821556002-de4753718/) and
[`under-page-whole/ios-run-51821556002-de4753718/`](under-page-whole/ios-run-51821556002-de4753718/).

**Fixtures and their limits.** `dbts_a1-q8-g1-cut` (56 frames of 1142 × 1785, 12 bits stored, an AV1 view at Q 8, G 1, a
depth cut to 10 bits, 4 657 899 bytes) and `dbts_a1` (its exact HTJ2K series, 67 815 143 bytes), each on its own
`series-server --raw-quic` on the runner, over the host's loopback (the emulator's NAT, the simulator's shared stack):
no real network's loss or delay. Android: one x86_64 emulator, Android 16 (API 36), `pixel_6` (1080 × 2400, 420 dpi),
WebView 133.0.6943.137, the painter on SwiftShader (Vulkan). iOS: iPhone 16 simulators (1179 × 2556) on iOS 18.6 and
26.2, GitHub's `macos-15`, the painter on the simulator's Metal. The page is the release's at `851d5130c`.
The page's gestures are DOM events it dispatches on itself: the systems' touch delivery and hit testing are not
exercised (a driven pointer has no capture: `drive.js` lets `setPointerCapture` fail, nothing else). The screens and
read-backs are compared at one mark before and one after the return, not at each gesture.

**Verdict: outcome A on both systems.** Android: every check of every visit passed, in every round. iOS: every check of
23 of the 24 trial visits passed; in one (iOS 26.2, round 1, `whole`) the scroll's count failed, **25 `shown` for 24
shows**: the rows show the extra one is slice 1 repainted 1.3 s after the step, because the picture's rectangle had
moved once (the step sent a `size`) and the app repaints at a move; it came in the scroll's window. No frame was lost,
doubled for a show, or painted wrong (0 bytes differing throughout); the check's accounting, not the route, is what
failed, and it is kept as failed. Both mutants were killed on every runtime (`opaque` by the picture through, `drop` by
every show painted).

| gesture (Android, each round alike; iOS the same counts, cine 16–18 shows) | page → app: messages, bytes | app → page: `shown`, bytes | frames painted, bytes differing | what the reader sees |
| --- | --- | --- | --- | --- |
| step (ArrowDown) | 1 `show`, 21 | 1, 208 | 1, 0 | the next slice, "AV1 view" |
| scroll, 12 × 16 px | 24 `show`, 520 | 24, 5 008 | 24, 0 | 24 slices on, one a refresh |
| jump (slider to 37) | 1 `show`, 22 | 1, 209 | 1, 0 | slice 38 / 56 |
| contrast, 10 moves | 10 `display`, 1 804 | 10, 2 204 | 10, 0 | the window moved |
| zoom, 10 moves | 20 `display`, 3 678 | 20, 4 400 | 20, 0 | twice the size |
| pan, 10 moves | 20 `display`, 3 820 | 20, 4 400 | 20, 0 | moved by (40, 30) px |
| reset (`0`) | 1 `display`, 145 | 1, 209 | 1, 0 | fitted again |
| cine, 2 s | 20 `show`, 440 | 20, 4 180 | 20, 0 | 20 slices at 10 a second |
| lossless | 1 `exact`, 16 | 2, 420 | 2, 0 | "AV1 view · fetching lossless…", then "✓ Lossless" |
| leave 10 s and return | — | 1 (the repaint), — | 1, 0 | the same slice at once; then a step, 1 / 1 |

A visit's whole exchange (round 1, *measured*): the page sent 102 messages, 12 506 bytes, of which `connect` (the
view's metadata, 828) and `exactOnView` (the exact series' 56 digests, 1 105); the app sent 115 events, 23 420 bytes,
100 of them `shown`. No frame byte crosses: the frames cross the network once, to the Rust (56 of 56 decoded, each
once, in every visit, the change's included; the bytes of a frame cut by a session's end are not counted). The fill
took 2.1–2.3 s on the emulator, the first picture 1.1 s after the page's connect (*behaviour*, not a phone's times).

**On demand** (`?preset=on-demand`): every count of messages holds; a slice is painted once it lands if still under
the hand, so a scroll of 24 shows paints 1 frame (the last) and a step 1 or 2; every gesture settles on its slice
painted, lossless included.

**What loads** (*measured*, the app's file server's log). The page asked 21 files: `index.html`, 16 of the release's
modules (and the driver), its two metadata files and its transport file. Of `client/transport/`, `client/decode/` and
`client/paint/` only `decode/depth-cut.js` and the stand-in `decode/wasm-glue.js`; `paint/voi.js` and
`paint/reference.js`, kept in the tree, were never asked. `client/view/controller.js` (544 lines) and `store.js` load
for the four names `viewer.js` takes from the controller. The release's `index.html` preloads 11 files the page never runs, refused
(404): `transport/consumer.js`, `downloader.js`, `ts/dist/session.js`, `decode/decoder.js`, five AV1 decode modules,
`paint/paint-worker.js` and the WASM manifest. The page's change: one line of style (`index.diff`).

**The network change** (Android, *measured*; the prediction refuted). Wi-Fi went off 1.4–2.1 s into the fill (the
route to the host moved from `wlan0` to `eth0`, the emulator's mobile network). In every round the view's session then
stayed silent until quinn's idle timeout ended it, **30.0 s** later (the longest wait between frames 29 998–30 033 ms);
`whole.rs` dialled again at once over the new network and the fill ended whole at 32.3–32.6 s, nothing failed, the
reader's slice painted throughout from what had landed. The session did not move by itself. *Action*: UNDER-PAGE-WHOLE-FIX
(appended to the work queue): the app passes the system's news of a new default network to the Rust, which dials again
at once.

**What still crosses, and B's price** (*from the code*, the release's `viewer.js` read control by control; the
exercised ones *measured* above):

| control of the release's viewer | in B | exercised |
| --- | --- | --- |
| slider; keys ←/→/↑/↓, PageUp/PageDown, Home/End; wheel; one-finger scroll | one `show` a slice | slider, ArrowDown, scroll |
| finger button (slices / window); one-finger window drag; a mouse's drag (window, or pan with shift or a second button) | one `display` a move, the page holding the window from the last `shown` | finger drag |
| two-finger pinch and pan; keys `+`, `=`, `-`, ctrl-wheel | one `display` a finger's move | pinch, pan |
| keys `r`, `h`, `v`, `i` (rotate, flip, invert); `0` and Escape (reset) | one `display` | reset |
| cine button; space | one `show` a frame, on the page's clock | cine |
| lossless button; `l` | one `exact`; the label follows the `shown` events | lossless |
| status line and quality label (tap unfolds); slice number; mark | the page's own, from `progress` and `shown` | read at each mark |
| full screen button, `f` | the page's own (Fullscreen API in the web view) | no |
| series list link (`?series=`) | the page's own navigation | no (one series) |
| telemetry: report button, sending box, ask Send / Don't send, `?telemetry=1` panel | **not carried**: the app's view keeps no telemetry (`telemetry` is refused), so the panel shows the refusal and a report has no counts | no |
| strip (`?strip=1`) | **not carried**: the view has no `strip()` | no |
| overlay (`?overlay=1`) | partly: route `app` and wire bytes, no decode time | no |
| renderer in the status line | "the app's", not the painter's name | read |

**Added** (lines, *counted*): Rust `whole.rs` 454 and 109 in `lib.rs`/`android.rs` (shared by both systems); Kotlin
`WholeActivity.kt` 204; Swift `Whole.swift` 187; the page's side `view.js` 166 and `wasm-glue.js` 2; the lab's `drive.js`,
`site.sh`, `verdict.py`, `page-check.mjs` and the two `whole.sh`.

**For the owner, in plain words.** The phone app can keep the viewer's own page for every button and gesture and do
everything else itself: fetch the frames, decode them and draw them under the page. On an Android emulator and two iPhone
simulators the release's viewer worked that way unchanged but one line of style: every step, scroll, contrast drag, zoom,
pan, cine and the lossless button did what it does in the browser, each costing a message of about 20 to 200 bytes
each way and never a frame. What the page loses is its telemetry panel and the strip, which would have to be rebuilt on
the app's side. One real problem showed: when Wi-Fi went off in the middle of loading, the app's connection sat silent
for 30 seconds before it gave up and reconnected; a fix is queued so the app reconnects as soon as the phone says the
network changed. These are emulators and simulators, so nothing here says how fast it feels on a phone.

## The network change, the fix (2026-12-25)

**Decision.** Does ending the view's sessions at the system's news of a new default network, and dialling again at
once, remove the 30 s wait the counted run measured (§Results, *The network change*)? Yes: the app's view keeps it, and
the reader's wait at a network change is a dial, not an idle timeout. No: quinn's `Endpoint::rebind` at the same news
is tried next (`native-migration.md` §4 derives it ties a redial at best and costs a round trip more).

**The way** (`whole.rs`, `WholeActivity.kt`, `Whole.swift`). The app hears the default network change (Android:
`ConnectivityManager.registerDefaultNetworkCallback`'s `onAvailable` for a network other than the first; iOS:
`NWPathMonitor`'s first available interface other than the last) and sends the app's view `{"kind": "network"}`
through the call that carries the page's messages. The view closes its open sessions; its loop dials again at once
whatever is owed: the fill's missing frames, the on-demand slices asked and not landed, and now the lossless frames
asked and not landed (before, those waited for the next lossless ask, which the page does not repeat). The `retry`
flag goes: a slice asked and not landed is what says to dial.

**Protocol** (pre-registered here, before the first counted run; CI `under-page-whole-fix.yml` on this branch, the same
jobs, fixtures and visits as §Protocol). Check 8 tightened: the longest wait between frames from 2 s before Wi-Fi goes
off to the fill's end **under 5 s** on the emulator (behaviour, not a phone's time), the fill whole, nothing failed;
3 rounds. Mutant in round 1, `unwired`: the `change` visit with the callback not registered; *killed* when its longest
wait is 5 s or more. **Prediction** (*theory*): the wait falls from 30 s to the dial over `eth0` plus the fill's own
pace, under 2 s on the runner's loopback; `unwired` brings the 30 s back. Refuted if the wait stays 5 s or more, a
frame fails, or the fill does not end. iOS: the simulator shares the Mac's network, which the job cannot change, so
the iOS half is built and run through its visits but its network change is not exercised. Checked before the run: the
counted run's three `change` rows at `de4753718` fail the tightened check 8 (waits 29 998–30 033 ms) and would kill
`unwired`.

**Results** (*measured*, behaviour only), CI 51840469224 at `2d284cedd`, 3 rounds; protocol pushed at `3fd6ed061`, before
it. Rows: [`under-page-whole/android-fix-run-51840469224-2d284cedd/`](under-page-whole/android-fix-run-51840469224-2d284cedd/)
and [`under-page-whole/ios-fix-run-51840469224-2d284cedd/`](under-page-whole/ios-fix-run-51840469224-2d284cedd/).
Fixtures and their limits as §Results: the same series, emulator, simulators and loopback servers, no real network's
loss or delay; the times are a runner's, between visits interleaved on it, never a phone's.

| Android visit | Wi-Fi off at | view ended by the news | longest wait between frames | fill whole at | failed |
| --- | --- | --- | --- | --- | --- |
| `change`, round 1 | 1.75 s | 2.06 s, dialled again 3 ms later | **224 ms** | 2.50 s | none |
| `change`, round 2 | 1.89 s | 2.15 s, 2 ms | **178 ms** | 2.38 s | none |
| `change`, round 3 | 1.70 s | 1.98 s, 2 ms | **459 ms** | 2.70 s | none |
| `unwired` (mutant), round 1 | 1.83 s | — (the idle timeout at 31.9 s) | 30 005 ms | 32.07 s | none: **killed** |

(The two clocks are the device's and the app's view's start, so "ended by the news" is ±a few ms.) The default network
went from `wlan0` to `eth0` (the emulator's mobile network) in every round, as in the counted run. Wi-Fi back on after
*before* sent the news again; the fill was whole, nothing was owed, nothing was dialled. **The prediction held**: the 30 s
wait is gone (30.0 s in every counted round at `de4753718`, under 0.5 s here), the fill ended whole, nothing failed, and the
mutant brings the 30 s back. Every other Android check passed as at `de4753718` (`whole` 3 / 3, `opaque` and `drop`
killed) but one: `on-demand` round 3's *step* counted two `show`s for one ArrowDown. Its step window also holds the page's
`exactOnView`, which the page sends once at its start: the gesture began before the page's own start-up had ended (on
demand `drive.js` starts at once), a race in the driver's settle rule, not in the app's view (the on-demand path asks
and dials as before). iOS: 12 of 12 trial visits passed and the 4 mutants killed on iOS 18.6 and 26.2; the path monitor
built and ran, the simulator's network did not change, so the iOS half of the fix is not exercised.

**Verdict** (scope: one Android 36 emulator, loopback servers, Wi-Fi to the emulator's mobile network in a fill): the
system's news of a new default network, passed to the app's view, removes the idle timeout's 30 s; quinn's `rebind` is
not needed for this. Not shown: a real phone's radio (the time to its news and to a dial over a mobile network), and iOS.

**For the owner, in plain words.** When the phone's network changes in the middle of loading a study, the app now
reconnects as soon as the phone tells it the network changed, instead of sitting silent for 30 seconds. On the Android
emulator the longest pause in the frames fell from 30 seconds to under half a second, the study still loaded whole, and
switching the fix off brought the 30 seconds back. iPhone gets the same fix, but its simulator cannot switch networks, so
it is built, not yet shown working. These are emulator times, not a phone's.

## An ask on an ended session (2026-12-26)

**Decision.** Does a session that dies without the system's news (its server ended, an idle timeout, a path lost with no
new default network) still end the app's view for the visit when an ask or a fill is written into it? At `ba2b8b87c`
every `ask` and `fill` of `serve` returned on its error (*theory*, from the code: `Session::ask` and `fill` are
`write_all` on the control stream, which fails once quinn has the connection lost, while the view's `next()` may still
hand on frames read before it). Yes: the view's loop is fixed again before form B is judged. No: the view dials again.

**The way** (`whole.rs`). A failed `ask` or `fill` drops that session, as its end already does, and leaves the frame in its
set of asked and not landed, so the loop's head dials again. *Corrected* (§A session that fails its first asks): a
fresh session that failed its first asks was dropped but not dialled again until the next ask; it is now a failed dial. The exact series' decoder now lives with its series, not with its session, so dropping a session is one
assignment. No flag; the six early returns go.

**Protocol** (pre-registered here, before the first counted run; CI `under-page-whole-fix-2.yml` on this branch, the same
jobs and fixtures as §Protocol). A visit `ended` on Android, each round, filled (not on demand): once the first frame has
landed the host ends the view's server (SIGTERM, which closes its connections) and starts it again at once on the same
port and certificate, while the page asks the slices the fill has not reached, the last first, one each 50 ms for 2 s
(`drive.js`, `&ended=1`), so an ask meets the ended session while the view still hands on the frames read before the
end. *Passes* when an ask met the ended session (a `view ended: write FoD` note among the view's sessions: otherwise
the visit did not exercise the path and fails), a frame landed after the end, the fill ended whole, nothing failed, the
view did not end, and every check of §Protocol passed. Mutant in round 1, `dead-ask`: the same visit with the view's
`ask` returning on its error again (`lab/viewer-shell/whole/dead-ask.patch`, built and installed after the rounds);
*killed* when the view ended. The `change` visit's check 8 and `unwired` as §The network change, 3 rounds; iOS as there
(built and run through its visits; no `ended` visit). **Prediction** (*theory*): `ended` passes in 3 of 3 with the fill
whole a second or two after the end (the old server's 250 ms drain, the new one's start, a dial); `dead-ask` ends the view.
Refuted if `ended` fails a check, or if no ask meets the ended session (then the visit cannot tell, and the result says
so: the window is the frames read and not yet decoded, at most 8, about 45 ms each on the emulator, *derived* from a 2.5 s fill of 56 frames at `2d284cedd`).

**Results** (*measured*, behaviour only), CI 51870236459 at `88fe143dc`, 3 rounds; protocol pushed at `a9fccb026`, before
it. Rows: [`under-page-whole/android-fix2-run-51870236459-88fe143dc/`](under-page-whole/android-fix2-run-51870236459-88fe143dc/).
Fixtures and their limits as §Results: the same series (56 frames), one Android 36 emulator on a standard Linux runner,
loopback servers; a runner's times, never a phone's.

| Android visit | server ended at | view ended by the server's close | frames landed after the end, before the close was read | dialled again | fill whole at | an ask met the ended session | failed | view ended |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ended`, round 1 | 2.01 s | 2.12 s | 2 | 3.16 s (one refused while the old server stopped) | 4.59 s | **no** | none | no |
| `ended`, round 2 | 2.11 s | 2.20 s | 2 | 3.24 s | 4.90 s | **no** | none | no |
| `ended`, round 3 | 2.09 s | 2.15 s | 1 | 3.20 s | 5.16 s | **no** | none | no |
| `dead-ask` (mutant), round 1 | 1.30 s | 1.35 s | 1 | 2.43 s | 5.24 s | **no** | none | no: **survived** |

**The prediction is refuted by its own clause: no ask met the ended session**, in any round or in the mutant, so the
visit cannot tell the fix from the mutant. The window is narrower than derived: the view read its server's close one or
two frames (50–110 ms) after the end, not eight, and by then the page's asks had reached slices the fill already held
(the server ended 1.2–1.8 s after the first frame landed, by the page's mark and the host's polling over adb, after most of the page's asks). The rest held in every round: the server's
end in a fill cost one redial a second later (the old server's drain, then a dial), the fill ended whole, nothing failed,
the view kept. Two visit faults, not the app's: `ended`'s *step* in rounds 2 and 3 counted 4 and 2 `shown`s for one
show, late answers to the page's 40 asking shows, one each ~0.5 s; and the redialled session closed by its idle timeout
~31 s after the fill, as designed. `change` passed 3 of 3, `unwired` killed (as §The network change); `whole`,
`on-demand` 3 of 3, `opaque` and `drop` killed. iOS ([`ios-fix2-run-51870236459-88fe143dc/`](under-page-whole/ios-fix2-run-51870236459-88fe143dc/)): 12 of 12 trial visits passed and the 4 mutants killed on iOS 18.6 and 26.2, with no `ended` visit.

**Verdict** (scope as above): the fix is shown by reading, not by a run: `serve` has no early return on an `ask` or a
`fill` (each drops its session, and the frame stays asked); a server's end in a fill is survived with the fix. Whether
a write meets a dead session in practice is narrow (*measured*: the view hands on one or two frames after the close); a
black-box visit could only make it likely, never certain, because the view's loop picks between a waiting ask and the
session's end at random (*theory*, `tokio::select!`). Found while reading (*theory*, not run): a dial awaits its
handshake inside the view's loop, so the exact series' dial to an unreachable server holds the view's frames and asks up
to quinn's 30 s handshake timeout; its fix row is queued.

**For the owner, in plain words.** If the server's connection dies while the app is sending it a request, the app used
to give up on the study for good; now it reconnects and asks again. That is fixed in the code, and the test run shows
the study still loads whole when the server goes away and comes back mid-load. But the test could not catch the exact
moment the bug needs (it is a fraction of a second wide), so the run does not prove the fix: a version with the bug put
back passed too. A second, related problem was spotted in the code and is queued: while the app connects for the
lossless copy, the normal picture can stall up to 30 seconds if that server is unreachable.

## A dial that cannot end (2026-12-26)

**Decision.** Does a dial to a server that does not answer hold the app's view? At `e94159f0c` `serve` awaited each
`dial_bounded` at its loop's head (*theory*, from the code: no idle timeout is set in `client/native/src/transport.rs`, so
quinn's default 30 s bounds the handshake), so the exact series' dial to a stopped server held the view's frames, asks
and network news up to 30 s. Yes: the loop never awaits a dial. No: nothing changes.

**The way** (`whole.rs`). Each dial runs as its own task (`dial_aside`), and the session comes back through the loop's
`select!` as one more branch; the first asks are written there, as before. A failed view dial still pauses 1 s, now inside
its task (since §A session that fails its first asks: before the next dial). A network change aborts the dials in flight, so they start again on the new network. Removes the wait; no
timeout and no flag added.

**Protocol** (pre-registered here, before the first counted run; CI `under-page-whole-dial-aside.yml` on this branch, the
Android job and fixtures of §Protocol, no iOS job). A visit `exact-down` each round, on demand (`&preset=on-demand&exactdown=1`):
before the lossless press the page marks `exactdown` and waits 3 s; the host ends the exact series' server (SIGTERM, not
started again until the next visit); the page presses *Lossless* and then steps 5 times (`after-1` to `after-5`), each
timed from its key to its settle (`drive.js`'s `quiet`), then waits up to 60 s for the lossless frame's failure.
*Passes* when each step was shown and settled within `STEP_HELD_MS` (5 s), exactly one frame failed and it is the lossless
one, and every check of §Protocol passed but the lossless quality (its frame cannot come). Mutant in round 1,
`dial-awaited`: the exact dial awaited in the loop again (`lab/viewer-shell/whole/dial-awaited.patch`); *killed* when a
step took 5 s or more. The other visits and mutants as §An ask on an ended session, 3 rounds. **Prediction** (*theory*):
`exact-down` passes 3 of 3, its steps as fast as `on-demand`'s, the lossless frame failed about 30 s after the press;
`dial-awaited` holds `after-1` until the dial fails, about 30 s (`quiet` gives up at 30 s, so 5 s or more either way).
Refuted if `exact-down` fails a check, or if the mutant survives (then the dial ended fast, by an ICMP answer or a refusal
the emulator's network passes on, and the visit cannot tell; the result says so).

**Results** (*measured*, behaviour only), CI 51886361273 at `bacb00c37`, 3 rounds; protocol pushed at `0b1cbc68d`, before
it. Rows: [`under-page-whole/android-dialaside-run-51886361273-bacb00c37/`](under-page-whole/android-dialaside-run-51886361273-bacb00c37/).
Fixtures and their limits as §Results: the same series (56 frames), one Android 36 emulator on a standard Linux runner,
loopback servers; a runner's times, never a phone's.

| Android visit | steps after the press, key to settle | longest | lossless frame failed, after the exact server's end | anything else failed |
| --- | --- | --- | --- | --- |
| `exact-down`, round 1 | 1.01, 1.01, 1.11, 1.01, 1.01 s | 1.11 s | `handshake: timed out`, 32.8 s | no |
| `exact-down`, round 2 | 1.01, 1.00, 1.01, 1.01, 1.21 s | 1.21 s | the same, 32.8 s | no |
| `exact-down`, round 3 | 1.01, 1.11, 1.11, 1.10, 1.11 s | 1.11 s | the same, 32.8 s | no |
| `dial-awaited` (mutant), round 1 | 1.01, 1.01, 1.01, **27.07**, 1.11 s | 27.07 s: **killed** | the same, 33.0 s | no |

The failure times are corrected here (2026-12-26): first quoted from the connect (82.5, 87.5, 87.4, 87.0 s), while the
prediction is from the press. *Derived*: the host ends the server just after the page's `exactdown` mark and the page
presses 3 s after it, so the failure came about 29.8 s after the press, as predicted.

**The prediction holds in part** (corrected 2026-12-26; first written "the prediction holds"): with the dial beside the
loop, every step after the press settled in about 1 s, as on demand does, while the exact series' dial waited out quinn's
handshake timeout (about 30 s) and then failed the one lossless frame. Refuted: the mutant held `after-4`, not
`after-1`. A step waits on the loop only when it asks a slice the view does not yet hold, and the steps after the press
started from wherever cine stopped, so they landed on held slices about as often as not (*derived* from the rows' landed
frames: round 1 of `exact-down` landed none while the dial was in flight, so it passed without exercising the path; a
rerun of the mutant, CI 51936652419, survived with all its steps held). Retested under §Steps into slices not held. The other visits as at `e94159f0c`: `whole`, `on-demand` and `change` 3 of 3 (no
dial was in flight at the change, so its abort is not exercised), `opaque` and `drop` killed. Two did not exercise their path, and neither is
this change's: `unwired` **survived** because Wi-Fi went off 130 ms before its fill ended (4 frames after it, the longest
gap 79 ms; no dial in it but the first); `ended` failed 3 of 3 and `dead-ask` survived as §An ask on an ended session
(no ask met the ended session), and in round 1 and in `dead-ask` the view never heard the server's close, its fill whole
at 33 s on the idle timeout, the case the queued restart-unheard row studies.

**Verdict** (scope as above, withdrawn 2026-12-26 until §Steps into slices not held: the visit told the fix from its
mutant by chance): a dial no longer holds the view; a server that does not answer costs only the frame asked of it. *Not shown*: the view's own dial when the view's server does not answer (the view then has nothing else to hold);
iOS (no run, the same `whole.rs`).

**For the owner, in plain words.** When the app reached for the lossless copy and its server did not answer, the
ordinary picture froze too, for up to half a minute, because the app waited for that one connection before doing
anything else. Now the app connects in the background: in the test, with the lossless server switched off, every
slice step still showed in about a second, and only the lossless request failed, once, after half a minute. A copy of
the app with the old behaviour put back froze a step for 27 seconds, so the test does tell the two apart.

### Steps into slices not held (2026-12-26)

**Why.** The visit above passes whether or not a step asked anything of the view while the exact dial was in flight
(§A dial that cannot end, *The prediction holds in part*). In every `exact-down` and `dial-awaited` visit of CI
51886361273 and 51936652419 slices 26 to 36 (0-based) never landed before the press: the scroll ends at 25 and the jump
goes to 37 (*measured*, the rows' `landed`).

**Protocol** (pre-registered here, before the counted run; the fixtures, job and other visits of §A dial that cannot end).
Two changes. *The page* (`drive.js`): before its `exactdown` mark, the `exact-down` visit jumps back to the slice its
scroll ended on (step `unreached`, a slice already held), so the five steps after the press ask slices no gesture
reached. *The verdict* (`verdict.py`): `exact-down` also needs at least one view frame landed between the exact server's
end and the exact dial's failure (`landedDuringDial`, from `landed` and `sessions`); the mutant is *killed* when a step
took 5 s or more or when none landed. *The order* (`android/whole.sh`): `dial-awaited` runs every round, right after that
round's `exact-down`, from its own build, so fix and mutant interleave; 3 rounds each. **Prediction** (*theory*): every
`exact-down` round lands 5 frames during the dial (the steps' slices) and passes; every `dial-awaited` round holds
`after-1` (its slice is not held) until the dial fails and lands none: killed 3 of 3. Refuted if an `exact-down` round
lands none (the jump did not reach unheld slices) or fails another check, or if a mutant survives. *The check's own
mutant* (by reading the counted run's rows and the earlier ones, no CI): with `landedDuringDial` dropped from `ok`, the
verdict passes CI 51886361273's round 1, where nothing landed; with it, that round fails.

**Results** (*measured*, behaviour only), CI 51941100638 at `e250c7723`, 3 rounds, fix and mutant interleaved each round;
protocol pushed at `5983378bf`, before it. Rows: [`under-page-whole/android-dialaside-fix2-run-51941100638-e250c7723/`](under-page-whole/android-dialaside-fix2-run-51941100638-e250c7723/).
Fixtures and their limits as §A dial that cannot end: 56 frames, one Android 36 emulator on a standard Linux runner,
loopback servers; a runner's times, never a phone's.

| Android visit | steps after the press (slices 26–30, 0-based, as §Why), key to settle | view frames landed during the dial | lossless frame failed, after the exact server's end | verdict |
| --- | --- | --- | --- | --- |
| `exact-down`, round 1 | 1.11, 1.01, 1.01, 1.00, 1.01 s | 5 (26–30) | `handshake: timed out`, 32.9 s | passed |
| `dial-awaited`, round 1 | **30.10**, 1.01, 1.01, 1.00, 0.92 s | 0 | the same, 32.9 s | **killed** |
| `exact-down`, round 2 | 1.01, 1.01, 1.01, 0.91, 1.00 s | 5 (26–30) | the same, 32.8 s | passed |
| `dial-awaited`, round 2 | **30.08**, 1.01, 1.01, 0.91, 1.00 s | 0 | the same, 32.9 s | **killed** |
| `exact-down`, round 3 | 1.01, 0.91, 1.01, 1.00, 1.01 s | 5 (26–30) | the same, 32.9 s | passed |
| `dial-awaited`, round 3 | **30.09**, 1.02, 1.01, 1.01, 1.01 s | 0 | the same, 32.9 s | **killed** |

**The prediction holds**, each part: every `exact-down` round landed the five steps' slices while the exact dial was in
flight and passed; every mutant held `after-1` about 30 s, landed nothing in that time, and was killed by both checks.
In each visit only the lossless frame failed. *The check's own mutant* (`check-mutant.txt` in the rows): with
`landedDuringDial` in `ok`, CI 51886361273's round 1 of `exact-down` fails (nothing landed); with it dropped, that round
passes and the rerun's mutant of CI 51936652419 would survive. The other visits as before and not this change's:
`whole`, `on-demand`, `change` passed 3 of 3; `opaque`, `drop` and this time `unwired` killed; `ended` failed 3 of 3 and
`dead-ask` survived, as §An ask on an ended session.

**Verdict** (scope as above; it replaces the withdrawn one): a dial to a server that does not answer no longer holds
the view's loop: steps that ask the view for new slices are served in about 1 s while it waits, and the visit now tells
the fix from the dial awaited in the loop every time (3 of 3). *Not shown*: iOS (no run, the same `whole.rs`); the
view's own dial against an unanswering server.

**For the owner, in plain words.** The earlier test of this fix could pass without testing anything: after the
lossless press it stepped onto slices the app already had, which need no connection at all. Now the test first goes
back to a part of the series no earlier gesture had loaded, so each step after the press has to fetch a new slice
while the lossless connection is stuck. With the fix, all five new slices arrived in about a second each, three runs
out of three; with the old behaviour put back, the first step froze for 30 seconds and nothing arrived, three runs out
of three. The test now tells the two apart every time, not by luck.

## A session that fails its first asks (2026-12-26)

**Decision.** Does a session that dials and then fails its first `fill` or asks leave the view's frames owed? At
`313cd92b1` that failure only noted the end (*theory*, from the code): the loop's head dialled again at once, with no
pause, so a server that accepts and closes is dialled in a loop; and the exact series' frames asked of it were kept
and asked again, where a failed dial fails them. Yes: the two are one failure. No: nothing changes.

*Corrected 2026-12-26* (§A server that accepts and closes): the 1 s wait below covers a close that arrives **before**
the first write only. A close after it, the common case (the first writes land in quinn's send buffer), still left
the wait at zero, so such a server was still dialled in a loop, view and exact series both; that section's fix closes it.

**The way** (`whole.rs`). Each dial branch of the `select!` opens its session in one step, the dial and its first asks;
its one `Err` arm is the failed dial's: the view notes `view dial failed`, and its next dial waits 1 s (`dial_aside` now
waits before it dials, not after it fails; a network change dials at once); the exact series fails the frames asked.
The second `match` of each branch goes. *Checked by reading*, not by a test: a session closed before its first write
cannot be staged in `lab/app-painter` (the native core's test servers are its own `cfg(test)` helpers, and a write after
the peer's close is accepted into quinn's send buffer until the close arrives, a race), and no visit reaches the window
between the handshake and the first write.

**Protocol** (pre-registered here, before the first counted run). The run is §A dial that cannot end's, as written: CI
`under-page-whole-fix-3.yml` on this branch, a copy of `under-page-whole-dial-aside.yml` with only its name, branch and
artifact changed; the same visits, mutants and fixtures, 3 rounds; `dial-awaited.patch` gets the view's new dial line as
context. **Prediction** (*theory*): each visit's verdict as at `bacb00c37` (`whole`, `on-demand`, `change`, `exact-down`
3 of 3; `opaque`, `drop`, `dial-awaited` killed; `ended`, `dead-ask` and `unwired` not exercising their paths as there).
Refuted if a visit that passed there fails, or a mutant killed there survives.

**Results** (*measured*, behaviour only), CI 51931034432 at `1ef30245d` (the code `9049a1025`'s), 3 rounds; protocol
pushed at `9049a1025`, before it. Rows: [`under-page-whole/android-fix3-run-51931034432-1ef30245d/`](under-page-whole/android-fix3-run-51931034432-1ef30245d/).
Fixtures and their limits as §Results: the same series (56 frames), one Android 36 emulator on a standard Linux runner,
loopback servers; a runner's times, never a phone's.

| Android visit | at `bacb00c37` | here |
| --- | --- | --- |
| `whole`, `on-demand`, `exact-down` | 3 of 3 | 3 of 3; `exact-down`'s steps 1.00–1.21 s, the lossless frame alone failed (`handshake: timed out`) |
| `change` | 3 of 3 | 2 of 3: round 2's fill ended at 2.57 s, 0.55 s **before** Wi-Fi went off (`inFill` false), so nothing was owed and nothing dialled: the visit did not exercise its path |
| `ended` | failed 3 of 3, no ask met the ended session | the same; rounds 2 and 3: `view dial failed` (the restarting server refused) and `view dialled` 1.00 s and 1.01 s later, the fill whole at 4.4 s and 4.2 s; round 1 the close unheard, fill whole at 33 s on the idle timeout |
| `opaque`, `drop`, `dial-awaited` (mutants) | killed | killed (`dial-awaited`'s second step 29.6 s) |
| `unwired` (mutant) | survived, Wi-Fi off after its fill | killed |
| `dead-ask` (mutant) | survived, no ask met the ended session | the same |

**The prediction holds** but for one round that did not reach its path: no visit that passed at `bacb00c37` failed on
what it checks, no mutant killed there survived; `change` round 2 is the timing `unwired` met there (the fill ended
before the network change). The fix's own path, a session failing its first asks, was reached by no visit; the wait
it moved (a failed view dial, then 1 s, then the next dial) is seen in `ended` rounds 2 and 3, as long as before.

**Verdict** (scope as above): by reading, a session that fails its first `fill` or asks is a failed dial: the view dials
again after 1 s, the exact series fails the frames asked of it; the rerun shows nothing else changed. *Not shown*: that
path by a run or a test; iOS (no run, the same `whole.rs`).

**For the owner, in plain words.** If the app connected to a server and the very first request on that connection
failed, the app used to forget that connection without trying again until the reader did something, so a filling
series could stop. Now that case counts as a failed connection: the app waits a second and connects again, and a
lossless request on it fails the way it would if the connection had not come up at all. No test could stage that
moment, so the change is checked by reading the code; the whole emulator run was repeated to show nothing else moved,
and the one round that differs is a timing of the test (the series had finished before the network was switched).

## The fixes joined (2026-12-26)

**Decision.** The view's fixes were each measured without the others: dials beside the view's loop with steps into
slices not held (PR 953 at `4c51f7292`), a session that fails its first asks a failed dial (PR 981 at `797112c8f`), and
the restarted server's reset with a 1 s keep-alive ([`server-restart.md`](../../transport/evidence/server-restart.md),
PR 956 at `23b6ad798`). Joined on `claude/under-page-whole-together` (from PR 947's tip, `--no-ff`, in that order; the
conflicts in `whole.sh`, `verdict.py` and the docs resolved to both sides' meaning, each named in its merge), does each
visit still end as its own page says? *Yes:* one draft PR replaces the three. *No:* the visit that moved is named with
its cause and gets its fix row; nothing is tuned here.

**Protocol** (pre-registered here, before the first counted run). CI `under-page-whole-together.yml` on this branch, a
copy of `under-page-whole-restart-unheard.yml` with one matrix of two sets, each on its own Android 36 emulator on a
standard Linux runner, loopback servers, `dbts_a1`'s 56-frame AV1 view, 3 rounds; a runner's times, never a phone's.
`visits`: `whole.sh`'s default set, as `under-page-whole-fix-3.yml` (`whole`, `on-demand`, `change`, `ended`,
`exact-down`, `dial-awaited` each round; `opaque`, `drop`, `unwired` in round 1; `dead-ask` after). `restart`:
`VISITS="killed-gap restarted-gap unkeyed-killed"`, seeded as there, every visit on its own fresh server; the keyed fix's
mutant `unkeyed-killed` is added back from the first restart run, its keyed control the other two. The keep-alive's
mutant (its line removed, the native client's quiet test) is rerun on Linux loopback, interleaved, as its review did.

**Prediction** (*theory*), each visit against its own branch's last run: `whole`, `on-demand`, `change`, `exact-down`
3 of 3 (`exact-down` landing view frames during the exact dial, which now meets PR 953's stronger check on this tree);
`opaque`, `drop`, `dial-awaited` killed (`dial-awaited` holding a step about 30 s); `killed-gap`, `restarted-gap` 3 of 3,
each session ended within 1 s of the new server's start and the fill whole within 5 s; `unkeyed-killed` held about
30 s in 3 of 3 (the keep-alive's pings reach a server that drops them as `invalid CID` and sends no reset); the
keep-alive's mutant fails its test 3 of 3 and the fix passes 3 of 3. `unwired` is killed or survives by when Wi-Fi goes
off, as before. *What the keep-alive may move:* `ended` and `dead-ask` still meet no ask on the ended session (the
keep-alive adds no ask), so `ended` fails by its own clause and `dead-ask` survives, as on PR 947's branch; but a round
of `ended` whose close is lost (fix-3's round 1, fill whole at 33 s on the idle timeout) now ends within about 1 s of
the restarted server by its reset, so `ended`'s fill is predicted whole within 5 s of the end in 3 of 3; and the
redialled session no longer closes by its idle timeout ~31 s after the fill. *Refuted* if a visit that passed on its
branch fails what it checks, a mutant killed there survives, or `ended` holds 25 s or more.

**Results** (*measured*, behaviour only), CI 51954748487 at `0d756a8e2`, 3 rounds. The protocol above is in that commit,
pushed with the workflow that started the run (commit 13:31:09 UTC, run created 13:31:13): one push, not an earlier
one. Rows: [`together-run-51954748487-0d756a8e2/`](under-page-whole/together-run-51954748487-0d756a8e2/) (`visits/`,
`restart/`). Fixtures and their limits as §Protocol: one Android 36 emulator per set on a standard Linux runner,
loopback servers, the 56-frame view; a runner's times, never a phone's.

| visit | on its own branch | joined |
| --- | --- | --- |
| `whole`, `on-demand`, `change` | 3 of 3 (fix-3: `change` 2 of 3, its fill ended before Wi-Fi went off) | 3 of 3; `change` redialled 2–4 ms after the news in rounds 2 and 3, 1.0 s in round 1, as once in each of PR 953's runs |
| `exact-down` | 3 of 3 | 3 of 3: steps 0.90–1.01 s, frames 26–30 landed during the dial, the lossless frame alone failed 32.7–33.0 s after the end |
| `dial-awaited` (mutant) | killed | killed 3 of 3: `after-1` held 30.07–30.09 s, nothing landed |
| `opaque`, `drop` (mutants) | killed | killed |
| `unwired` (mutant) | killed or survived by timing | survived: Wi-Fi off inside the fill, the longest gap 270 ms (fix-3 review m3) |
| `ended` | failed 3 of 3, no ask met the ended session; round 1's close unheard, fill whole at 33 s | the same verdict; every close heard 22–138 ms after the end, `view dial failed` (refused) then `view dialled` 1.0 s later, fill whole 1.88–2.04 s after the end; no idle close after the fill |
| `dead-ask` (mutant) | survived | survived, as `ended` |
| `killed-gap`, `restarted-gap` | 6 of 6 by `restart` | 6 of 6 by `restart`: ended 9–738 ms after the new server's start (reset) or before it (close heard, 2 of 3 `restarted-gap`), fill whole 0.5–2.6 s after it; `restarted-gap` round 1's close lost and reset 0.74 s after the new server |
| `unkeyed-killed` (mutant) | held 3 of 3 (first restart run, no keep-alive) | held 3 of 3, 30.7–30.8 s, `timed out`; 113 `invalid CID` lines, no reset |
| keep-alive's mutant (Linux loopback, this container) | fails 3 of 3 | fails 3 of 3, the fix passes 3 of 3, interleaved ([`keep-alive-mutant-local.txt`](under-page-whole/together/keep-alive-mutant-local.txt)) |

`killed-gap` round 2 fails `before.step` (3 `shown` for one show): the late answers to the page's asking shows that
`&ended=1` drives, named in §An ask on an ended session, and seen on PR 956's own runs in 4 of its 21 gap rounds and 8 of the first run's 12; the
restart arms are judged by `restart` there and here. The joined workflow's exit is non-zero by those clauses, as each
branch's was.

**The prediction holds**, each part: no visit that passed on its branch failed what it checks, no mutant killed there
survived, `ended` held under 25 s. What the keep-alive moved: no `ended` close was lost this time, so the 33 s round is
not repeated by chance rather than shown fixed here (the reset after a lost close is shown in `restarted-gap` round 1);
and the redialled view session no longer closes by its idle timeout after the fill (every `ended` and `whole` visit).

**Verdict** (scope as above): joined, each fix does what its own page says, and no visit moved but by the keep-alive's
named effects. *Not shown*: iOS (no run); a phone; the 15 s keep-alive of PR 932 (this tree keeps 956's 1 s: the
release will meet both, the interval is the owner's). PR 961 (the phone kit) is not joined: it conflicts in the
painter's code (`lab/app-painter/src/android.rs`, `lib.rs`, `Painter.kt`: each side adds its JNI entry points, `App`
gains `whole` here and `checking` there, `open` and `draw` change on both), so joining it takes one painter API for
both, a rebuild of its kit and its rehearsal again.

**For the owner, in plain words.** The three fixes to the app's view of the study, each tested alone, now sit on one
branch and were tested together on the emulator. Every check came out as it did alone: steps keep working while the
lossless server is down, a restarted server is noticed within about a second, and each deliberately broken copy is
still caught. The one-second ping changes one thing you will see in logs: the connection no longer closes itself 30
seconds after the study has loaded. Its price (about 73 bytes a second while a view is open) and whether to use 1 s or
another PR's 15 s is your choice.

## A server that accepts and closes (2026-12-26)

**Decision.** Is a server that accepts each session and then closes it dialled at handshake rate? At `797112c8f`
(*theory*, from the code) yes: a session whose first writes succeed set the view's wait to zero, and its end sent the
loop's head to dial again at once while frames were owed; the exact series' dial never waited. The product's server is
such a server for a series it cannot find (`server/src/transport/server.rs`, a refusal after the accept; a raw QUIC
session under `--root` names none). Yes: the wait is reset by what proves the server serves. No: nothing changes.

**The way** (`whole.rs`). Every dial, view and exact series, sets its next dial's wait to 1 s (`REDIAL_WAIT`); a frame
landed on that session, or a network change, sets it back to zero. A session that ends having landed nothing then waits
as a failed dial does; one that landed frames, or a network change, dials at once as before. So a lossless press after an exact dial
that failed, or after an exact session that landed nothing, now waits 1 s before its dial (before: at once). The `Ok`/`Err` pair of
waits goes: one assignment per dial, no new state but the exact series' wait.

**Protocol** (pre-registered here, before the first counted run). CI `under-page-whole-accept-close.yml` on
`claude/under-page-whole-accept-close`, a copy of `under-page-whole-fix-3.yml` with only its name, branch and artifact
changed; §A dial that cannot end's visits, mutants and fixtures, 3 rounds, plus one visit a round, `refused`: the view's
server restarted as `--root` over an empty folder (every raw session accepted, then closed with a bad series name), the
app started, the page marking `refused` 12 s after it loads, the view's server restored after. Its check
(`verdict.py`): the `view dialled` notes within the first 10 s of `serve`, at least 1 and **at most 11**, no frame
landed, the window covered. Its mutant `wait-on-writes` (`wait-on-writes.patch`, the wait zeroed again when the first
writes succeed), round 1: killed when the window is covered and it dialled more than 11 times. **Prediction**
(*theory*): `refused` 3 of 3 with about 10 dials (one at 0, then one each 1 s and a handshake); the mutant killed with
hundreds; every other visit's verdict as at `1ef30245d`. Refuted if `refused` dials more than 11 times, the mutant
survives, or a visit that passed there fails on what it checks. The notes say which path each dial took: `view ended`
(the close after the first writes, this fix's path) or `view dial failed` (the close before them, §A session that
fails its first asks'); a mutant that survives with only the latter did not reach the path.

**Results** (*measured*, behaviour only), CI 51957149569 at `2fd45af2b` (the code `0d3521e92`'s), 3 rounds; protocol
pushed at `0d3521e92`, before it. Rows: [`under-page-whole/android-accept-close-run-51957149569-2fd45af2b/`](under-page-whole/android-accept-close-run-51957149569-2fd45af2b/).
Fixtures and their limits as §Results: the same series (56 frames), one Android 36 emulator on a standard Linux runner,
loopback servers; a runner's times, never a phone's. The run's job ended failed on the verdict's exit, as every run before
(`ended`, `dead-ask` below).

| Android visit | at `1ef30245d` | here |
| --- | --- | --- |
| `refused` (new) | — | 3 of 3: 10 dials in 10 s each round, about 1.005 s apart (first at 5–21 ms), all `view ended` (closed after the first writes), none `view dial failed`, no frame landed |
| `wait-on-writes` (mutant, new) | — | killed: 2 037 dials in 10 s, 2.5–95 ms apart (median 4.6), all `view ended` |
| `whole`, `on-demand`, `exact-down` | 3 of 3 | 3 of 3 |
| `change` | 2 of 3 | 3 of 3 (Wi-Fi off inside each fill) |
| `ended` | failed 3 of 3, no ask met the ended session | the same; round 3 the close unheard, fill whole at 32 s on the idle timeout |
| `opaque`, `drop`, `dial-awaited` (mutants) | killed | killed |
| `unwired` (mutant) | killed | survived, Wi-Fi off inside the fill (1.52 s, fill whole at 2.21 s, longest gap 0.34 s): as at the review's rerun, its kill is by chance |
| `dead-ask` (mutant) | survived | the same |

**The prediction holds.** Every close was heard after the first writes, so each dial took this fix's path and none the
older one's; the fix dials once a second, the mutant at handshake rate, two hundred times as often. No visit that passed
at `1ef30245d` failed; `unwired`'s survival is the timing the review found (m3), not this code's (it sends no network news).

**Verdict** (scope as above): a server that accepts each session and closes it is dialled once a second, not in a spin,
by the view; the exact series takes the same wait by the same code, *by reading*, no visit refusing its series. *Not
shown*: iOS (no run, the same `whole.rs`); the 1 s on a phone.

**For the owner, in plain words.** When our server cannot find the series a reader asked for, it accepts the connection
and hangs up. The app used to call straight back, a couple of hundred times a second, for as long as it was waiting on
pictures: a waste of battery and of the server's time. Now it waits a second before calling again unless the last
connection actually delivered something. On the emulator, against such a server, the app called 10 times in 10 seconds;
the old behaviour, put back on purpose, called over 2 000 times. Nothing else in the emulator check changed.


## The fixes joined, with the accept-and-close wait (2026-12-26)

**Decision.** PR 995 (§A server that accepts and closes, at `bc057cb25`) was built beside §The fixes joined (PR 996 at
`ab233ea20`) and conflicts with it. Merged `--no-ff` into `claude/under-page-whole-together` at `582fcd6ed` (conflicts in
`whole.rs`, `whole.sh`, `verdict.py` and three documents, each named in the merge), does each visit still end as its own
section says, `refused` included? *Yes:* PR 996 holds all four fixes. *No:* the visit that moved is named with its cause
and gets its fix row.

**Protocol** (pre-registered here, before the first counted run). CI `under-page-whole-together.yml`, this branch's
workflow unchanged but its header's pointer: the two sets of §The fixes joined, each on its own Android 36 emulator on a
standard Linux runner, loopback servers, `dbts_a1`'s 56-frame AV1 view, 3 rounds; a runner's times, never a phone's.
`visits` gains §A server that accepts and closes' `refused` each round (after the `dial-awaited` pair) and its mutant
`wait-on-writes` once (after `dead-ask`); `restart` is unchanged. A run started by the merge's own push (CI 51971089180,
before this page) was cancelled within a minute, its rows never read: it is not counted.

**Prediction** (*theory*). `refused` 3 of 3, about 10 dials in its 10 s (one at 0, then one each 1 s and a handshake),
no frame landed; `wait-on-writes` killed with hundreds. Every other visit as §The fixes joined's run: `whole`,
`on-demand`, `change`, `exact-down` 3 of 3; `opaque`, `drop`, `dial-awaited` killed (`dial-awaited` holding a step
about 30 s); `ended` failed by its own clause and `dead-ask` survived; `unwired` by timing; `killed-gap`, `restarted-gap`
6 of 6 by `restart`; `unkeyed-killed` held about 30 s 3 of 3. *Whether the restart arms take up to 1 s longer*, by
reading `whole.rs`: no. The wait is set at every dial but zeroed when a frame lands, and both arms end the server inside
a fill, after frames have landed, so the first dial after the end goes at once, as in PR 996; a dial in the gap fails
and waits 1 s in both trees; the new server's session lands frames. Only a session that opens and ends before its first
frame waits longer, and these arms make none. So `restart`'s times are predicted within the spread of PR 996's run.
*Refuted* if `refused` dials more than 11 times, a mutant killed there survives, a visit that passed fails what it
checks, or a restart arm's end or fill is later than PR 996's slowest by 1 s or more.

**Results** (*measured*, behaviour only), CI 51971254189 at `ed1efb5d0` (the code `582fcd6ed`'s), 3 rounds; the
protocol was pushed at `45df1fb50`, one push before the run's. Rows:
[`together-2-run-51971254189-ed1efb5d0/`](under-page-whole/together-2-run-51971254189-ed1efb5d0/) (`visits/`,
`restart/`), each equal to its artifact; `verdict.py` rerun on them gives every committed check but the screenshots'
(not committed). Fixtures and their limits as §Protocol: one Android 36 emulator per set on a standard Linux runner,
loopback servers, the 56-frame view; a runner's times, never a phone's.

| visit | §The fixes joined's run | here |
| --- | --- | --- |
| `refused` | — (PR 995's own run: 3 of 3, 10 dials) | 3 of 3: 10 dials in 10 s each round, 1 005–1 013 ms apart (first at 9–22 ms), all `view ended`, none `view dial failed`, no frame landed |
| `wait-on-writes` (mutant) | — (PR 995's: killed, 2 037) | killed: 1 410 dials in 10 s, 5–35 ms apart |
| `whole`, `on-demand`, `change`, `exact-down` | 3 of 3 | 3 of 3; `exact-down` steps 1.01–1.12 s, frames 26–30 landed during the dial |
| `dial-awaited` (mutant) | killed 3 of 3, 30.07–30.09 s | killed 3 of 3, 30.04–30.07 s, nothing landed during the dial |
| `opaque`, `drop` (mutants) | killed | killed |
| `unwired` (mutant) | survived | survived: Wi-Fi off inside the fill, longest gap 1.01 s |
| `ended` | failed 3 of 3 by its own clause; closes heard, fill whole 1.88–2.04 s after the end | the same verdict; closes heard 107 and 186 ms after the end in rounds 1 and 3, round 2's lost and reset 1.02 s after it; `view dialled` 1.0 s after the refused dial; fill whole 2.39–3.71 s after the end |
| `dead-ask` (mutant) | survived | survived |
| `killed-gap`, `restarted-gap` | 6 of 6 by `restart` | 6 of 6 by `restart`: `killed-gap` reset −0.11 to 0.60 s from the new server's start, fill whole 0.65–1.06 s after it (there 0.52–1.46); `restarted-gap` every close heard about 2.4 s before it, fill whole 2.47–3.07 s after it (there 1.92–2.62) |
| `unkeyed-killed` (mutant) | held 3 of 3, 30.7–30.8 s | held 3 of 3, 30.0–31.0 s |

`before.step` fails in 4 of the 6 gap rounds (1 of 6 there): 3 to 15 `shown` answers to one show, none differing, the
late answers to the page's asking shows that `&ended=1` drives (§An ask on an ended session; PR 956's own runs, 8 of
12 and 4 of 21). `ended` round 1 fails it too. The restart arms are judged by `restart`, as there.

**The prediction holds**, each part: `refused` at most 11 dials, every mutant killed there killed here, no visit that
passed failed what it checks, and no restart arm later than §The fixes joined's slowest by 1 s (the largest, 0.45 s
on `restarted-gap`'s fill and 0.41 s on `killed-gap`'s reset, both after frames had landed, where the wait is zero).
*Not predicted, measured:* `ended`'s fill whole up to 1.7 s later than there: round 2 is its lost close (the reset came
1.0 s after the end), rounds 1 and 3 dialled at the same 1.0 s and filled slower after it (1.1 and 2.1 s), which the
wait cannot reach. `change` redialled 1.0 s after the network's news in rounds 1 and 3, at once in round 2 (there,
1.0 s in round 1): the news sets the wait to zero (`whole.rs`), so it is not this wait; its cause is not shown here.

**Verdict** (scope as above): joined, the four fixes each do what their own sections say, and `refused` is dialled once
a second on the joined tree. *Not shown*: iOS (no run); a phone; the 15 s keep-alive of PR 932.

**For the owner, in plain words.** The fourth fix — the app waits a second before calling a server that keeps
hanging up on it — now sits on the same branch as the other three, and the emulator check ran them all together. Every
part came out as it did alone: ten calls in ten seconds to a server that hangs up, where the deliberately broken copy
made over a thousand, and a restarted server is still picked up within about a second. Nothing needs your decision here
beyond the one already with you: whether the background ping stays at 1 s or goes to another PR's 15 s.
