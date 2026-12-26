# Does a native part reach our worker without the page's main thread?

*Opened 2026-12-25 by the queue's worker session, at the coordinating session's brief. Protocol below pushed before the
first counted run (§Protocol's commit is cited in §Results). Behaviour only: the hosts are an Android emulator and iOS
simulators on GitHub's runners; they order the arms and give no phone figure.*

## The decision

[`routes-without-a-link.md`](routes-without-a-link.md) §7.2 holds, as *theory*, that a `createWebMessageChannel` port
can be handed to our worker so that the page's main thread is out of the path of every frame the native part sends.
The page kept with its link (§2 there) needs the main thread free for its paint; a frame that must pass the main
thread waits behind a paint, a layout or a long task.

| outcome | what it leads to |
| --- | --- |
| **A1** the port reaches the worker, bytes exact, order kept, and a held main thread does not move its arrivals | §7.2's row is *seen* on the emulator: the page-kept route sends frames straight to the worker on Android; a phone run owes only the time |
| **A2** the port cannot be transferred, or its messages do not arrive | the row is refuted on this WebView: frames pass the main thread on Android (the listener or a port kept there) |
| **A3** it arrives, but a held main thread delays it as much as the port kept on the main thread | the transfer gives nothing over passing on: the main thread stays in the path |
| **I1** on iOS our worker's fetch of a scheme-handler response kept open, or its WebSocket to a native listener on loopback, receives each frame as sent, and a held main thread does not move it | a route to the worker with no main thread on iOS |
| **I2** the response is held until it ends, its chunks wait for the main thread, and the socket's messages wait for it too or the socket is refused | none of the ways tried reaches the worker past the main thread on iOS; WebKit offers no message port to a native part (§7.2) |

## Predictions (*theory*)

* Android: A1. HTML says "MessagePort objects are transferable objects" (A6 of §7.6); WebView's port page allows it for
  the page's end: "It is possible to transfer both ports of a channel to JS" (A4). A port's messages are dispatched on
  the thread that holds the port's end (*theory*, not read at a Chromium commit). **Refuted** if `port-worker`'s p50
  with the main thread held exceeds its idle p50 by more than 10 ms, or if any message is lost or altered.
* `port-main` and `listener`: each message waits for the main thread, so held arrivals grow by up to 50 ms, p95 near 50
  ms above idle. **Refuted** if held and idle p95 differ by under 10 ms (the hold did not hold).
* iOS: I2, the chunks of a dedicated worker's load reach it through the main thread (*theory*, not read at a WebKit
  commit). **Refuted** if `scheme-worker`'s held p50 is within 10 ms of its idle p50 with every frame exact.
* `eval-main` (`callAsyncJavaScript`, base64: no binary type, §7.2): held p95 near 50 ms above idle.
* iOS `socket-worker` (added 2026-12-25, pushed before its run): I2 as well. The socket opens from the app's scheme
  with no ATS key (i3 of [`ios-shell.md`](../../native/evidence/ios-shell.md), from the page; a worker's socket not
  run), but WebKit runs a worker's WebSocket through a bridge to the web process's main thread, where its messages from
  the network process land before they are posted to the worker (*theory*, from WebKit's
  `WorkerThreadableWebSocketChannel`, not read at a commit). **Refuted** if `socket-worker`'s held p50 is within 10 ms of
  its idle p50 with every frame exact, on either runtime; then I1 holds for the socket. If the socket is refused, the
  refusal quoted is the result and I2 stands with it.
* `typeof WebTransport` in our worker (recorded, not run: the shell has no HTTP/3 listener): `"undefined"` on 18.6 and
  26.2, as on the page (§7.2's K-f row: absent on 26.2, present on 26.4 and later; *theory* for a worker).

## Protocol

**The shells**, no new one: the `channels` visit of `lab/viewer-shell/android` (`Channels.kt`) and
`lab/viewer-shell/ios` (`Channels.swift`), the page `lab/viewer-shell/channels/` served from the app as the viewer is.
The workflow `.github/workflows/port-to-worker.yml` runs on a push to its branch.

**Arms.** Android: `port-worker`, a `createWebMessageChannel` port posted to the page and transferred by it to our
worker; `port-main`, a second port kept on the main thread, each message passed on to the worker, its buffer
transferred; `listener`, the control, an `addWebMessageListener` object (main thread only, §7.2) answered by its
`JavaScriptReplyProxy`, passed on the same way. The page also reports whether the listener's object exists in the worker.
iOS: `scheme-worker`, our worker's `fetch` of `/channels/stream`, a `WKURLSchemeHandler` response kept open, each frame
pushed with `didReceive`, length-prefixed, read into one buffer of the frame's length once the length is read (from
2026-12-25; before, every chunk was joined to all bytes pending); `socket-worker` (from 2026-12-25), our worker's
`WebSocket` to `ws://127.0.0.1:<port>`, an `NWListener` (Network framework, `NWProtocolWebSocket`) the app opened on an
ephemeral loopback port, each frame one binary message in the same framing; `eval-main`, `callAsyncJavaScript` with
the frame as base64, decoded on the main thread and passed on. The worker also reports `typeof WebTransport`.

**Sizes.** 11 B, a gesture (`{show: i}`, §7.4), and 1 210 937 B, the mean coded `dbts_a1` frame (67 812 443 B over 56
frames, [`resources-by-route.md`](resources-by-route.md) §The fixtures). Each message: block and sequence as two
little-endian u32, then byte *i* = (*i* + 7·block + 13·sequence) mod 256.

**Loads.** The main thread idle, or held: a loop of 50 ms busy, then a `setTimeout(0)` yield (4 ms at the timer's
clamp, *theory*), set by `evaluateJavascript` before each block and settled before its first message.

**Order.** `schedule.py`, seed 20261225: 20 rounds; in each, the four cells (load × size) in a seeded order, and in each
cell every arm once, in a seeded order. A block: 10 messages 70 ms apart, sent from the app's main thread, then 300 ms.

**Read.** The worker stamps each arrival with `performance.now()` before it checks the bytes. The app's clock
(`System.nanoTime`, `CACurrentMediaTime`) and the worker's are joined by 30 pings over the direct path before and 30
after the blocks (the port to the worker; the stream and a `fetch` back; on iOS from 2026-12-25 also over the socket, a text pong
back, whose offset `read.py` reports against the stream's as a check): offset = worker time − the ping's
midpoint, at the ping with the least round trip. A latency is arrival − offset − send, in ms; its error is the
same constant in every arm, at most half that round trip, so it orders the arms and its absolute value is *derived*.
Per cell and arm: messages sent, arrived, exact, in order; p50 and p95 latency (nearest rank). `read.py` gives them.

**Limits.** Emulator `system-images;android-36;google_apis;x86_64` with the WebView it ships (the run records its
version), on `ubuntu-24.04`; the simulators on `macos-15`; one counted run each (iOS: one with two arms, one with
three). No phone, no time quoted as a phone's.

## Results (*measured*, 2026-12-25, behaviour only)

Protocol pushed at `2e6d5cb9e`, before the first run. Code at `2c0394e66` (Android, run 51739045098) and `5d43fe0f8`
(iOS, run 51738658861; the Android code there differs only by a compile fix). Raw rows:
[`lab/viewer-shell/channels/runs/`](../../../lab/viewer-shell/channels/runs/), read by `read.py`. Every message of every
arm arrived, exact, in order: 200 a cell (20 rounds × 10), 2 400 on Android, 1 600 on each iOS runtime. Latency in ms,
p50 / p95; the offset's error is one constant per run, under half the least round trip (0.61 ms Android, 0.84 and 0.74
ms iOS), drift between the two ping series 0.03, 0.21 and 1.16 ms.

**Android** emulator `sdk_gphone64_x86_64`, Android 16 (API 36), WebView 133.0.6943.137, every androidx feature asked
offered (`WEB_MESSAGE_LISTENER`, `WEB_MESSAGE_ARRAY_BUFFER`, `CREATE_WEB_MESSAGE_CHANNEL`, `POST_WEB_MESSAGE`). The
listener's object in our worker: `typeof nativeListener` = `"undefined"`.

| size | arm | idle | held | held − idle, p50 |
| --- | --- | --- | --- | --- |
| 11 B | `port-worker` | 0.53 / 0.67 | 0.49 / 1.01 | −0.04 |
| 11 B | `port-main` | 0.63 / 0.77 | 25.85 / 48.66 | +25.2 |
| 11 B | `listener` | 0.66 / 0.79 | 25.47 / 48.79 | +24.8 |
| 1 210 937 B | `port-worker` | 1.93 / 3.04 | 2.03 / 6.09 | +0.10 |
| 1 210 937 B | `port-main` | 2.03 / 5.33 | 24.56 / 48.09 | +22.5 |
| 1 210 937 B | `listener` | 1.99 / 4.02 | 26.79 / 48.94 | +24.8 |

**iOS** simulators iOS 18.6 and iOS 26.2, iPhone 16, on `macos-15`.

| size | arm | 18.6 idle | 18.6 held | 26.2 idle | 26.2 held |
| --- | --- | --- | --- | --- | --- |
| 11 B | `scheme-worker` | 0.15 / 2.12 | 19.99 / 49.59 | 0.23 / 2.89 | 19.94 / 49.50 |
| 11 B | `eval-main` | 0.42 / 5.44 | 24.14 / 50.10 | 0.63 / 5.25 | 21.21 / 50.01 |
| 1 210 937 B | `scheme-worker` | 6.67 / 13.74 | 29.10 / 53.08 | 7.35 / 13.73 | 31.50 / 55.57 |
| 1 210 937 B | `eval-main` | 11.11 / 25.75 | 35.86 / 60.48 | 4.78 / 12.25 | 32.67 / 57.88 |

**iOS with the socket arm** (*measured*, 2026-12-25, run 51745743651 at `e8252e59f`, predictions pushed before it at
`952865836`; the Android job off, A1 not rerun). Xcode 16.4, iPhone 16, iOS 18.6 and 26.2. The worker's socket
opened on both runtimes with no ATS key (`socket: "open"`, no error, no close); `typeof WebTransport` in the worker
`"undefined"` on both, as predicted. Every message of the three arms arrived, exact, in order: 2 400 on each runtime.
Least round trip 0.94 and 0.65 ms, drift 0.68 and 0.22 ms; the socket's own offset within 0.21 and 0.15 ms of the
stream's. The hold held: in all 40 held blocks of `eval-main` on each runtime a message waited 30 ms or more.

| size | arm | 18.6 idle | 18.6 held | 18.6 held − idle, p50 | 26.2 idle | 26.2 held | 26.2 held − idle, p50 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 11 B | `scheme-worker` | 0.70 / 1.66 | 19.91 / 43.06 | +19.2 | 0.29 / 2.22 | 20.08 / 49.63 | +19.8 |
| 11 B | `socket-worker` | 1.01 / 3.46 | 19.07 / 49.30 | +18.1 | 0.69 / 2.66 | 20.77 / 54.20 | +20.1 |
| 11 B | `eval-main` | 0.99 / 2.20 | 22.13 / 51.10 | +21.1 | 0.61 / 7.93 | 21.85 / 51.68 | +21.2 |
| 1 210 937 B | `scheme-worker` | 7.37 / 14.91 | 29.88 / 54.58 | +22.5 | 6.02 / 11.73 | 30.25 / 55.72 | +24.2 |
| 1 210 937 B | `socket-worker` | 7.90 / 17.55 | 32.26 / 56.25 | +24.4 | 6.27 / 14.21 | 33.13 / 66.61 | +26.9 |
| 1 210 937 B | `eval-main` | 10.26 / 24.72 | 37.91 / 60.15 | +27.6 | 4.14 / 14.85 | 30.63 / 57.08 | +26.5 |

**A run of the earlier code, reported.** Run 51739045098's iOS job was cancelled after it had written a complete iOS
18.6 visit at `2c0394e66` (iOS code as `5d43fe0f8`, two arms): 1 600 messages, every one exact and in order;
`scheme-worker` held − idle p50 +17.9 ms (11 B) and +25.2 ms (frame), `eval-main` +27.6 and +24.7. It agrees with I2.
Rows: `runs/51739045098/ios-iOS-18-6.json`, its toolchain `ios-toolchain.txt`; not counted above.

**Verdict.** Android: **A1**, on this emulator and WebView. A port the page hands to our worker carries every frame
exact and in order, and a main thread held 50 ms at a time does not move its arrivals (p50 within 0.1 ms, p95 within
3.1 ms), while the port kept on the main thread and the listener wait for it (+22 to +25 ms p50, p95 near 48 ms). The
prediction stands; the refutation (held p50 more than 10 ms above idle) did not occur. iOS: **I2**, on both
simulators. Our worker's open scheme response receives every frame exact and in order, but a held main thread delays it
about as much as `evaluateJavaScript` (+20 to +24 ms p50 against +21 to +28, p95 near 50 ms): none of the ways tried reaches our
worker past the page's main thread on iOS. The prediction stands; why (the worker's load passing the main thread) is
*theory*, not read at a WebKit commit. The hold held in every run (the main-thread arms' p95 rose 35–48 ms).
The loopback WebSocket from our worker does not change it: it opens, carries every frame exact and in order, and a held
main thread delays it as much as the other two (+18 to +27 ms p50 on both runtimes, against +21 to +28 for
`eval-main`): **I2** for the socket as well, its prediction standing, the refutation (held p50 within 10 ms of idle)
not met. Why is *theory* (a worker's WebSocket bridged through the web process's main thread), not read at a commit.
The stream read into one buffer (from `e8252e59f`) leaves `scheme-worker`'s idle frame p50 at 7.37 and 6.02 ms against
6.67 and 7.35 before: no change this one run per version can tell.

**Scope.** One counted run per system and arm set; an emulator and simulators on shared runners, so these order the
arms and give no phone figure; one WebView (133) and two iOS runtimes, 18.6 and 26.2. Not run on iOS: WebTransport
from our worker (absent there in a worker on both runtimes; present on the page from 26.4, §7.2's K-f row), and the
socket on a phone, where a held main thread may weigh differently.

## For the owner, in plain words

On Android the network part of the app can hand our page a private pipe, and the page can pass that pipe straight to
the background worker that handles frames. We tried it on an Android emulator: every frame and every tap-sized message
arrived intact and in order, and when we kept the page's main thread busy for 50 ms at a time the pipe to the worker
did not slow at all, while the two ways that go through the main thread were held up by about 25 ms on average. So on
Android the frames can skip the busy part of the page. On iPhone there is no such pipe; the closest thing, a download
the worker keeps open from the app, worked and was exact, but it was held up by a busy main thread just as much as the
plain way. We then tried the last way left on iPhone, a local network socket the app opens and the worker dials
directly: it worked too, every frame intact and in order, but it was held up by the busy main thread just as much
(about 18 to 27 ms on average, like the others). So on iPhone, every way we can try today makes frames wait for the
page's main thread; the newer iPhone systems' WebTransport is not available inside the worker on the two systems we
ran. These are emulator and simulator results: they say which way is better, not how fast a phone is.
