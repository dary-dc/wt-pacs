# The leanest link iOS allows: does any way reach our worker past the page's main thread?

*Opened 2026-12-25 by the queue's worker session, at the coordinating session's brief. Protocol below pushed before the
first counted run (§Results cites its commit). Behaviour only: the hosts are iOS simulators on GitHub's runners; they
order the arms and give no phone figure. No iPhone and no Mac is at hand; iOS rests on WebKit's source and the runners.*

## The decision

The route wanted is our page kept whole with only the transport native, so the link between the app and the page has
to be as good as one can be, judged by its total. [`port-to-worker.md`](port-to-worker.md) found on two simulators that
the three ways tried (our worker's scheme response kept open, its loopback WebSocket, `evaluateJavaScript`) all wait
for the page's main thread (I2), and [`ways-into-an-app.md`](ways-into-an-app.md) that no public way shares memory on
iOS (O133). This page asks what is left.

| outcome | what it leads to |
| --- | --- |
| **L1** a way reaches our worker without the page's main thread (held − idle p50 within 10 ms of zero), or with fewer copies than the scheme | it leads on the iPhone |
| **L2** none does | the scheme or the loopback leads, with its delay under **our viewer's own** main-thread load stated |

## What WebKit's source says (*theory*)

WebKit at `d8e21fca1191590f19ad135448892b63e175a221` (`main`, read 2026-12-25 by this session). Quoted verbatim.

**S1. The app's main thread cannot be left out of the scheme.** `WKURLSchemeTask`'s methods may be called from any
thread, and each is run on the app's main run loop while the caller waits
(`Source/WebKit/UIProcess/API/Cocoa/WKURLSchemeTask.mm`):

```
static WebKit::WebURLSchemeTask::ExceptionType getExceptionTypeFromMainRunLoop(Function<WebKit::WebURLSchemeTask::ExceptionType ()>&& function)
{
    WebKit::WebURLSchemeTask::ExceptionType exceptionType;
    callOnMainRunLoopAndWait([function = WTF::move(function), &exceptionType] {
```

and `- (void)didReceiveData:(NSData *)data` goes through it. On that thread the bytes leave for the web process as one
message (`Source/WebKit/UIProcess/WebURLSchemeTask.cpp`): `ASSERT(RunLoop::isMain());` …
`m_process->send(Messages::WebPage::URLSchemeTaskDidReceiveData(m_urlSchemeHandler->identifier(), m_resourceLoaderID, WTF::move(buffer)), *m_webPageID);`

**S2. Every worker's load runs on a document's main thread.** A worker's `fetch` is a `WorkerThreadableLoader`, whose
bridge starts the real load on the main thread (`Source/WebCore/loader/WorkerThreadableLoader.cpp`):

```
    protect(m_loaderProxy)->postTaskToLoader([this, protectedThis = Ref { *this }, request = WTF::move(request).isolatedCopy(), …](ScriptExecutionContext& context) mutable {
        RELEASE_ASSERT(isMainThread());
        assertIsMainThread();
        Ref document = downcast<Document>(context);
```

and every piece of the body comes back the same way: `void WorkerThreadableLoader::MainThreadBridge::didReceiveData(const SharedBuffer& data)`
`{` `assertIsMainThread();` `ScriptExecutionContext::postTaskForModeToWorkerOrWorklet(m_contextIdentifier, …`.

* *Nested worker*: its loader is its parent's (`Source/WebCore/workers/WorkerMessagingProxy.cpp`): `if (is<Document>(context))`
  `return context.identifier();` `return protect(downcast<WorkerGlobalScope>(context).thread()->workerLoaderProxy())->loaderContextIdentifier();`,
  so the page's document, on the page's main thread.
* *Shared and service worker*: `SharedWorkerThreadProxy::postTaskToLoader` and `ServiceWorkerThreadProxy::postTaskToLoader`
  are both `callOnMainThread([task = WTF::move(task), …] () mutable {` `task.performTask(…m_document.get());`: the main
  thread of the process that hosts them, which is the page's own when it can be
  (`Source/WebKit/UIProcess/WebProcessPool.cpp`): `// Prioritize the requesting WebProcess for running the service worker.`
  `if (!remoteWorkerProcessProxy && !s_useSeparateServiceWorkerProcess && requestingProcess && …)`, the same site, data
  store and cross-origin mode required.

**S3. A worker's WebSocket is the same.** `void WorkerThreadableWebSocketChannel::Peer::didReceiveBinaryData(Vector<uint8_t>&& binaryData)`
`{` `ASSERT(isMainThread());` … `ScriptExecutionContext::postTaskForModeToWorkerOrWorklet(m_workerContextIdentifier, …`
(`Source/WebCore/Modules/websockets/WorkerThreadableWebSocketChannel.cpp`).

**S6. Our worker's own WebTransport is the same** (read after the first setup run found `WebTransport` defined in the
worker on iOS 26.5): `void WorkerWebTransportSession::streamReceiveBytes(WebTransportStreamIdentifier identifier, std::span<const uint8_t> data, bool withFin, std::optional<Exception>&& exception)`
`{` `ASSERT(RunLoop::isMain());` `ScriptExecutionContext::postTaskTo(m_contextID, [identifier, data = Vector<uint8_t> { data }, …`
(`Source/WebCore/Modules/webtransport/WorkerWebTransportSession.cpp`): each piece of a stream reaches the worker
through the web process's main thread, copied into a `Vector`. So the bar, the page's own WebTransport, waits for the
page's main thread in a worker on iOS as the scheme does.

**S4. iOS 27's named buffer** is read on the page's main thread, as a string ([`ways-into-an-app.md`](ways-into-an-app.md)
§5.3, O84–O87): no way past it either. No runner has had iOS 27 (`features-by-route/probe.md`); this run lists the
runtimes again.

**S5. A file the app writes and the worker reads** is taken only if the reading of every way to share or pass a frame (queued) finds it
promised; not read here (§Not done).

*Derived from S1–S3:* on iOS every way a native part can hand bytes to our worker passes **two** main threads, the
app's (S1, scheme only) and the page's web process's (S2, S3), whatever kind of worker reads them, unless a shared or
service worker lands in another process. That is why I2 held; the run below tests it for each kind and shape.

**Copies on the scheme path**, counted from the code where read, *theory*: the app's `Data` (ours, one copy when the
frame is assembled from QUIC); into the IPC message to the web process (`send`, the encoding not read: *not traced*);
the body's chunk handed to the worker as a `Uint8Array` (*not traced*); our reader's copy into one buffer of the frame's
length (`frames.js`, ours). The page's own WebTransport also crosses from WebKit's network process to the web process
(not read here); what the scheme adds to it is the app's hop (S1) and its message.

## Predictions (*theory*, before the run)

| | arm or check | prediction | refuted if |
| --- | --- | --- | --- |
| P1 | `scheme-each`, `scheme-pieces`, `scheme-offmain` | delayed by the held page as `scheme-worker` is (S2) | held − idle p50 within 10 ms of zero |
| P2 | `nested-worker` | delayed (its loader is the page's document, S2) | as P1 |
| P3 | `shared-worker` | starts, and is delayed (hosted in the page's process, S2) | as P1, or it does not start |
| P4 | service worker on the app's scheme | refused at registration (*theory*, not read: WebKit's service workers on custom schemes) | it registers |
| P5 | `scheme-offmain` | no exception, every message exact (S1 hops it) | an exception or a miss |
| P6 | `scheme-each` idle | slower than `scheme-worker` idle at the frame (a request turnaround a frame) | idle p50 not above |
| P7 | the https page | isolated (as `ios-shell.md` i1b); the app's scheme refused from the page and from our worker | the probe reaches the app |
| P9 | our worker's own WebTransport (iOS 26.4 and up), *added 2026-12-25 after the first setup run* | its round trip delayed by the held page (S6) | held − idle p50 within 10 ms of zero |
| P8 | our viewer while a reader scrolls | its main thread's longest hold under 50 ms, so a frame waits less than the 50 ms trial's | any hold over 50 ms |

## Protocol

**The shell**, no new one: `lab/viewer-shell/ios` (`Shell.swift`, `Channels.swift`), driven by `lab/viewer-shell/ios/lean.sh`,
the workflow `.github/workflows/link-iphone-lean.yml` on a push to `claude/link-iphone-lean`, on `macos-26` with its
newest Xcode, on every iOS 26 simulator runtime it has (*amended after the second setup run*, where the product's
viewer never painted on 26.2: the oldest and newest before), and iOS 27 if it has one; iPhone 16.

**1. The lean channels visit**, once per runtime: `port-to-worker.md`'s protocol as written (sizes, message, loads,
seeded order, read, `read.py`), with seven arms (`schedule.py ios-lean`, seed 20261225, 20 rounds, 560 blocks):

* `scheme-worker`, as there: one response kept open, each frame one `didReceive`;
* `scheme-pieces`, the same, each frame in 64 KiB `didReceive`s;
* `scheme-offmain`, the same, `didReceive` called from a serial queue of the app's own;
* `scheme-each`, one response a frame: our worker asks `/channels/next`, the app answers it with the next message whole;
* `nested-worker`, a dedicated worker our worker starts, on its own response kept open;
* `shared-worker`, a `SharedWorker` the page starts and hands to our worker, on its own response kept open;
* `eval-main`, the control, as there.

The nested and shared workers stamp arrivals on their own clocks; our worker moves them onto its own by the difference
of the two `performance.timeOrigin`s (*theory*: both are read from the same wall clock; the idle latency against
`scheme-worker` shows a gross error). The page also tries to register a service worker and reports the error.
Pings join the clocks over `scheme-worker`'s stream, as before.

**2. The https visit**, `ROUNDS` times per runtime: the page `https.html` served by the runner over https
(`lab/devices/ios-shell-probe/serve.py`, COOP and COEP), its certificate from a throwaway CA the simulator and the
app trust. The page and our worker each `fetch('viewer://app/channels/probe')`; the app answers with
`Access-Control-Allow-Origin: *` and `Cross-Origin-Resource-Policy: cross-origin` and records each request it saw. Read:
`crossOriginIsolated`, each fetch's status or error, the requests the app saw.

**2b. The WebTransport visit** (*added 2026-12-25 after the first setup run, before the counted run*), once per
runtime after the channels visit: the page `wt.html` served by the runner over https, no isolation; our worker opens
a WebTransport session to `lab/devices/features-probe/wt_server.py --max-sessions` on the runner (the same
certificate; the flag *amended after the second setup run*, whose session closed after the client's settings, as
`features-by-route/probe.md` found Network.framework waits for that setting) and asks N bytes
on a new bidirectional stream (a big-endian u64), reading them back and checking byte *i* = *i* mod 251; 20 rounds, in
each the four cells (load × size, the sizes of 1) in a seeded order (Park–Miller, seed 20261225), each cell 10 asks
70 ms apart, the page's main thread idle or held as in 1. Read: the round trip on our worker's clock alone, p50 and p95
per cell, so no clock is joined. Where `WebTransport` is undefined the visit reports it.

The https visit runs the page twice (*amended after the first setup run*): under `/iso/` with COOP and COEP, and
without them, so a refusal by the embedder policy is told from one by the scheme; the page also starts a
`SharedWorker` that makes the same fetch. The lean visit's shared worker reports its `error` event, and our worker
waits 15 s for it (5 s before).

**3. The load visit**, `ROUNDS` times per runtime, interleaved with 2: the product's viewer page
(`?preset=on-demand&client=app`, the `dbts_a1` demo series, the `app` client over the scheme, `LINK=scheme`; the
`client=app` *amended after the third setup run*: without it the page took `ws` where it has no WebTransport, 26.2), after its first
paint, three phases of 5 s, each after 4 s of rest (*amended after the first setup run*, where the idle phase after
the slider's showed its backlog; 3 s once before), in a seeded order (`random.Random(20261225 + round·10 + runtime index)`): `idle`;
`wheel`, a wheel event on the view every 16 ms, a slice each, turning at the ends; `slider`, the slice slider moved one
slice every 16 ms. A loop of `MessageChannel` posts on the page's main thread records every turn (*corrected 2026-12-26*:
the loop times the channel's own deliveries as well as the thread, §Results 3); a gap between two
turns over 4 ms is kept whole; the viewer's status line is kept at each phase's start and end (*amended after the
second setup run*). `lean_read.py` gives per phase: the share of time held, the **mean wait** of a task
posted at a moment chosen at random (Σ g² / 2·span, *derived*), the gaps' p95 and maximum, how many over 16 and 50 ms,
and `requestAnimationFrame`'s interval p50 and p95. The events are dispatched by script, not by a finger: the
browser's own touch handling is not in them (a limit).

**Mutants** (`lab/viewer-shell/channels/frames_test.mjs`, run in the container): the reader fed a framed stream cut at
seeded boundaries, a third of them 1 to 6 bytes; a byte flipped in flight, a length one short, and the header read at
four bytes must each be caught. `lean_read_test.py` for the reading.

**Limits.** Simulators on a shared runner: behaviour and order only; one counted run; the simulator's web process runs
on the Mac's processor, so a phone's main thread may be held longer by the same viewer; scripted events.

## Setup runs

* `51817641620` at `17f9926fb`, every visit once (rows: [`lab/viewer-shell/channels/runs/setup-17f9926fb/`](../../../lab/viewer-shell/channels/runs/setup-17f9926fb/)):
  the six lean arms on the scheme delivered every message exact and in order on iOS 26.2 and 26.5; the shared worker
  never answered; `navigator.serviceWorker` undefined; the https probe refused from page and worker with no request
  reaching the app; the load visit painted on 26.5 only. Not counted.

* `51822977135` at `919d16cbc`, no channels visit (rows: [`lab/viewer-shell/channels/runs/setup-919d16cbc/`](../../../lab/viewer-shell/channels/runs/setup-919d16cbc/)):
  the https page refused the scheme with and without isolation, from the page, our worker and a shared worker, no
  request reaching the app; `WebTransport` undefined in the worker on 26.2; on 26.5 the session failed
  (`WebTransportError`, the server's log: the client's settings, then its stream reset); the load visit painted on
  26.5 only, its idle phase held more than its scrolling ones. Not counted.

* `51826799976` at `43b065f21`, no channels visit, iOS 26.2, 26.4 and 26.5 (rows: [`lab/viewer-shell/channels/runs/setup-43b065f21/`](../../../lab/viewer-shell/channels/runs/setup-43b065f21/)):
  the WebTransport visit ran on 26.4 and 26.5, every ask exact; the load visit failed on 26.2 because the page chose
  the `ws` client (no WebTransport on the page there), fixed by naming the client. Not counted.

## Results (*measured*, 2026-12-25, behaviour only)

Protocol pushed at `ff71f3559`, amended at `a507aea68`, `b6ecf9e51` and `5e6cabfa5`, all before the counted run: run
`51834414809` at `d16cf92cb`, `macos-26`, Xcode 26.6 (iOS SDK 26.5), iPhone 16 simulators on **iOS 26.2, 26.4 and
26.5**; no iOS 27 runtime on the runner. Raw rows: [`lab/viewer-shell/channels/runs/51834414809/`](../../../lab/viewer-shell/channels/runs/51834414809/),
read by `read.py` (channels) and `lean_read.py` (the rest). The `frames_test.mjs` mutants were each caught.

**1. The lean channels visit.** Every message of the six arms that started arrived, exact, in order: 4 800 of 4 800
on each runtime (200 a cell). Least round trip of the clocks' join 0.71, 0.87 and 1.11 ms; drift 0.74, 0.42 and
2.02 ms. The shared worker never started on the app's scheme (its `error` event: "Error: Script error."), so its 800
messages a runtime reached nothing; `navigator.serviceWorker` is undefined on all three; the page is not isolated.
*Checked 2026-12-26, after §3's correction:* no `MessageChannel` holds or times anything in this visit or in 2b. The
held load is a 50 ms busy loop rescheduled by `setTimeout` (`channels/page.js` `hold`, `wt.js` the same); arrivals are
stamped on our worker's clock, joined to the app's by pings over `scheme-worker`'s stream (`/channels/pong`), the
nested worker's moved by its `timeOrigin`; `eval-main` reaches our worker by the dedicated worker's own `postMessage`,
not a port (that it does not take the ports' route is *theory*, not read). The one `MessagePort`, the shared worker's,
never started. Latency p50 in ms, idle → held (held − idle):

| arm, gesture (11 B) | iOS 26.2 | iOS 26.4 | iOS 26.5 |
| --- | --- | --- | --- |
| `scheme-worker` | 1.1 → 19.7 (+18.6) | 1.2 → 25.6 (+24.4) | 1.0 → 25.9 (+24.9) |
| `scheme-pieces` | 1.1 → 20.3 (+19.2) | 1.2 → 30.1 (+28.9) | 0.9 → 28.6 (+27.6) |
| `scheme-offmain` | 1.2 → 21.9 (+20.7) | 1.3 → 30.3 (+29.0) | 0.9 → 27.6 (+26.7) |
| `scheme-each` | 1.7 → 36.5 (+34.8) | 1.8 → 30.3 (+28.5) | 1.5 → 29.1 (+27.6) |
| `nested-worker` | 1.4 → 20.7 (+19.3) | 1.7 → 29.3 (+27.6) | 1.0 → 27.9 (+26.8) |
| `eval-main` | 1.5 → 25.0 (+23.6) | 1.8 → 28.2 (+26.5) | 1.2 → 26.8 (+25.6) |

| arm, frame (1 210 937 B) | iOS 26.2 | iOS 26.4 | iOS 26.5 |
| --- | --- | --- | --- |
| `scheme-worker` | 8.1 → 37.3 (+29.2) | 8.7 → 36.7 (+28.0) | 7.7 → 34.8 (+27.2) |
| `scheme-pieces` | 8.5 → 39.5 (+31.0) | **82.1** → 112.0 (+29.9) | **81.8** → 110.9 (+29.1) |
| `scheme-offmain` | 9.5 → 35.4 (+25.9) | 9.0 → 35.0 (+26.0) | 8.5 → 32.2 (+23.7) |
| `scheme-each` | **2.4** → 42.7 (+40.2) | **2.9** → 37.6 (+34.7) | **2.4** → 35.9 (+33.5) |
| `nested-worker` | 8.0 → 37.2 (+29.2) | 9.9 → 38.1 (+28.1) | 9.7 → 33.4 (+23.7) |
| `eval-main` | 7.8 → 38.3 (+30.4) | 7.7 → 37.0 (+29.3) | 7.6 → 33.9 (+26.3) |

The 64 KiB pieces' p95 at the frame on 26.4 and 26.5 is 4.8 to 6.8 s (8.5 ms p50 and 20 ms p95 on 26.2): cut into
pieces, a frame stalls there. One response a frame delivers it in a third of the long response's time at idle
(2.4–2.9 against 7.7–8.7 ms p50), and waits longer than it under a held page.

**2. The https visit**, 3 rounds × 2 pages × 3 runtimes, 18 visits, the certificate trusted in each: the isolated page
is `crossOriginIsolated` and the plain one not; on both, the page's, our worker's and a shared worker's fetch of
`viewer://app/channels/probe` failed ("TypeError: Load failed") and **no request reached the app** in any visit. The
shared worker started on the https page (its fetch reported the error), unlike on the app's scheme.

**2b. The WebTransport visit.** 26.2: no `WebTransport` in the worker ("Can't find variable"). 26.4 and 26.5: our
worker's session opened; 26.5 answered all 800 asks exact; on 26.4 the session failed in round 11
(`WebTransportError`, then "InvalidStateError" for every later ask; 428 of 800 exact, the times from those). Round trip
p50 / p95, ms, on our worker's clock:

| | gesture idle | gesture held | held − idle p50 | frame idle | frame held | held − idle p50 |
| --- | --- | --- | --- | --- | --- | --- |
| iOS 26.4 | 10 / 329 | 82 / 264 | +72 | 416 / 8 365 | 752 / 9 980 | +336 |
| iOS 26.5 | 10 / 90 | 90 / 240 | +80 | 533 / 6 296 | 849 / 10 211 | +316 |

The frame's round trip is the stand-in server's (aioquic in Python on the runner), so only its held − idle speaks.

**3. The load visit**, 3 rounds a runtime, every visit painted (`client app`, the scheme; every frame received exact,
none not exact).

*Corrected 2026-12-26.* This section claimed that **our viewer held its main thread** 0.71–0.99 of a scripted scroll
and 0.19–0.68 at rest, with holds up to 476 ms, and the verdict derived from it a mean wait of 13 to 39 ms for a frame's
hop. That is wrong: the table times the probe, not the viewer. `docs/app/evidence/viewer-scroll-hold.md` (on `claude/viewer-scroll-hold-fix`, run 51860602448, the same load visit, three
iOS 26 simulators) ran an empty page with no script beside our viewer under two probes: the same `MessageChannel` loop
waited 0.02–0.67 of its time on the empty page, while a loop of messages the window posts to itself saw the main
thread free 0.98–1.00 there and 0.88–0.96 while our viewer scrolled, its own callbacks at most 2.4 % of a scroll
phase. By WebKit's source each port delivery waits on the networking process (*theory*, its §Theory). So the
`MessageChannel` loop's gaps below are the channel's waits plus the thread's, and none of them is our viewer's hold;
our viewer's hold is that page's to quote. Kept as run, per phase of 5 s, one value a round, the `MessageChannel`
loop's gaps:

| runtime | phase | the loop's mean wait, ms | the loop's share of time waiting | gaps over 50 ms | longest gap, ms | rAF p95, ms |
| --- | --- | --- | --- | --- | --- | --- |
| iOS 26.2 | idle | 20.7, 8.5, 8.4 | 0.38, 0.19, 0.19 | 11, 3, 2 | 267 | 23, 20, 19 |
| iOS 26.2 | wheel | 28.3, 38.8, 34.9 | 0.82, 0.95, 0.99 | 16, 20, 24 | 310 | 67, 80, 73 |
| iOS 26.2 | slider | 34.6, 18.6, 21.3 | 0.85, 0.86, 0.87 | 16, 14, 15 | 298 | 75, 63, 56 |
| iOS 26.4 | idle | 32.8, 21.1, 5.9 | 0.32, 0.34, 0.56 | 5, 5, 4 | 366 | 20, 25, 31 |
| iOS 26.4 | wheel | 13.3, 29.2, 39.2 | 0.72, 0.85, 0.98 | 15, 20, 34 | 266 | 42, 66, 105 |
| iOS 26.4 | slider | 32.2, 15.2, 21.1 | 0.84, 0.71, 0.92 | 15, 15, 14 | 383 | 66, 49, 53 |
| iOS 26.5 | idle | 9.2, 6.6, 31.3 | 0.68, 0.62, 0.35 | 3, 3, 5 | 382 | 39, 33, 20 |
| iOS 26.5 | wheel | 18.7, 28.6, 12.9 | 0.85, 0.97, 0.77 | 14, 23, 11 | 239 | 53, 70, 47 |
| iOS 26.5 | slider | 33.8, 15.0, 14.1 | 0.73, 0.72, 0.74 | 7, 16, 17 | 476 | 35, 53, 53 |

The idle phase read high (0.19–0.68) with nothing scrolled and nothing received (its status line's count unchanged):
the channel's waits, which the empty page shows too (above). The `requestAnimationFrame` column is the frame
callbacks' own interval, not the loop's gaps, taken with the loop running.

**The predictions.** P1 held for all three shapes (+18.6 to +40.2 ms). P2 held (+19.3 to +29.2). P3 **refuted**: the
shared worker does not start on the app's scheme; on the https page it starts but cannot reach the scheme. P4 held in
a stronger form: no `navigator.serviceWorker` at all. P5 held (no exception, every message exact). P6 **refuted**:
one response a frame is the quickest at idle for the frame. P7 held (isolated; the scheme refused, no request seen).
P9 held (+72 and +80 ms at the gesture). P8 is **not decided by this run** (*corrected 2026-12-26*; it read
"refuted, over 50 ms 7 to 34 times in 5 s, up to 476 ms", from the channel loop): under the window's own loop,
`viewer-scroll-hold.md` finds our viewer's main thread held over 50 ms 0 to 3 times a 5 s scroll phase, the longest 135 ms, so P8
is refuted there, by fewer and shorter holds.

**Verdict: L2, on these simulators.** No way tried reaches our worker without the page's main thread: three scheme
shapes, the app's `didReceive` off its main thread, a nested worker; a shared worker does not run on the scheme and a
service worker is not offered; an https page, isolated or not, cannot reach the app's scheme at all. None has fewer
copies than the scheme (S1–S3: the same path, with a hop more for `eval-main`'s base64). The bar itself waits:
our worker's own WebTransport is held by the page's main thread as the scheme is (P9, S6), so on iOS the scheme is not
behind the browser's own transport on this count. **The scheme leads** (with the loopback WebSocket level with it,
`port-to-worker.md`), one `didReceive` a frame and never in small pieces, and one response a frame worth its trial in
the product's carrier, where it was quickest at idle. **Its delay under our viewer's own load** (*corrected 2026-12-26*; it read "13 to 39 ms
on average, holds up to about half a second", from §3's channel loop, which timed the probe): by
`viewer-scroll-hold.md`'s window probe a task posted on our viewer's main thread waits 0.4–3.9 ms on average while a reader
scrolls, the longest hold 135 ms (*measured* there); that a frame's hop waits as such a task does is *theory*. On a
simulator whose processor is a Mac's.

**Scope.** One counted run; three iOS 26 runtimes on one runner; the simulator's times order the arms and give no
phone figure; the events scripted, not a finger; a stand-in WebTransport server; no iPhone, no iOS 27.

## What it changes

* The iPhone has no lean link to find among the ways tried: every one costs the page's main thread, and so does the
  page's own WebTransport in a worker. What decides the iPhone's link is then the main thread's load, not the link.
  *Corrected 2026-12-26*: this read "our viewer's own holds while scrolling (§3) are as long as the 50 ms trial's and
  longer"; `viewer-scroll-hold.md` finds them mostly shorter (free 0.88–0.96 of a scroll, at most 3 holds over 50 ms in 5 s).
* *Corrected 2026-12-26*: this read "our viewer holds its main thread for most of a scroll on the simulator", and
  queued its fix. `viewer-scroll-hold.md` ran it beside an empty page: the hold was the probe's `MessageChannel`, and nothing in
  the viewer's code is large enough to remove (its callbacks at most 2.4 % of a scroll). What it leaves open is
  whether our two workers' own `MessageChannel` (`View.dial`) pays the same wait for every frame on iOS: its page's.
* The lab shell's `Carrier` (`lab/viewer-shell/ios/Shell.swift`, which `client/transport/ts/app-session.ts` reads) already
  hands each record in one `didReceive`; nothing to change there for §1's pieces.

## Not done

* (5) the file the app writes and our worker reads: whether it is promised is the sharing reading's (queued); not tried.
* iOS 27's named buffer: no runtime on the runner (S4).
* WebTransport from an https page to a QUIC listener inside the app (by `serverCertificateHashes`, which WKWebView
  dials, `features-by-route/probe.md`): not tried; by S6 it would wait for the main thread too.

## For the owner, in plain words

We looked for a way on the iPhone to hand video frames from the app's own network code to the page's background
worker without going through the page's busy main thread. We read WebKit's code first: every way an app can hand
bytes to a page's worker on iOS (the app answering a request, a local socket, a nested or shared background worker),
and also the page's own WebTransport when a worker uses it, delivers each piece through the page's main thread. Then
we tried each on three iOS 26 simulators, with the main thread kept busy 50 ms at a time: every way delivered every
frame intact and in order, and every way was held up by about 20 to 40 ms when the main thread was busy, including
WebTransport. A shared worker does not even start on the app's own address, service workers are not offered, and a
page loaded from a real https address cannot reach the app's address at all. So on the iPhone the link we already
have (the app answering the worker's request) is as good as any, and as good as the browser's own transport on this
count; it should hand each frame in one piece, and one request per frame was quickest when the page was calm. What
really decides how fast frames reach the worker on iPhone is how busy our own viewer keeps its main thread: while
scrolling on the simulator it was free about nine tenths of the time, which would delay a frame by about a
millisecond on average, with a pause over 50 ms at most three times in five seconds. (We first wrote that
the viewer kept the main thread busy most of the time, with pauses up to half a second; that was our meter's fault,
not the viewer's: the message channel we timed it with is slow on iOS by itself, even on a blank page, as
`viewer-scroll-hold.md` shows.) The one thing left to check is whether our own two background workers, which talk
through such a channel, pay that slowness for every picture. These are simulator results: they compare the ways, they
do not say how fast an iPhone is.
