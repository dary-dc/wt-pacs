# What each app route builds, replaces and must keep in step

*Written 2026-12-26 by one session. **Read, not run**: nothing was built or run for this page. Labels: **read** (code at
the path and commit named), **measured** (a trial's rows, behaviour on an emulator or a simulator only), **source**
(quoted in the page cited), **derived** (from those), **theory** (reasoned, not checked). Sizes are **small**, **medium**
or **large**, each with its reason; no totals of lines (the owner, 2026-12-26: "what the lines are matters more than how
many").*

**The question.** In each way of putting the viewer in an app, which pieces of today's client are **kept**,
**replaced**, **new** or **doubled** (kept in the page and written again natively, both in use), and what must then be
kept in step for good? It is the cost side of a direction; it decides nothing by itself.

**Why it was asked.** [`features-native-routes.md`](features-native-routes.md) gave A 500 to 700 lines and B 600 to 900.
B's number counts only what is **added** to `client/native`, a lab client of about 3 300 lines (*read*,
`client/native/src` at `863b412e6`) that already holds a transport, decoders, a painter, a store and a planner. Beside
A's it reads as if decoding and drawing natively cost 100 to 200 lines. That table is corrected in place (§The table it
corrects).

**The ways.** A: the page kept whole, our Rust holds the connection, frames cross a link. B: the page keeps its
controls, our Rust fetches, decodes and paints under it. C: no page, our Rust core under screens in a toolkit
(Kotlin and Swift, Compose, React Native, Flutter, a Rust toolkit). D: a complete rewrite, the app in each platform's
own languages with its own QUIC, our Rust gone; nothing of D was tried (*theory* throughout). "Kept in step for good"
assumes the browser's viewer stays a product (computers second, [`../README.md`](../README.md) rule 4); where the
browser's viewer is dropped, every **doubled** below is a **replaced**.

## 0. The page as it is, drawn

Read at `2c2fc1849`, `claude/release-v0`'s tip (`client/`; [`docs/client/design.md`](../../client/design.md) is the client's own
page). *Corrected 2026-12-26*: first drawn from `863b412e6`, which is not in the release and differs from it in 51 files of
`client/`; the page's channel to the downloader, the wake path and the rarer messages were missing.

```
 main thread (the page)          view worker                       downloader worker          decoders (nested workers)
 viewer.js, touch, slider,       controller  (position, want,      session (WebTransport or   HTJ2K (WASM), AV1
 list, pair, strip, telemetry    cine timer, quality label)        WebSocket), a record per   (WebCodecs, else dav1d
 pose, window, invert (state)    frame store (pixels, budget)      owed frame, OPFS cache     WASM); XXH3 check
                                 paint module (WebGL2, VOI)        of coded frames, the wire
      ── show · display · exact · size · play/pause · trigger (wake) ──►
      ◄── shown · progress · waiting · withheld · failed ──
      ── link {port} · start {config, want} · dial {url, certHash} · close ───────────────►
                                       ── want {ordered misses} · ack · ask ──►
                                       ◄── started · frame · kept · cached/uncached · failed · ended ──
                                                                           ── init {pixel port} · decode (bytes) ──►
                                                                           ◄── ready · done · failed ──
                                       ◄──── frame {pixels, transferred; exact}, over each decoder's pixel port ────
```

Rarer messages (*read*): page → view worker `start {canvas transferred}` once, and calls answered by `reply`: `connect
{port}` (the downloader's other end), `exactOnView`, `repaint`, `telemetry`, `strip`, `close`, and the lab's `ledger`,
`cine`, `check`; view worker → page `renderer`, `ended`. View worker → downloader `exact`, `check`, `telemetry`,
`undelivered`, `close`; back `carrier`, `telemetry`, `closed`, `pixel-port {port}` (one a decoder, `downloader.js` l.
902). Decoder → downloader also `init-failed`.

| state | its owner (*read*) |
| --- | --- |
| the session | the downloader (`client/transport/downloader.js`, `frame-session.ts`); the page starts and dials it (`view.js` `View.dial`) |
| each frame's record (asked, in flight, decoding, unacked) | the downloader, until the store's `ack` |
| the want list and its order | the controller makes it; only the store sends its misses (`store.js` `want`) |
| the pixels | the frame store, by byte budget (256 MiB) |
| the reader's position | the controller (`current`); the page holds the last asked (`view.js` `current`) |
| contrast, invert, zoom, pan, rotate, flip | the page (`viewer.js` `userVoi`, `invert`, `pose`), sent whole as `display`; the paint module applies it |
| the cache of coded frames | the downloader (OPFS, a file a frame) |
| the report's counters | the downloader and controller, read by the page on `telemetry` |

**Its channels** (*read*), five: page ↔ view worker, page → downloader, view worker ↔ downloader, downloader ↔ each
decoder, and each decoder → view worker over its pixel port. Page → downloader: `View.dial` creates the worker, posts
`link {port}` (one end of a `MessageChannel`, the other handed to the view worker in `connect`), then `start {config,
want}` and `dial {url, certHash}` (`consumer.js` `startAndDial`), once a series; it terminates the worker if the join
fails, and at the end posts `close` to each downloader and terminates it after a deadline. All `postMessage` inside one browser process, structured clones, pixels and coded bytes
**transferred**, not copied. How often: `show` one a step (a scroll of 24 slices is 24), `display` one a drag move,
`progress` at most every 100 ms (`view-worker.js` `PROGRESS_MS`), `frame` and `ack` one a frame, `want` when the misses
change. Order: one port, so in order; the downloader sets a want "in its place among the acks" (`downloader.js`).
**Restart, sleep, kill**: the page hears sleep and wake for the workers, which cannot: `watchPage` (`consumer.js`) turns
`pageshow`, `freeze`, `resume` and a return to visible into `trigger` to the view worker, which sends `check` to the
downloader, and the downloader decides whether it means anything (its `watch`). A decoder lost is replaced and its group decoded again; a view worker that fails ends the view
loudly (`failed {scope: worker}`); `pagehide` closes the sessions; a page restored from the back-forward cache reloads
(*read*, `docs/client/design.md` §Rules). One language (JavaScript, a TypeScript session, WASM decoders built from our C++), one
build, one test harness (`client/contract/`, the gate's browser steps).

## A. The page kept whole, our Rust holds the connection

```
 web view process (renderer)                                         app process
 page · view worker · downloader · decoders   ── link ──►  our Rust: the relay (QUIC session, TLS, receive)  ── QUIC ── server
 (all of 0, unchanged)                        ◄── frames ──   + Kotlin or Swift shell: starts it, the web view,
                                                                the system's network news
```

| piece | in A |
| --- | --- |
| page, view worker, controller, store, paint, decoders, cache, report | **kept** (the page's own, every byte; *measured*: the release's page ran in both shells, [`page-whole-android.md`][pwa], [`page-whole-iphone.md`][pwi]) |
| the downloader's session | **kept** over the loopback WebSocket (`ws-session.ts`), as A's trials ran; a session of its own over the app's link would be **new** to the release: `app-session.ts`, `View.dial`'s `app` option and `contract/fake-app.ts` are on `claude/app-docs-gather` at `863b412e6` and absent at `2c2fc1849` (*read*; *corrected 2026-12-26*, it said "already in"). The browser's WebTransport goes unused in the app |
| the connection to the server | **new**: our Rust relay, one raw QUIC session per page WebSocket (`lab/loopback-relay`: "the page's WebSocket on loopback, each one relayed onto its own raw QUIC session") |
| the shell | **new**, two: Kotlin on Android, Swift on the iPhone; each starts the relay, serves the page (an asset or loopback origin; the app's scheme on iOS), holds the launch's key, passes the network's news |
| the server | **kept**; owes the series named on raw QUIC ([`features-native-routes.md`](features-native-routes.md) §What every route shares) |

Who owns each state: **as in 0**, every one. The relay owns no frame: a frame the relay has forwarded is the
downloader's record.

**Each channel, both ways.**

* **Page ↔ relay** (the link). Page to relay: the WebSocket mapping's asks (`docs/WIRE.md` §The WebSocket mapping), one
  a frame or a run, as often as the downloader asks. Relay to page: one message a frame, its envelope and its coded bytes
  (the only channel in any route that carries frame bytes inside the app). Order: one ordered stream a session, as the
  page's downloader already assumes. Copies: Android 4–6, iOS 4–5 socket to page over the loopback (*derived*,
  [`routes-compared.md`](routes-compared.md) §1). Restart: the relay ends the page's WebSocket as soon as the QUIC
  connection under it closes, so the downloader's own rule (a command after a closure re-dials, `downloader.js` `live`)
  dials before the next ask (*measured*, the return's fix, [pwa] §The return's fix, [pwi] the same). The relay
  killed with the app: the page goes with it. The renderer killed alone: the relay's sessions are orphaned until their
  sockets close; the page is reloaded by the shell (*theory*: neither shell handles it today, not read for either
  system's callback).
* **Shell ↔ relay**: start, stop, the network changed (Android `NetworkCallback`, iOS `NWPathMonitor`); at a change
  "the relay ends every page session and the page re-dials" (*measured*, [pwa] §Protocol). A few calls a visit.
* **Shell ↔ page**: none in the product but the page's load; on iOS the page's start-up guard ([`../README.md`](../README.md),
  the owner's choice 4).
* **Relay ↔ server**: raw QUIC, `docs/WIRE.md` §The raw QUIC mapping.

**Kept in step for good.** The **two wire mappings meet in the relay**: a change to the wire is made in the server, the
page's session (TypeScript) and the relay (Rust), and the relay must translate both mappings for every message (a
third place, though the browser's own WebTransport also needs the server's change). The shell's Kotlin and Swift
change only with the system's APIs. A change to the viewer (a control, the planner, a decoder, the paint, the report) is
made **once**, in the page, in JavaScript: no piece is doubled.

**Build, signing, tests added.** Two app builds (Gradle, Xcode), each signed for its store; the Rust cross-built for
each phone's targets (Android's NDK, iOS's static library), C entry or JNI in between; the relay's own checks (`relay_checks.sh`
in [pwa]) and an app visit on an emulator and a simulator per system. The page's tests stay as they are.

**Size**: **small** for the network part (a relay that translates and forwards, two thin shells: *measured* as built, [pwa],
[pwi]); nothing of the viewer.

**Risks, by mechanism.** Every frame crosses the link and the renderer's process boundary, so the copies and the main
thread on iOS are A's price ("every link tried waits on the page's main thread", [`../README.md`](../README.md) §A). On
the iPhone the app-scheme page "is never isolated", so its decoder stays on one thread
([`features-native-routes.md`](features-native-routes.md) §The wants only some routes can give). The page hears no memory
signal: the app must pass it and the page learn to obey it (there).

## B. The page keeps its controls; our Rust fetches, decodes and paints under it, in full

Worked from the trial that ran the release's viewer this way, form B whole (*measured*, behaviour only,
[`under-page-whole.md`][upw] at `d42b8d2a0`), and its Rust, `lab/app-painter/src/whole.rs` (*read*, there).

```
 web view process (transparent)                       app process
 page: viewer.js, touch, slider, list, pair, strip,   our Rust "the app's view" (whole.rs): a session a series
 telemetry; view.js replaced by a messenger that      (client/native transport), one decoder a series on one task,
 also runs the cine on the page's clock               check, a slot a slice (no budget), client/native's wgpu
 (controller.js, store.js loaded for four names)      painter onto a native surface under the page
        ── connect · show (a step, or one a cine period) · display · exact · exactOnView · size · telemetry · close ──►   ── QUIC ── server
        ◄── replies · shown · progress · withheld · failed · away (polled) ──
 Kotlin (WholeActivity) or Swift (Whole.swift): carries the messages, places the surface at the page's picture rectangle,
 passes the network's news and the app's leaving and return
```

### Every piece

| piece of 0 | in B | kept in step with what, for good |
| --- | --- | --- |
| `viewer.js`, `touch.js`, `slider.js`, list, pairing, status line | **kept**, unchanged but one line of style (*measured*, [upw] §The way) | nothing |
| `view.js` (the page half of the view) | **replaced** by a messenger of the same class and methods (`lab/viewer-shell/whole/view.js` at `d42b8d2a0`) | the view's contract: a method added to `view.js` is added to the messenger and to `whole.rs` |
| the view worker: controller (position, want) | **replaced** by `whole.rs`, which fills `0..n-1` in order (`s.fill(0, n - 1)`) or asks each slice when shown; **doubled** while the browser's viewer stays. `client/native`'s plan is **new to join**: the trial does not use it, and it already "lacks whole behaviours of the release" ([`plan-parity.md`][pp] §4) | the browser's planner: its order, presets, the exact slice asked, the level pictures |
| the view worker's cine timer | **moved to the page's main thread**: the messenger's `play(fps)` is a `setInterval` posting one `show` a period across the bridge (`lab/viewer-shell/whole/view.js` at `d42b8d2a0`) | the cine's rate and its order against the reader's steps, now in the page's messenger |
| the frame store | **new to join**: the trial holds a slot for every slice, decoded, with no budget (`whole.rs` `Held { view: Vec<Option<Vec<u8>>> }`); `client/native` `Store` (byte budget) exists but the trial does not use it; **doubled** once joined | the eviction rule (farthest first, the budget), the one-owner-per-frame rule |
| the paint module (WebGL2, the VOI table) | **replaced** by `client/native` `paint.rs` (wgpu); **doubled** | every pixel: a paint is checked "equal to the same frame painted off screen" in the trial; the web's and the native's must stay equal to the reference, in GLSL and WGSL |
| the downloader: session, records, survival | **replaced** by `client/native` `transport.rs` (`dial_bounded`, `Session`) under `whole.rs`'s `serve`, its re-dial and its records; **doubled**. `view.rs` `sessions` is not at `d42b8d2a0` (it is at `2c2fc1849`): **new to join** | the wire (server, TypeScript, Rust); survival rules (the fixes the trial needed, §Errors) |
| the cache of coded frames (OPFS) | **new to join**: the trial keeps none; `client/native` `cache.rs` exists, unused by it; **doubled** once joined | what is kept and the check on read |
| the decoders (HTJ2K WASM, AV1 WebCodecs or dav1d) | **replaced** by `client/native` `decode.rs` over the same C++ (`ingest/coded-frames`), one `Decoder` a series on the session's task, not the browser's parallel workers (threads **new to join** if wanted); **doubled** | the output layout, the depth cut, the XXH3 check against the ingest's digest |
| the WebSocket where UDP is blocked | **not carried**: `client/native` speaks raw QUIC only (*read*); **new** to write | `docs/WIRE.md`'s WebSocket mapping, a third implementation |
| the report (telemetry) | **not carried**: "the app's view keeps no telemetry" (*measured*, [upw]) | the report's fields, counted natively and passed back |
| the strip (`?strip=1`) | **not carried**: "the view has no `strip()`" | the store's state, passed back |
| `client/transport/`, `client/decode/`, `client/paint/` in the app | **not loaded** (the page asked none of them, *measured*); still shipped by the browser | — |
| the Kotlin and Swift carriers | **new**, two | the message set, both systems |

Who owns each state in B (*read*, `whole.rs`): the session, each frame's record, the want, the pixels: **the Rust**;
no cache is kept. The cine's clock: **the page**. The reader's position: **two owners**, the page's `current` (the slider, the label) and the Rust's current slice
(what is painted). Contrast and the pose: the page owns them (`viewer.js` as in 0) and sends them whole in `display`;
the Rust paints with the last one received. The picture's rectangle: the page's layout; the Rust moves its surface to
it on each `size`.

### Each channel, both ways

* **Page → app** (Android `addWebMessageListener`; iOS a script message handler). One JSON message a gesture: `show`
  one a step (a 24-slice scroll is 24, 520 bytes), `display` one or two a drag move (10 contrast moves are 10, 1 804
  bytes; 10 zoom moves 20), `size` when the picture's rectangle moves, `exact` one a press, `connect` once (the
  metadata, 828 bytes) and `exactOnView` once (the exact series' 56 digests, 1 105 bytes). The cine: one `show` a
  period on the page's clock, a 2 s cine at 10 a second 20 `show`, 440 bytes, with 20 `shown`, 4 180 bytes, back (iOS
  16 to 18 shows; *measured*, [upw] §Results); `play` and `pause` never cross. `telemetry` once, answered with an
  error ("the app's view keeps no telemetry"). A visit: 102 messages,
  12 506 bytes (*measured*, [upw] §Results). Order: in order on each system (*theory* for the order across a reload).
* **App → page** (Android the listener's reply proxy, **polled every 100 ms** for news; iOS `callAsyncJavaScript`).
  `shown` one a paint, `progress` once it changes, `withheld`, `failed` once. A visit: 115 events, 23 420 bytes, 100 of
  them `shown` (*measured*). On Android an event waits up to one poll. Also replies to the calls, and `away` when a
  paint is asked while the app is away (`whole.rs` l. 223), which the messenger does not hear (`HEARD`, *read*).
* **App ↔ server**: raw QUIC (`client/native` `transport.rs`), and a second session for the exact series: "the native
  client's raw QUIC carries one series a session" (*measured*, [upw]). A keep-alive was added: "about 73 bytes a second
  while a view is open" (there, §The fixes joined).
* **Carrier ↔ Rust**: the system's network news as the message `network` (`registerDefaultNetworkCallback`,
  `NWPathMonitor`), the app's leaving and return (`set_active`), the surface (JNI or C).

**Restart, sleep, kill** (*measured* where marked, else *theory*). The app sent home and back: the Rust paints the
current slice again (`set_active`), and a step after it works (*measured*: "the same slice at once; then a step, 1 / 1").
Wi-Fi off in a fill: the session sat silent until quinn's idle timeout, 30.0 s, before the fix that dials at the
system's news (*measured*, [upw] §The network change). The renderer killed alone: the Rust keeps the frames and the
session, the page reloads and must be told the state (series, slice, display) again; no message for it exists
(*theory*). The Rust's thread lost: the page keeps answering gestures that paint nothing; no message tells it (*theory*).

### Position and picture under a fast finger

The page moves its slider and label at once; the Rust paints when the slice is held and answers `shown`. Under a fling
the page has asked slices the Rust has not painted: the page's label leads the picture by the hop (a JSON message,
the renderer and the app's thread) plus, on Android, up to one poll for the `shown` (*derived*). The trial's counts:
"24 `show`, 24 `shown`, 24 painted" on a scroll; *on demand*, "a scroll of 24 shows paints 1 frame (the last)"; iOS once
painted one slice twice because the rectangle moved mid-scroll ("25 `shown` for 24 shows", *measured*). What the reader
sees at a mismatch is the native surface's slice under the page's number; nothing yet reconciles the two but the next
`shown`. In cine the page's timer makes each step and moves its `current` from each `shown` (*read*, the messenger),
so a busy main thread or a late bridge delays the cine itself, where in the browser it runs on the view worker's own
timer (*theory*). The rule to keep: the painted slice is the Rust's, the label the page's; a `shown` carries the index, and the
page must draw its *✓ Lossless* mark and the *NOT EXACT* clear from `shown`, never from what it asked (*theory*: the
release's page already reads them from `shown`).

### Errors

Every failure the page shows comes back as `failed {scope, reason}` once (`whole.rs` keeps "each failure once to the
page"). The trial's fixes, each found by running it: a network change heard only at the idle timeout, an ask on
an ended session, a dial that cannot end (and steps into slices not held behind it), a session that fails its first
asks, a server that accepts and closes ([upw], its five sections dated 2026-12-25 and 12-26); a loss longer than one
dial is owed besides ([`features-native-routes.md`](features-native-routes.md)). Each is a survival rule the browser's downloader already
has in JavaScript and the Rust had to learn: **the doubling of survival is the largest standing cost in B** (*derived*,
from that list).

### Memory

Frames live once, in the app's process: no frame byte crosses (*measured*). The page still loads its controller and
store for four names `viewer.js` takes from them (*measured*, "What loads"), a small cost. The memory signal arrives
where the frames are (iOS `os_proc_available_memory`, Android `onTrimMemory`, *source* in
[`features-native-routes.md`](features-native-routes.md)). The trial has no place to obey it: it holds every slice
decoded with no budget (`Held`). It would be obeyed in a store joined to the app's view, `client/native`
`Store::new(budget)` or its like, a piece new to join (*corrected 2026-12-26*: it named `Store::new(budget)` as in the
trial).

### The strip and the report coming back to the page

Both need state the page no longer holds. The strip: the store's held, owed and exact sets, sent on request or on each
change (a new message each way). The report: the wire's and the decoders' counters, counted in the Rust as
`telemetry.js` counts them now, sent to the page's report, which keeps the switch and the ask (*theory*). Each field
added to the report is then added in the Rust, the message and the page.

**Kept in step for good, B.** The view's contract (page, messenger, Rust, two carriers); the planner (JavaScript and
Rust); the store's rule; the paint (GLSL and WGSL, checked equal); the decoders' output and check (WASM glue and Rust
glue over one C++); the cache, once joined; survival; the wire (TypeScript and Rust), with the WebSocket mapping a third time; the
report's fields. **Standing cost**: see §The standing cost.

**Build, signing, tests added.** A's, plus the native painter (wgpu on Vulkan and Metal), the decoders cross-built for
each phone (the C++ and dav1d for Android's and iOS's targets), and a test that paints are equal between the web and the
app on each system (the trial's read-back). The browser's tests stay, and every doubled piece needs its native test
beside them.

**Size: large.** The reason (*corrected 2026-12-26*): B replaces every module below the page's controls (the view
worker, the downloader, the decoders' glue, the paint). The trial did it with `whole.rs` over `client/native`'s
transport, decoder and painter only; the store with its budget, the cache, the plan, `sessions` and decoder threads are
new to join from a lab client that already lacks the release's plan, survival, the WebSocket and the report; and each
replaced piece stays doubled while the browser ships.

## C. No page: screens in a toolkit over our Rust

```
 app process: screens (Kotlin and Swift | Compose | React Native | Flutter | a Rust toolkit)
              ── open · show · paint · state · events · network_changed ──  our Rust core (client/native): sessions,
                                                                             decoders, check, store, plan, painter ── QUIC ── server
```

The calls carry indices only (*read*, `lab/compose-app/core/src/lib.rs`: "UniFFI calls that carry indices only; the
painter draws into the platform's own view").

| piece of 0 | in C |
| --- | --- |
| every control and screen (viewer, touch, slider, list, pairing, status line, full screen, strip, report's switch and ask) | **replaced**, once per toolkit; **twice** with Kotlin and Swift; **doubled** with the browser's |
| controller, store, paint, downloader, cache, decoders | **replaced** by `client/native`, as in B, **doubled** with the browser's. In React Native the browser's planner runs as JavaScript (`controller.js` untouched, *measured* in the trial), so the plan is kept, not doubled |
| the WebSocket, the report, the metadata fetch | **new** in Rust, as in B, plus the metadata over HTTP (the trials read it from a bundle) |
| a link inside the app | none, but the toolkit's binding (UniFFI, JNI, `dart:ffi`, a React Native module), one call a gesture |

Who owns each state: **all in the app**: the screens own the gestures and the pose, the Rust everything else. The
position has one owner again, the Rust, if the screens read it back; the trials' screens kept their own index and
called `show` (*read*). **Channels**: toolkit ↔ Rust, in process, a call a gesture and a poll or callback for events
(the Compose core's `events(wait_ms)`). Restart and sleep are the app's own (*theory*: one process, no renderer to lose).

**Kept in step for good, C.** Everything B keeps in step, and the screens: a change to a control is made in the
browser's JavaScript and in the toolkit, or in Kotlin and Swift (two plus one). **Size: large**, B's plus every screen;
**larger** with Kotlin and Swift.

## D. A complete rewrite (theory only)

The app in Kotlin and Swift with each platform's own QUIC (iOS's `Network.framework`; Android has no raw QUIC in the
platform: *theory*, not read here), decoders by the platform or our C++, paint by Metal and OpenGL ES or Vulkan. Every
piece of 0 is **replaced twice**, and doubled with the browser's: the wire in two more languages, the exactness check
in two, the plan in two. It gives Apple's `.handover` on iOS ("only a part built on `Network.framework`",
[`features-native-routes.md`](features-native-routes.md)). **Size: largest**: nothing of ours runs in the app.

## The standing cost: a change to the viewer, made in how many places

*Derived* from the tables above. "JS" the browser's page, "Rust" our core, "K/S" Kotlin and Swift. Counted while the
browser's viewer ships; where it does not, drop the JS from B, C and D.

| change | 0 (the browser) | A | B | C (one toolkit) | C (Kotlin and Swift) | D |
| --- | --- | --- | --- | --- | --- | --- |
| a new control or gesture | JS | JS | JS + a message (JS, Rust) | JS + toolkit + Rust call | JS + K + S + Rust call | JS + K + S |
| the plan (order, presets, prefetch) | JS | JS | JS + Rust | JS + Rust (React Native: JS only) | JS + Rust | JS + K + S |
| a decoder or a codec | WASM glue | WASM glue | WASM glue + Rust glue | as B | as B | WASM + K + S |
| the paint (VOI, a new display state) | GLSL | GLSL | GLSL + WGSL + a message, checked equal | GLSL + WGSL | GLSL + WGSL | GLSL + Metal + GL |
| a survival rule (a dial, a loss, a change) | JS | JS + the relay | JS + Rust | JS + Rust | JS + Rust | JS + K + S |
| a wire message | server + TS | server + TS + relay | server + TS + Rust | as B | as B | server + TS + K + S |
| a report field | JS | JS | JS + Rust + a message | JS + Rust + toolkit | JS + Rust + K + S | JS + K + S |
| the system's network or memory news | — | K + S | K + S → Rust | K + S → Rust (or toolkit) | K + S → Rust | K + S |

**What it says** (*derived*). A is the only app route in which a change to the viewer is made in one place; it pays
instead with every frame crossing a link and the iPhone's page on one thread. B, C and D make every change below the
controls in two languages at least and keep two decoders and two painters equal for good; B adds the view's message
contract as a further place; C adds the screens. The gap is not the 100 to 200 lines the old table suggested.

## The table it corrects

[`features-native-routes.md`](features-native-routes.md) §What each route has to write now says what its numbers include:
A's counts the link and the shells, and nothing of the viewer because the page is kept; B's counts only what is added to
`client/native`, which already holds the transport, decoders, painter, store and plan, and not what is doubled with the
browser's page, nor the carriers' message set, nor the work to keep both equal (this page).

## Fixtures and limits

Read only: the client at `2c2fc1849` (`claude/release-v0`'s tip) for §0 and A's session, at `863b412e6`
(`claude/app-docs-gather`) for the first count of `client/native` (3 295 lines at `2c2fc1849` as well); they differ in
51 files of `client/`. Form B whole and `client/native` as it used it at `d42b8d2a0`
(`claude/under-page-whole-together`); A's trials at `40e64284f` (`claude/page-whole-android`) and `956fa267d`
(`claude/page-whole-iphone`); the Compose core in `lab/compose-app/core` at `863b412e6`. Every trial cited ran one
56-frame series of `dbts_a1` (B's whole trial also its AV1 view, `dbts_a1-q8-g1-cut`), on one Android 16 emulator and
iOS 18.6 and 26.2 simulators, behaviour only: no phone, no time, no real finger, no real network's loss. The renderer's
death, the Rust thread's loss and D are *theory*, not run anywhere. The standing-cost table counts places, not effort.

## For the owner, in plain words

The question was not how many lines each way takes but which parts of the viewer each way keeps, throws away, writes
again, or ends up having twice. In A the page stays exactly as it is. The app adds a small network part and two thin
shells, and any later change to the viewer is still made once, in the page. A pays for that: every frame crosses
from the app into the web view, and on the iPhone the page decodes on one thread. In B the page keeps only its buttons.
Everything beneath them is replaced by our Rust: fetching, keeping, decoding and drawing; the trial did it with a
simpler keeping than the browser's (no memory limit, no cache, one decoder), so those pieces are still to be joined, and
its cine runs on the page, one message a frame. While the browser's viewer
still exists, all of that exists twice and must be kept equal for good: two planners, two decoders' glue, two painters
whose pictures must match, two sets of reconnect rules. The buttons also talk to the Rust through messages, which
become one more thing to keep in step. The trial of B had to learn five reconnect rules the browser already knew, one by
one. C does the same and also writes every screen again, twice if in Kotlin and Swift. A complete rewrite writes
everything twice, network included. So the earlier line counts made B look a little dearer than A. B is in fact a second
viewer kept beside the first.

[pwa]: https://github.com/dary-dc/wt-pacs/blob/40e64284f/docs/app/evidence/page-whole-android.md
[pwi]: https://github.com/dary-dc/wt-pacs/blob/956fa267d/docs/app/evidence/page-whole-iphone.md
[upw]: https://github.com/dary-dc/wt-pacs/blob/d42b8d2a0/docs/native/evidence/under-page-whole.md
[pp]: https://github.com/dary-dc/wt-pacs/blob/5eac1b221/docs/native/evidence/plan-parity.md
