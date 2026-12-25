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

**S4. iOS 27's named buffer** is read on the page's main thread, as a string ([`ways-into-an-app.md`](ways-into-an-app.md)
§5.3, O84–O87): no way past it either. No runner has had iOS 27 (`features-by-route/probe.md`); this run lists the
runtimes again.

**S5. A file the app writes and the worker reads** is taken only if LINK-SHARE-OR-PASS's reading finds it promised;
not read here (§Not done).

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
| P8 | our viewer while a reader scrolls | its main thread's longest hold under 50 ms, so a frame waits less than the 50 ms trial's | any hold over 50 ms |

## Protocol

**The shell**, no new one: `lab/viewer-shell/ios` (`Shell.swift`, `Channels.swift`), driven by `lab/viewer-shell/ios/lean.sh`,
the workflow `.github/workflows/link-iphone-lean.yml` on a push to `claude/link-iphone-lean`, on `macos-26` with its
newest Xcode, on the oldest and the newest iOS 26 simulator runtime it has, and iOS 27 if it has one; iPhone 16.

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

**3. The load visit**, `ROUNDS` times per runtime, interleaved with 2: the product's viewer page
(`?preset=on-demand`, the `dbts_a1` demo series, the `app` client over the scheme, `LINK=scheme`), after its first
paint and 3 s, three phases of 5 s in a seeded order (`random.Random(20261225 + round·10 + runtime index)`): `idle`;
`wheel`, a wheel event on the view every 16 ms, a slice each, turning at the ends; `slider`, the slice slider moved one
slice every 16 ms. A loop of `MessageChannel` posts on the page's main thread records every turn; a gap between two
turns over 4 ms is kept whole. `lean_read.py` gives per phase: the share of time held, the **mean wait** of a task
posted at a moment chosen at random (Σ g² / 2·span, *derived*), the gaps' p95 and maximum, how many over 16 and 50 ms,
and `requestAnimationFrame`'s interval p50 and p95. The events are dispatched by script, not by a finger: the
browser's own touch handling is not in them (a limit).

**Mutants** (`lab/viewer-shell/channels/frames_test.mjs`, run in the container): the reader fed a framed stream cut at
seeded boundaries, a third of them 1 to 6 bytes; a byte flipped in flight, a length one short, and the header read at
four bytes must each be caught. `lean_read_test.py` for the reading.

**Limits.** Simulators on a shared runner: behaviour and order only; one counted run; the simulator's web process runs
on the Mac's processor, so a phone's main thread may be held longer by the same viewer; scripted events.

## Not done

* (5) the file the app writes and our worker reads: LINK-SHARE-OR-PASS's reading decides whether it is promised; it
  is not tried here.
