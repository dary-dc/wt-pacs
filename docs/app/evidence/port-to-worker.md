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
| **I1** on iOS our worker's fetch of a scheme-handler response kept open receives each frame as pushed, and a held main thread does not move it | a route to the worker with no main thread on iOS |
| **I2** the response is held until it ends, or its chunks wait for the main thread | none of the ways tried reaches the worker past the main thread on iOS; WebKit offers no message port to a native part (§7.2) |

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

## Protocol

**The shells**, no new one: the `channels` visit of `lab/viewer-shell/android` (`Channels.kt`) and
`lab/viewer-shell/ios` (`Channels.swift`), the page `lab/viewer-shell/channels/` served from the app as the viewer is.
The workflow `.github/workflows/port-to-worker.yml` runs on a push to its branch.

**Arms.** Android: `port-worker`, a `createWebMessageChannel` port posted to the page and transferred by it to our
worker; `port-main`, a second port kept on the main thread, each message passed on to the worker, its buffer
transferred; `listener`, the control, an `addWebMessageListener` object (main thread only, §7.2) answered by its
`JavaScriptReplyProxy`, passed on the same way. The page also reports whether the listener's object exists in the worker.
iOS: `scheme-worker`, our worker's `fetch` of `/channels/stream`, a `WKURLSchemeHandler` response kept open, each frame
pushed with `didReceive`, length-prefixed; `eval-main`, `callAsyncJavaScript` with the frame as base64, decoded on
the main thread and passed on.

**Sizes.** 11 B, a gesture (`{show: i}`, §7.4), and 1 210 937 B, the mean coded `dbts_a1` frame (67 812 443 B over 56
frames, [`resources-by-route.md`](resources-by-route.md) §The fixtures). Each message: block and sequence as two
little-endian u32, then byte *i* = (*i* + 7·block + 13·sequence) mod 256.

**Loads.** The main thread idle, or held: a loop of 50 ms busy, then a `setTimeout(0)` yield (4 ms at the timer's
clamp, *theory*), set by `evaluateJavascript` before each block and settled before its first message.

**Order.** `schedule.py`, seed 20261225: 20 rounds; in each, the four cells (load × size) in a seeded order, and in each
cell every arm once, in a seeded order. A block: 10 messages 70 ms apart, sent from the app's main thread, then 300 ms.

**Read.** The worker stamps each arrival with `performance.now()` before it checks the bytes. The app's clock
(`System.nanoTime`, `CACurrentMediaTime`) and the worker's are joined by 30 pings over the direct path before and 30
after the blocks (the port to the worker; the stream and a `fetch` back): offset = worker time − the ping's
midpoint, at the ping with the least round trip. A latency is arrival − offset − send, in ms; its error is the
same constant in every arm, at most half that round trip, so it orders the arms and its absolute value is *derived*.
Per cell and arm: messages sent, arrived, exact, in order; p50 and p95 latency (nearest rank). `read.py` gives them.

**Limits.** Emulator `system-images;android-36;google_apis;x86_64` with the WebView it ships (the run records its
version), on `ubuntu-24.04`; the simulators on `macos-15`; one run each. No phone, no time quoted as a phone's.
