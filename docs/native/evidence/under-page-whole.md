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
  `client/transport/`, `client/decode/` and `client/paint/` are left out, but the three files the page's own modules
  import (`decode/depth-cut.js`, `paint/voi.js`, `paint/reference.js`). The page's one change is a line of style,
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
  A session that ends is dialled again at the next ask, or at once while the fill owes frames: the native client sends
  no keep-alive, so a session idle 30 s is closed by its timeout (seen in the setup runs: the lossless frame, asked
  after it, never came).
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
