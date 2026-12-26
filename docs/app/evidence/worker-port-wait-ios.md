# Does each message between our two workers wait on WebKit's networking process on iOS?

Pre-registered 2026-12-26 by the session that builds the tools (one session: no separate advocate; the review is blind).
Found in [`viewer-scroll-hold.md`](viewer-scroll-hold.md) §Verdict: on the iOS simulators a `MessageChannel` loop on the
page waits longer than messages a window posts to itself, even on an empty page. Our viewer's workers talk over ports.

## The decision

| outcome | leads to |
| --- | --- |
| the port adds a wait per message that the page's join does not | a fix row: the simplest join of our workers that skips it, and what it removes |
| no difference beyond noise | nothing to change; said here |

## Theory, before the run

Sources read 2026-12-26 from WebKit's repository: `main` at `e3a486c029c5` and `safari-7626-branch` (the newest Safari
branch); the run records each runtime's WebKit build, and §Setup runs reads the branches those builds name.

* **A port posted from a worker goes to the main thread.** `Source/WebCore/dom/messageports/WorkerMessagePortChannelProvider.cpp`,
  both trees: "`callOnMainThread([message = WTF::move(message), remoteTarget]() mutable { MessagePortChannelProvider::singleton().postMessageToRemote(WTF::move(message), remoteTarget); });`".
* **A port's take asks the networking process, from the main thread**, even when the message never left the process.
  Same file: `takeAllMessagesForPort` runs "`callOnMainThread([weakThis = WeakPtr { *this }, workerThread = …`", then
  `Source/WebKit/WebProcess/WebCoreSupport/WebMessagePortChannelProvider.cpp` (`safari-7626-branch`):
  "`protect(networkProcessConnection())->sendWithAsyncReply(Messages::NetworkConnectionToWebProcess::TakeAllMessagesForPort { port }, …`",
  appending the in-process queue only in the reply ("`auto pendingMessages = std::exchange(iterator->value, { }); messages.appendVector(WTF::move(pendingMessages));`");
  a post to a port of this process is queued locally (`postMessageToRemote`: "`auto iterator = m_inProcessPortMessages.find(remoteTarget); … WebProcess::singleton().messagesAvailableForPort(remoteTarget);`").
  *Derived:* a message between two workers over a port takes the main thread at least three times (post, notice, take)
  and one round trip to the networking process before it is delivered.
* **`main` has a direct path that shipped branches lack.** `Source/WebCore/dom/messageports/MessagePortDirectDelivery.h`
  (`main`, "Copyright (C) 2026 Igalia S.L."): "Lets two ports in workers or worklets of this process post to each other
  without the main thread." `MessagePort.cpp` (`main`) gives it to every port of a worker: "`if (is<WorkerOrWorkletGlobalScope>(scriptExecutionContext)) m_directDelivery = MessagePortDirectDelivery::addPort(…)`".
  The file is absent (HTTP 404) on `safari-7622-branch` to `safari-7626-branch`, read 2026-12-26.
* **`Worker.postMessage` is a task of the receiver's own context.** `Source/WebCore/workers/WorkerMessagingProxy.cpp`
  (`safari-7626-branch`), a worker's post to its parent: "`ScriptExecutionContext::postTaskTo(*m_scriptExecutionContextIdentifier, …`",
  the parent's context: the page's main thread for a top-level worker, the parent worker's thread for a nested one. No
  other process. *Derived:* through the page, a message takes the main thread twice (received, relayed); a nested worker's
  messages take it never.

**What the viewer sends on ports, per frame** (read in `client/` at this branch's base). The decoders are workers of the
downloader; each sends its decoded frame to the view worker on its own port (`client/decode/decoder.js`
`toConsumer.postMessage(picture(…), transferOf(r.pixels))`, the port from `client/transport/downloader.js` `spawn`). The
downloader and the view worker share the link port (`client/view/view.js` `View.dial`): `cached` per frame from the
downloader, `ack` per frame and every `ask` and `want` from the view worker (`client/transport/consumer.js`). So each
frame shown is at least three port messages, one of them carrying the frame's pixels by transfer.

*Predicted:* P1, idle: the port's median wait exceeds the page's join by more than the noise for both kinds. P2, under
the scroll stand-in, the excess grows (the port needs the main thread more often). P3: the nested join waits least.
P1 fails: the shipped WebKit takes another path than the one read, or the networking process answers as fast as a task;
the earlier probe's gap is then not this one.

## Protocol

**The tools**, on `claude/worker-port-wait-ios` (from `claude/viewer-scroll-hold-fix`):
`.github/workflows/worker-port-wait-ios.yml` on a push to that branch, `macos-26`, the newest Xcode, every iOS 26 runtime
it has (iOS 27 if any), iPhone 16, each runtime's WebKit `CFBundleVersion` in `webkit.txt`; `lab/viewer-shell/ios/port-wait.sh`
builds the shell (`Shell.swift`, its `check` visit) around `lab/viewer-shell/port-wait/`, served on the app's scheme with
the product host's headers; read by `lab/viewer-shell/port_wait_read.py`.

**The page.** A sending worker and a receiving worker. *Amended after the first setup run* (one-way stamps read whole
milliseconds and two workers' clocks differed by 1 ms): the sender times **turns** on its own clock alone. A turn is one
message to the receiver and the receiver's reply on the same join, sent as soon as it lands; an ask turn sends a small
object, a frame turn 1 200 000 bytes moved by transfer, the reply small both times. 500 turns of each kind a phase, in 10
blocks of 50, each block's time over its 50 turns. *Derived:* a message's wait is about half a turn.

**Joins** (the arms): `port`, a `MessageChannel` with one end in each worker; `page`, each worker's `postMessage` to the
page, which relays it, the frame by transfer; `nested`, the receiver started by the sender, each to the other by
`postMessage`. Each once a round per runtime, in the order `random.Random(20261226 + round·10 + runtime index)`, 3 rounds;
one fresh launch of the app each.

**Phases**, after a `warm` phase that is not counted and 1 s of rest each: `idle`; `scrolled`, every 16 ms the page
scrolls itself 40 px, dispatches a wheel event and holds its main thread 1.3 ms, a stand-in for the viewer's measured hold
while scrolling (free about 0.92, `viewer-scroll-hold.md` §For the owner). Their order `random.Random(20261227 + round·10 +
runtime index)`, the same for each join of that round and runtime.

**Read**, per runtime, phase, kind and join: each round's median block over its 50 turns (ms a turn), and the median of
the rounds with their range. **Beyond noise**: the port's median of the rounds exceeds the page's by more than the larger
of 0.1 ms a turn and either arm's range of round medians. **Verdict**: the port adds a wait when frame turns are beyond
noise in both phases on at least two runtimes; else no difference. Every visit with no result, or short of a block, is a
miss and listed.

**Limits.** Simulators on a shared runner, the Mac's processor: behaviour and order only, no time here is a phone's. The
scroll is scripted and its hold a stand-in, not the viewer: a viewer's own wait is not measured here. The page's clock reads
whole milliseconds on the app's scheme (not cross-origin isolated, first setup run): a block of 50 turns is the unit, and a
turn's own spread is not read.

## Setup runs

* **51873345576** at `8e30b9d04`, one round, the first protocol (one-way stamps every 33 ms, 60 of each kind): iOS 26.2,
  26.4, 26.5 (no iOS 27); their WebKit builds `8623.1.14.10.9`, `8624.1.16.10.6`, `8624.2.5.10.4` (`webkit.txt`). Their
  branches by number (*derived*: the 8 of an iOS build read as the 7 of a branch's name), `safari-7623.1.14.10-branch`,
  `safari-7624.1.16.10-branch` and `safari-7624.2.5.10-branch`, read 2026-12-26: each has the take on the main thread and
  the networking process's reply quoted above, and none has `MessagePortDirectDelivery.h` (HTTP 404). Every visit
  answered, no miss. `crossOriginIsolated` false on the app's scheme and every wait a whole millisecond, nested waits of
  −1 ms (the two clocks' offset): the one-way stamp cannot resolve the question, so the page was amended (above). Read as
  behaviour only: the port's median wait was 0–2 ms over the page's at rest and 1–6.5 ms under the scroll stand-in.

## Results

## Verdict
