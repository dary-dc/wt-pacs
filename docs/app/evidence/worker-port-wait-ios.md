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

**Run 51876902973** at `ed81b47bd` (the protocol as amended, pushed in that commit before the run), 3 rounds, iOS 26.2,
26.4 and 26.5 on iPhone 16 (no iOS 27 runtime on the runner), WebKit builds as in the setup run; 27 visits, every one
answered, no miss. Raw rows and the reader's output: [`worker-port-wait-ios/51876902973/`](worker-port-wait-ios/51876902973/)
(`rows.jsonl`, `read.txt`, `webkit.txt`, `toolchain.txt`). *Measured*, ms a turn, the median of the rounds [their range]:

| runtime | phase | kind | port | page | nested | port − page | noise | beyond |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26.2 | idle | ask | 0.57 [0.44–0.60] | 0.14 [0.10–0.14] | 0.04 [0.02–0.04] | 0.43 | 0.16 | yes |
| 26.2 | idle | frame | 3.61 [3.52–4.06] | 2.97 [2.80–3.20] | 2.81 [2.46–2.88] | 0.64 | 0.54 | yes |
| 26.2 | scrolled | ask | 1.08 [0.78–1.10] | 0.26 [0.16–0.43] | 0.02 [0.02–0.06] | 0.82 | 0.32 | yes |
| 26.2 | scrolled | frame | 4.49 [3.98–5.40] | 3.23 [2.99–3.28] | 2.32 [2.05–2.38] | 1.26 | 1.42 | no |
| 26.4 | idle | ask | 0.48 [0.45–4.50] | 0.15 [0.12–0.17] | 0.03 [0.02–0.04] | 0.33 | 4.05 | no |
| 26.4 | idle | frame | 4.00 [3.68–4.62] | 3.37 [3.27–3.81] | 2.68 [2.61–2.95] | 0.63 | 0.94 | no |
| 26.4 | scrolled | ask | 0.76 [0.55–0.87] | 0.25 [0.19–0.26] | 0.04 [0.03–0.04] | 0.51 | 0.32 | yes |
| 26.4 | scrolled | frame | 4.86 [3.71–9.34] | 3.59 [3.41–3.59] | 2.56 [2.52–2.72] | 1.27 | 5.63 | no |
| 26.5 | idle | ask | 0.44 [0.37–0.66] | 0.14 [0.12–0.16] | 0.04 [0.03–0.04] | 0.30 | 0.29 | yes |
| 26.5 | idle | frame | 4.19 [3.53–9.08] | 3.20 [2.89–3.23] | 2.85 [2.38–3.06] | 0.99 | 5.55 | no |
| 26.5 | scrolled | ask | 1.02 [0.44–4.88] | 0.19 [0.18–0.20] | 0.02 [0.02–0.04] | 0.83 | 4.44 | no |
| 26.5 | scrolled | frame | 4.55 [4.50–9.93] | 3.52 [3.18–3.61] | 2.77 [2.75–2.88] | 1.03 | 5.43 | no |

* **Order** (*measured*): the port's turn was longer than the page's in every one of the 36 pairs of a round, runtime,
  phase and kind, and the nested join's shortest in every cell. Only the port had a round about twice its median or more, in five of
  its twelve cells; the page's widest range was 0.54 ms.
* **Size** (*measured*, simulators): the port adds 0.30–0.83 ms to an ask turn and 0.63–1.27 ms to a frame turn over the
  page's join, two to four and a half times the page's own ask turn; about half each per message (*derived*). A frame turn's
  2.3–3.6 ms through every join is mostly the transfer of 1.2 MB, which the port does not change.
* **Scroll stand-in** (*measured*): it lengthens the port's ask turn by 0.3–0.6 ms and the page's by at most 0.12 ms; the
  nested join, which never takes the main thread (§Theory), not at all.
* Phases ran 1.1–7.0 s; the page reported `crossOriginIsolated` false in every visit.

## Verdict

**By the rule registered: no difference beyond noise.** Frame turns passed the noise in one cell of six (26.2 at rest),
not in both phases on two runtimes. The rule's noise is the widest round range of either arm, and the port's own
occasional rounds of twice its median widened it: the port is slower in every pair, and more variable, but by under 1.3 ms a frame
turn, inside its own spread.

**Nothing changes in the viewer**, for three reasons: the registered outcome; the size, under 1.3 ms a frame turn
against a frame every 33 ms at 30 frames a second, on simulators whose times are no phone's; and the fix would be a new
topology of our workers (the view worker nested in the downloader, or every frame relayed by the page), a structural
change with a reviewed design, not one to make for a simulator's millisecond. *Not measured:* a phone's port, and the
viewer's own per-frame wait. If a phone sitting times the viewer's frames, the port's share is the question to carry; on
WebKit `main` the direct path (§Theory) would remove it, in a release not yet shipped.

Scope: three iOS 26 simulators on one shared Mac runner, the Mac's processor; a page of two workers, not the viewer; the
scroll scripted and its hold a stand-in; one run of three rounds. No time here is a phone's.

## For the owner, in plain words

Our viewer's background workers pass each picture, and the small messages about it, through a "message channel". On
iPhones the browser engine in the shipped iOS 26 builds sends every such message past the page's main thread and asks a
second process before handing it over; WebKit's newest code has a shortcut, but no iOS release has it yet. Measured on
the iPhone simulators, that detour is real and consistent: a message channel was slower than the alternatives every
single time. But it is small, about half a millisecond to a millisecond per round trip, while a picture arrives every 33
milliseconds, and by the test agreed before the run it was not larger than the channel's own jitter for pictures. So
nothing changes in the viewer. Changing how our workers are wired together to save it would be a structural change for a
gain too small to matter on a simulator; if a test on a real iPhone ever shows the viewer waiting on pictures, this is
one place to look.
