# Can the app-shell design exist on iOS? The probe on a simulator

**The decision.** [`app-shell-options.md`](https://github.com/dary-dc/wt-pacs/blob/fc261c2eb/docs/native/evidence/app-shell-options.md)
§8 recommends one design for phones: the browser client inside an app, served on the app's own scheme, reaching an
in-app QUIC relay over `ws://127.0.0.1`. §9.4 pre-registers iOS checks i1, i1b, i1c, i2 to i5, never run because they
need a Mac. This page runs them on a macOS runner's iOS simulator, as written there, and says per check how far a
simulator's answer reaches.

| outcome | leads to |
| --- | --- |
| i1 and i3 as expected | the design stands on iOS as §8 draws it: app-scheme page, `"timeout"` cine, loopback WebSocket; the device confirms |
| i1 as expected, i3 refused without `NSAllowsLocalNetworking`, opens with it | the same, with that key in the app's `Info.plist` |
| i3 refused with and without the key | the carrier becomes the app's scheme (i5); the client gains one file (§9.4 "What each outcome means") |
| i1 refuted (no isolation, or no shared memory through `WebAssembly.Memory`) | the client's start-up guard is relaxed on iOS (one line, §9.1); threaded decoders unavailable there |
| i1c's second arm refuted | a threaded decoder on iOS needs the page over https (i1b), where i4 blocks the loopback WebSocket: no threaded decoder in the iOS shell |
| i5 refuted | no streamed scheme carrier on iOS; only the WebSocket path remains |

*Written 2026-12-22 by one session, before the first counted run. Labels as in `CLAUDE.md`: **source** (quoted),
**theory**, **derived**, **measured** (behaviour on the simulator only), **not found**. Apple pages fetched
2026-12-22 through their documentation JSON.*

## What a simulator can answer (theory, from Apple's pages)

**A1** "Be aware that simulators run within Device Hub on your Mac and don’t replicate the performance or features of a
physical device. To verify that your app runs exactly as intended, run it on one or more physical devices."
(Xcode, *Running your app on simulated or physical devices*.)
**A2** "When running apps in a simulator in Device Hub, some hardware-specific features might not be available.
Frameworks that provide access to device-specific features also provide API to tell you when those features are
available. Call those APIs and handle the case where a feature isn’t available. To test the feature itself, run your
code on a physical device." (same page.)
**A3** "The simulator doesn’t support local network privacy.  Test your local network privacy behavior on a real device."
and "Traffic originating from WKWebView, SFSafariViewController, and Safari doesn’t require local network access."
(TN3179, *Understanding local network privacy*.)
**A4** "In iOS 17, iPadOS 17, and macOS 14, ATS no longer allows connections to IP addresses by default. Add individual
IP addresses and classless inter-domain routing (CIDR) ranges in the [NSExceptionDomains] dictionary." and "While ATS
doesn’t block local loads by default in newer versions of the OS, consider setting [NSAllowsLocalNetworking] to `YES`
as a declaration of intent" (*NSAllowsLocalNetworking*.)

Not found: an Apple page listing how the simulator's WebKit differs from a device's, or saying the simulator runtime
carries the same WebKit build as the device release of the same number. Every check below is engine behaviour
(headers, process model, mixed content, scheme handling, thread start), none a hardware feature A2 names, so
**theory:** the simulator answers each for its own runtime's WebKit, and by A1 a device must confirm before the design
is built. Per check:

| check | what it asks | the simulator answers it? |
| --- | --- | --- |
| i1 | app-scheme page with COOP + COEP: `crossOriginIsolated`, `SharedArrayBuffer`, shared `WebAssembly.Memory` to a worker, `Atomics.wait` | yes for the runtime's WebKit (engine logic); device owed (A1) |
| i1b | the same page over https from the network, default process pool | yes; the network process is software. The "network" here is the runner's own address (fixtures) |
| i1c | dav1d `simd-mt` (emscripten 3.1.74), two threads, without and with the global defined | yes; threads start on the Mac's cores, so **no speed** |
| i2 | i1b without the headers | yes |
| i3 | `ws://127.0.0.1` from the scheme page, without then with `NSAllowsLocalNetworking` | the mixed-content part yes; ATS on web content in the simulator: whether it matches a device, **not found** (A4 names no simulator); local network privacy: **not answerable** (A3), and by A3 not asked of WKWebView traffic anyway |
| i4 | the same from an https page | yes (WebCore's mixed-content check) |
| i5 | `WKURLSchemeTask` answering in pieces | yes, order only, no throughput |

*Not claimed:* speed, memory limits, background behaviour, any network change, anything on a device.

## Predictions (from §9.4, as written; E expected, R refutes)

| check | E | R |
| --- | --- | --- |
| i1 | `crossOriginIsolated` true, `typeof SharedArrayBuffer` `"undefined"`, the memory's buffer arrives shared (each side sees the other's write), `Atomics.wait` returns `"ok"` | `SharedArrayBuffer` present, `crossOriginIsolated` false, a `DataCloneError` on the post, a copy (a write not seen) or a `TypeError` from `Atomics.wait` |
| i1c, no global | no thread starts: `dav1d_open` with two threads fails (dav1d 1.5.4 `src/lib.c:282-285` returns an error when `pthread_create` does; emscripten 3.1.74 returns `EAGAIN` without the global, §9.1) | a thread starts: `dav1d_open` succeeds |
| i1c, global defined from i1's buffer before the glue | threads start: `dav1d_open` succeeds and the stream decodes (theory) | none starts |
| i1b | all three present: `crossOriginIsolated` true, `SharedArrayBuffer` `"function"`, shared memory as i1 | any absent |
| i2 | `crossOriginIsolated` false | true |
| i3 | opens (binary echo of 64 KiB and 4 MiB, sizes and bytes exact) | a mixed-content block or an ATS error; then with `NSAllowsLocalNetworking`, recorded |
| i4 | blocked | opens |
| i5 | chunks seen before the end | the body only at the end |

**Added here (theory, from A4), not in §9.4:** i3 without the key may be refused by ATS on iOS 17 and later ("no longer
allows connections to IP addresses by default"), or allowed ("doesn’t block local loads by default"): A4 says both, and
whether ATS covers a WebView's WebSocket is **not found**. Either answer is recorded; the run with the key decides the
design.

## Protocol

**The probe** (`lab/devices/ios-shell-probe/`): one `WKWebView` in the default configuration, filling the window; a
`WKURLSchemeHandler` for `probe://app/` serving the page's files, with COOP `same-origin` and COEP `require-corp` on
paths under `/iso/` and on no other; an in-app WebSocket echo on `127.0.0.1`, an ephemeral port (Network framework);
a script-message handler the page reports to. Two builds differ only in `Info.plist`: without and with
`NSAppTransportSecurity`/`NSAllowsLocalNetworking`. The https server is a Python process on the runner serving the same
files under the same `/iso/` rule, at a `.test` hostname mapped in the runner's hosts file to its own LAN address,
with a certificate from a throwaway CA added to the simulator's trust store (`simctl keychain add-root-cert`).

**How each check reads E or R** (`verdict.py`, rules fixed here):

* i1, i1b: `crossOriginIsolated`; `typeof SharedArrayBuffer`; the post (error name if thrown); the worker writes word 1
  and the page reads it; the page writes word 2, stores word 0 and notifies after the worker reports it is about to
  wait; the worker reports `Atomics.wait`'s return (3 s timeout) and word 2. "Shared" is both writes seen.
* i1c: the page loads the glue (`-sPTHREAD_POOL_SIZE=4` as `build.sh` builds it), calls `av1_open(2)`; a thread
  started is `av1_open` ≥ 0 (derived from `lib.c` above); then decodes the committed 64×64, 3-frame IVF.
* i3, i4: `new WebSocket` (an exception's name if thrown), `open` or `error`/`close` within 5 s, then the echoes.
* i5: the handler sends 8 pieces of 64 KiB and sends piece *k* + 1 only after the page reports, by script message, that
  it has read *k* pieces' bytes (10 s each). E: all pieces sent with no wait timing out. A body delivered only at the
  end stalls the first wait: R. No time is read.

**Fixtures.** One GitHub `macos-15` runner (arm64); the SDK of its default Xcode; one device type, iPhone 16, on two
simulator runtimes, iOS 18.6 and iOS 26.2 (the oldest and newest the runner listed on 2026-12-22, pilot run
`50932849286`); dav1d 1.5.4 `simd-mt` built by `client/decode/wasm/dav1d/build.sh` on an `ubuntu-24.04` runner in the
same workflow. **Limits:** a simulator, not a device (A1); the "network" page is served by the runner itself, at a
non-loopback address; the WebKit version is read from the user agent only.

**Order.** Three rounds; each round runs both runtimes, each the nine runs (i1, i1b, i1c-plain, i1c-global, i2, i3,
i3 with the key, i4, i5) in an order shuffled by Python's `random.Random(20261222 + round)`. A run that reports
nothing in 60 s is a row marked `timeout`, kept. Behaviour should not vary between rounds; any that does is reported.

Runs before this page's commit, and any run of a commit whose harness differs from it, are **pilots** and not counted;
the counted run is named below with its commit.

**Pilot, 2026-12-22, not counted** (run `50933844998`, commit `6e92df3bf`, one round). The three https checks never
loaded: TLS error -1200 on both runtimes, the throwaway CA not trusted (a harness fault). The harness then changed,
predictions and rules untouched: the app trusts the run's CA through its navigation delegate (`SecTrustSetAnchorCertificates`,
the outcome recorded as `trustEvaluated`); every row also records `isSecureContext`, the page's own COOP and COEP as a
same-origin `fetch` of its URL reads them back, uncaught errors, and in i1c each `Worker.postMessage` that throws. The
pilot's other rows are in the counted run's shape and are not quoted as results.

**Pilot 2, 2026-12-22, not counted** (run `50937221163`, commit `f9d93890e`, three rounds). The https checks failed
again on the CA: "“probe CA” certificate is not standards compliant … Multiple extensions with the same extension ID"
(`trustEvaluated`; the runner's `openssl -addext` added a second basic-constraints extension). The CA and the leaf are
now made from an explicit configuration with each extension once. No other change; the counted run is the next commit's.
Raw rows of both pilots: [`ios-shell/`](ios-shell/).

## Results

**Measured, behaviour only**, counted run `50941651719` at commit `d5f5e1215` (this page's protocol, pushed before it),
2026-12-22, 54 rows, no timeout and no miss: [`ios-shell/rows-d5f5e1215.jsonl`](ios-shell/rows-d5f5e1215.jsonl);
`python3 lab/devices/ios-shell-probe/verdict.py` on it gives the table. Every check gave **one outcome in all three rounds
on both runtimes**; the two runtimes agree on every check. Fixtures as above: iPhone 16 simulator, runtimes iOS 18.6 and
iOS 26.2, the app built against the iOS 18.5 SDK (Xcode 16.4) on a `macos-15` runner. The iOS 26.2 runtime's user agent
reads "iPhone OS 18_7", so the WebKit version is not read from it. *Scoped 2026-12-23*: iOS 18.6 is below the versions the
product assumes ([`../../CLIENTS.md`](../../CLIENTS.md) §Apple versions the product assumes); only iOS 26.2 speaks for a target.

| check | outcome on both runtimes, 3 of 3 | verdict |
| --- | --- | --- |
| i1 | `isSecureContext` true, COOP `same-origin` and COEP `require-corp` read back from the page's own URL, yet `crossOriginIsolated` **false**; `typeof SharedArrayBuffer` `"undefined"`; the shared `WebAssembly.Memory` is made (its buffer tags as `SharedArrayBuffer`) but posting it to a worker throws "DataCloneError: The object can not be cloned." | **R** |
| i1b | `crossOriginIsolated` true, `SharedArrayBuffer` `"function"`, the buffer arrives shared (each side sees the other's write), `Atomics.wait` `"ok"`, one waiter woken | E |
| i2 | `crossOriginIsolated` false (and the post throws `DataCloneError`) | E |
| i1c, no global | no thread starts, but not by the predicted path: the glue's four pool workers each throw `DataCloneError` on the memory's post, the module never becomes ready (20 s), `av1_open` is never reached | **R** by the rule (it reads `av1_open`); "no thread starts" holds |
| i1c, global defined | `typeof SharedArrayBuffer` `"function"` after the definition; the same four `DataCloneError`s, module never ready: **no thread starts** | **R** |
| i3 | opens from the scheme page without `NSAllowsLocalNetworking`; binary echoes of 64 KiB and 4 MiB come back exact | E |
| i3 with the key | the same | E |
| i4 | from an https page (trust `ok`, so the page loaded): no exception, the socket fires `error` before `open` | E |
| i5 | the page reads the 8 pieces one by one; the handler sent each only after the page had read the previous one; no wait timed out | E |

**What this changes (derived from the rows and §9.4's outcome table).** On these runtimes a page the app serves on its
own scheme is a secure context and can reach the in-app relay over `ws://127.0.0.1` (i3) with no ATS key, and the
scheme can stream (i5), but it is **not cross-origin isolated** and cannot share memory with a worker at all, not even
through `WebAssembly.Memory` (i1). The https page is isolated (i1b) but cannot open the loopback WebSocket (i4). So the
iOS shell gets **either the relay or shared memory, not both**: the design as §8 draws it runs on the app-served page
with the client's start-up guard relaxed (the `"timeout"` cine needs no shared memory, §9.1) and single-threaded
decoders only (the shipped builds are). A threaded decoder in the iOS shell is not available by the route §9.1 proposed
(defining the global, i1c), since the memory itself cannot be posted. The ATS reading of A4 did not bite: the loopback
WebSocket opened without the key on both runtimes.

**Why i1 differs from §9.1's reading** (theory, not traced; *traced 2026-12-24*, §Why the app's page shares no memory: isolation was the process's launch mode before WebKit `312800@main`, and §9.1 read a tag after it): §9.1 read `crossOriginIsolated` as following from a
trustworthy page with COOP and COEP; the rows show the scheme page has both and is still not isolated, so isolation in
WKWebView depends on something a scheme-handler response does not give, plausibly the network process's handling of the
navigation response (§9.1 already placed the `SharedArrayBuffer` global there). Which line decides it: not read.

**Scope.** Two simulator runtimes on one Mac, one device type; the "network" page served by the runner itself; no
speed, memory, background or network-change claim. By A1 a device must confirm before the design is built; what a
device could change is the engine build it carries (not found to differ) and ATS (not found).

## In plain words, for the owner

We built the smallest possible iPhone app that shows a web page, and ran it on Apple's iPhone simulator (two iOS
versions) on a rented Mac in GitHub's CI, three times over. Three things work as hoped: the page the app serves itself
can connect to the app's own network piece through a local WebSocket, without any special permission; the app can also
feed the page data piece by piece; and a page loaded from a real web server gets the "isolated" status with shared
memory. One thing does not work as the paper reading predicted: the page the app serves itself is never "isolated", even
with the right headers, and cannot share memory with its helper threads at all, not even by the WebAssembly route.
So on iPhone the app-served page can reach the QUIC part but cannot use shared memory, and the web-served page can use
shared memory but cannot reach the QUIC part. The viewer does not need shared memory today (its cine uses a timer and
its decoders are single-threaded), so the plan still works on iPhone if the start-up check stops requiring isolation;
what we lose there is any future multi-threaded decoder. This is a simulator, not a phone: a real iPhone should confirm
it before anything is built. **Owner's decision:** whether the client's start-up check may drop its isolation
requirement inside an iOS app, accepting single-threaded decoding there.

## Why the app's page shares no memory, and the ways round it (2026-12-24)

*Written 2026-12-24 by one session; nothing here is run. Labels as above. WebKit source read at three tags, fetched
from WebKit's public repository: `WebKit-7621.2.5.14.9` and `WebKit-7623.1.14.14.11` (the newest tags of the 7621 and
7623 branches) and `WebKit-7625.2.8.18.3` (`4d967f4ca`, the tag §9 of `app-shell-options.md` read). Files cited as
`<tag>:path:line`, the tag shortened to its branch (7621, 7623, 7625). Which iOS release carries which tag: **not
found** (no Apple or WebKit page maps them).*

**Scope first.** The product decodes today with up to three decoder workers of one thread each; none of that needs
shared memory, and it runs on the app's page (§Results, i1 with the guard relaxed). What the app's page loses is **one
frame decoded by several threads**.

### Why: isolation was a property of the process, not of the page

* **At 7621 and 7623 the page's `crossOriginIsolated` reads the web process's launch mode, not the page's headers**
  (derived): `return ScriptExecutionContext::crossOriginMode() == CrossOriginMode::Isolated;`
  (7623:`Source/WebCore/page/LocalDOMWindow.cpp:2001-2005`; the same at 7621:`…/LocalDOMWindow.cpp:1961-1965`). That mode
  is one value for the whole process, set at its launch (7623:`Source/WebCore/dom/ScriptExecutionContext.cpp:757-767`,
  from the launch parameters at 7623:`Source/WebKit/WebProcess/WebProcess.cpp:653`). A shared buffer or a shared
  `WebAssembly.Memory` is posted only when `JSC::Options::useSharedArrayBuffer()` is set
  (7623:`Source/WebCore/bindings/js/SerializedScriptValue.cpp:2048-2050`, `:2128-2129` for the memory), the same
  per-process switch. Both are set only in a process launched isolated, which only the network process's decision
  gives (§9.1 of `app-shell-options.md`: `NetworkResourceLoader.cpp:915-921`), and a load the app's handler answers
  never reaches the network process (§9.1, `WebLoaderStrategy.cpp:337-342`). So the app's page reads COOP and COEP
  (its document stores them) and still reads `crossOriginIsolated` false and gets `DataCloneError`: **exactly the
  counted rows of i1 on both runtimes** (derived: the rows match this code, and do not match 7625's below).
* **WebKit changed this on 2026-05-07**, commit `78c6c2fe52ea` ("Fix SharedArrayBuffer cloning and agent cluster IDs",
  `312800@main`, bug 313972; found by bisecting the first-parent history from `WebKit-7624.1.16` to `WebKit-7625.1.29`
  on that one function). From it the getter reads the page: `return document && document->crossOriginIsolated();`
  (7625:`LocalDOMWindow.cpp:2033-2036`), the main document's COOP being `SameOriginPlusCOEP`
  (7625:`Source/WebCore/dom/Document.cpp:8578-8583`). A companion commit `e871a6981d58` (2026-05-19, bug 313975)
  says: "WebAssembly.Memory serialization: gate on m_forStorage == Yes (throws DataCloneError) instead of on context.
  … align the isolation gate with SharedArrayBuffer (cross-origin-isolated or the useSharedArrayBuffer option)"
  (7625:`SerializedScriptValue.cpp:1326`, `:1413`). On a scheme response the document's COOP is obtained like any
  other (7625:`Source/WebCore/loader/DocumentLoader.cpp:922-923`, `FrameLoader.cpp:900-902`), since the handler's
  scheme counts as potentially trustworthy (7625:`Source/WebCore/page/SecurityOrigin.cpp:101-102`, read by
  `CrossOriginOpenerPolicy.cpp:245`). **Derived at 7625:** the app's page with COOP and COEP reads
  `crossOriginIsolated` true and can post a shared `WebAssembly.Memory` to a dedicated worker (deserialising checks only
  the agent cluster, `SerializedScriptValue.cpp:4083-4085`); the `SharedArrayBuffer` global is still absent there
  (installed only under `useSharedArrayBuffer`, 7625:`Source/JavaScriptCore/runtime/JSGlobalObject.cpp:1526`), so an
  emscripten `-pthread` build needs the global defined from the memory's buffer first (i1c's second arm).
* **The official word.** WebKit bug 314080 (opened 2026-05-05, state NEW, an Apple radar attached 05-12, no engineer's
  answer): "When serving content via WKURLSchemeHandler with a custom URL scheme, setting Cross-Origin-Opener-Policy
  and Cross-Origin-Embedder-Policy headers in the response has no effect. The crossOriginIsolated property stays false,
  so SharedArrayBuffer is unavailable." and "The same content served via localhost HTTP with identical headers
  correctly returns crossOriginIsolated = true." (the reporter's, not WebKit's). No Apple page or forum answer by an
  Apple engineer on it: **not found**. No public WKWebView API names isolation at 7625 (no match for "isolat" or
  "SharedArrayBuffer" in `Source/WebKit/UIProcess/API/Cocoa/WK*.h` but the private `WKPreferencesPrivate.h`).

**So the answer to "possible at all"** (derived): yes, on a WebKit that carries `312800@main`, by the route i1c's
second arm tried; on 7621 and 7623 no route inside the app's page exists. Whether iOS 26.x's or 27's WebKit carries it
is not found, and is what the run below reads.

### Every way to have both (theory and derived; nothing run)

| way | both? | what it needs | the store's rules | what else it breaks |
| --- | --- | --- | --- | --- |
| **W1. the app's page as now, on a WebKit with `312800@main`** | derived at 7625: isolated, the memory posts; threads need the global defined | an iOS that carries the commit (not found) | nothing new | nothing; an iOS without it stays single-threaded |
| **W2. the page from a small http server in the app on `127.0.0.1`** | derived: loopback is potentially trustworthy (7625:`SecurityOrigin.cpp:95`), an http load takes the network path and its COOP+COEP give a new isolated group (7625:`NetworkResourceLoader.cpp:915-921`, `:1126`); `ws://127.0.0.1` from an http page is not mixed content (only an `https` page counts as secure, 7625:`MixedContentChecker.cpp:44-51`); bug 314080's reporter says it isolates (source, unverified) | a fixed port (the origin holds the port, so storage); close the listener in the background and reopen it ("your app should close the listening socket when it goes into the background and reopen it when it comes back into the foreground", Apple TN2277); refuse other apps' connections, since any app on the phone can dial loopback (theory); ATS for an http page load at an IP: not tested (i3 tested the WebSocket only) | 2.5.2 forbids downloading "code which introduces or changes features"; serving files already in the bundle is not that (theory) | the page's origin moves from the app's scheme to `http://127.0.0.1:<port>`: what is stored under the old one stays there; a taken port changes the origin |
| **W3. the page from our https server, frames by another carrier** | isolated (i1b, measured); the carrier is the problem: a `fetch` of the app's scheme from an https page is mixed content (the scheme is not "secure", 7625:`SecurityOrigin.cpp:237-246`; the handler's exception needs an upgradable image or media request, `MixedContentChecker.cpp:120-137`, derived); script messages carry no binary page to native (§9.2, S35), native to page in binary not found | the network to load the page at all | nothing new | no page without the network; a carrier still owed; ruled out as it stands (derived) |
| **W4. `wss://127.0.0.1` from the https page, a certificate the app accepts** | not mixed content (wss); whether the app's navigation delegate is asked to trust a WebSocket's certificate, as it was for the page (§Protocol, pilot 1): **not found** | a per-install certificate and its trust answer; a publicly trusted certificate for loopback would ship its private key in every app (theory: not allowed by the issuers' rules, not read) | nothing new (theory) | as W3, the page needs the network |
| **W5. `Document-Isolation-Policy` or a newer header** | no: WebKit's header table at 7625 holds COOP, COEP and CORP only (`Source/WebCore/platform/network/HTTPHeaderNames.in:55-59`), no isolation-policy file in WebCore (derived) | — | — | — |
| **W6. a decoder on native threads outside the page** | yes, any threads (theory) | a native decoder per codec and a carrier for its pixels to the page (copies) | allowed | moves the decoders out of our page, against the direction under study (our page keeps its decoders) |
| **W7. a private WebKit switch** | — | — | "Apps may only use public APIs" (2.5.1): ruled out | — |

Ways theory leaves standing: **W1, W2, W4**. W1 changes nothing and is checked by reading two new runtimes; W2 costs a
server and an origin move; W4 keeps the page on our server. They go to one run on the iOS 26 and 27 simulators with the probe, its protocol pushed before it (§Results of the run).

### What it is worth (from `docs/decode/README.md` §Code-blocks on threads, measured; desktop Chromium, 4 cores)

Measured there, not on a phone: two threads take **17–30 % off one frame from 1914×2572 up**, every round (an ask on
an idle decoder); under that size 2–19 %, not in every round; **a fill gains ≤ 3 %**, the wire being its clock; two
threads cost +2.2–2.5 MB a worker and a slower start (×1.16 a cold ask at 4× on 512²). So it is an ask's lever on
mammograms and projections, not a fill's; the product ships single-threaded for that reason
(§The build, as delivered). dav1d's threads: not measured here. **Theory:** an iPhone has more cores than the three
decoder workers use only when the frames are large and few; how much of the 17–30 % a phone keeps: not measured, and
no time from a simulator will say (§Rules: behaviour or time).

### In plain words, for the owner

The iPhone page could not share memory because, in the WebKit those iOS versions carry, "isolated" was decided for a
whole process at its start, and only pages fetched over the network ever got such a process; the app's own page never
does. WebKit changed that in May 2026: since then the page's own headers decide, and the app's page with the right
headers should get shared memory and its helper threads. We do not know yet which iOS version first carries that
change; the next run reads it on the newest iOS 26 and iOS 27 simulators. If it is there, nothing in the design changes.
If not, the other way that keeps both is a small web server inside the app on the phone's own loopback address, which
costs a moved storage origin and some care with other apps; a third (a secure local socket from our web page) is less
likely. It is worth having only for single large images opened one at a time (mammograms, projections), where two
threads took 17–30 % off a frame on a desktop; a whole series loading is not faster.

## Which WebKit isolates the app's page, and does a loopback page or socket keep both: the run (2026-12-25)

*Pre-registered 2026-12-25 by the session that runs it, before the first counted row; the commit that adds this
section is the counted run's. Labels as above.*

**Decides:** whether the iOS app keeps its own page and gets one frame on several threads (W1), or needs the loopback
page (W2) or a loopback `wss://` from our https page (W4), or none of them (§Every way to have both).

**The runtimes, read before any row** (measured, runs `51694481746` and `51694801192`: each runtime's
`WebKit.framework/Info.plist` `CFBundleVersion`, from `simctl list runtimes -j`'s `runtimeRoot`). The newest iOS 26.x
any GitHub runner lists is **iOS 26.5** (build 23F77) on `macos-26` (Xcode 26.6, SDK 26.5): WebKit **8624.2.5.10.4**.
The newest iOS 27 is **iOS 27.2** (build 24B8117) on the `xcode-27` runner (macOS 27.0.1, Xcode 27.1, SDK 27.1):
WebKit **8625.2.8.10.7**. The other runtimes listed: 26.2 `8623.1.14.10.9`, 26.4.1 `8624.1.16.10.6`, 27.0
`8625.1.29.10.29`, 27.1 `8625.1.29.10.33`. *Derived:* an iOS build `86xx.a.b.c.d` is WebKit's tag `WebKit-76xx.a.b.c.d`
(the tags `7623.1.14.10.9`, `7624.1.16.10.6`, `7625.1.29.10.29` and `7625.2.8.10.7` exist with exactly those numbers;
no Apple or WebKit page states the mapping). `WebKit-7624.2.5.10.4` is not a tag; `7624.2.4` and `7624.2.5.10.5`, either
side of it, are.

**Matched to the change** (read at each tag, `Source/WebCore/page/LocalDOMWindow.cpp`):

* `WebKit-7624.2.4` and `WebKit-7624.2.5.10.5` (iOS 26.5), `:2026-2030`, still the process's mode:
  `return ScriptExecutionContext::crossOriginMode() == CrossOriginMode::Isolated;` (the same at `7624.1.16.10.6` `:2020`
  and `7623.1.14.10.9` `:2004`). So **iOS 26.5 does not carry `312800@main`** (derived).
* `WebKit-7625.2.8.10.7` (iOS 27.2), `:2033-2037`: `auto* document = this->document(); return document &&
  document->crossOriginIsolated();`, and the memory's gate of `e871a6981d58` in
  `Source/WebCore/bindings/js/SerializedScriptValue.cpp:1413`: `if (!isCrossOriginIsolatedContext(m_lexicalGlobalObject)
  && !JSC::Options::useSharedArrayBuffer()) {`. So **iOS 27.2 carries both commits** (derived; the other lines §Why
  cites were read at `7625.2.8.18.3`, a later tag of the same branch, and are not re-read).

**W4's trust, read before the run.** A WebSocket's challenge with no data task goes to the page's client: at
`7625.2.8.10.7` `Source/WebKit/NetworkProcess/cocoa/NetworkSessionCocoa.mm:1722-1727` "if (RefPtr webSocketTask =
sessionWrapper.webSocketDataTaskMap.get(taskIdentifier).get()) { … didReceiveAuthenticationChallenge(sessionID(),
webSocketTask->webPageProxyID(), …" (the same at `7624.2.5.10.5` `:1641-1645`). That it reaches the navigation
delegate's `didReceiveAuthenticationChallenge` from there is theory (the UI side not read).

**The arms** (the probe of §Protocol, at most three arms added; every earlier check kept as a control):

* **W1**, as written: i1 (the app's `/iso/` page, the memory's post) and i1c with and without the global.
* **W2**: the same `/iso/` page from an http listener in the app on `127.0.0.1:8765` (Network framework, one GET per
  connection, the scheme handler's files and headers): **w2** the memory's post in the build without the ATS key,
  **w2-localnet** the same with `NSAllowsLocalNetworking`; in the build with the key, **w2c-plain** and **w2c-global**
  (i1c's two arms) and **w2-socket** (`ws://127.0.0.1` echo, as i3).
* **W4**: **w4**, the https `/iso/` page opens `wss://127.0.0.1:<port>` to a TLS echo in the app, its certificate
  (`IP:127.0.0.1`) from a per-run CA that is **not** in the simulator's trust store; the navigation delegate anchors it
  if asked and records every challenge (`native.challenges`, `native.loopbackTrustEvaluated`).

**Predictions** (E expected; R refutes; `verdict.py`'s rules, fixed here):

| check | iOS 26.5 (before `312800@main`) | iOS 27.2 (after) | rule (E) |
| --- | --- | --- | --- |
| i1 | R: not isolated, `DataCloneError` (as 12-22) | **E**: isolated, the memory posts and is shared both ways, `typeof SharedArrayBuffer` `"undefined"` | as §Protocol |
| i1c-global | R: no thread (the pool's posts throw) | **E**: `av1_open(2)` ≥ 0, three 64×64 frames | as §Protocol |
| i1c-plain | no thread | no thread (theory: the glue names the absent global; weak) | as §Protocol |
| w2, w2-localnet | E: isolated, shared (a network load, a new isolated process) | E | isolated and shared |
| w2c-plain, w2c-global | E (the isolated process has the global) | E | `av1_open` ≥ 0, three frames |
| w2-socket | E: opens, both echoes exact (http page, not mixed content) | E | as i3 |
| w4 | E: a challenge for `127.0.0.1` recorded, trust `ok`, both echoes exact | E | as i3 |
| i1b, i2, i3, i3-localnet, i4, i5 | as the 12-22 counted run | as 12-22 | as §Protocol |

w2 without the ATS key is not predicted (an http page load at an IP: not read); its row is reported either way. A w4
socket that opens with no challenge recorded is reported as such (the system trust would then have been asked, which
holds only the other CA).

**Outcomes and what each leads to.**

| W1 on 27.2 | W2 | W4 | leads to |
| --- | --- | --- | --- |
| E | any | any | the app keeps its page; one frame on several threads from iOS 27.2 (which earlier 27.x: 27.0 and 27.1 carry `7625.1.29`, not read); iOS 26 single-threaded unless W2; the client's start-up guard and the decoder build named, a fix row if code changes |
| R | E | any | only W2 keeps both: its cost (a fixed port, the moved storage origin, the listener's life in the background) goes to the owner |
| R | R | E | W4: the page stays on our server, the frames over a loopback `wss://` |
| R | R | R | single-threaded on iOS for good on these runtimes (W3 with a text carrier remains theory) |

**Order.** Three rounds; each round runs the fifteen checks in the order `random.Random(20261222 + round)` shuffles them,
as §Order. Each runtime runs on its own runner (one runtime per job), so no time is compared between them; none is read.

**Fixtures.** `macos-26` (arm64, Xcode 26.6, SDK 26.5) with the iOS 26.5 runtime; `xcode-27` (arm64, macOS 27.0.1,
Xcode 27.1, SDK 27.1) with iOS 27.2; iPhone 16 simulator; dav1d 1.5.4 `simd-mt` from `build.sh` on `ubuntu-24.04`; the
workflow `.github/workflows/ios-page-threads.yml` on this branch only. **Limits:** a simulator, not a device (A1); the
loopback is the Mac's, shared with the runner's own processes, where a phone's is the phone's; the https page served by
the runner; each runtime's app built with a different SDK (a linked-on-or-after gate would differ between them: not
read); no background, port-taken or other-app check.

Runs before this section's commit are pilots, not counted. **Disclosure:** the predictions above were drafted before
any pilot row was read; both pilots' rows were read before this section was pushed, and no prediction was changed after.

**Pilot 1, 2026-12-25, not counted** (run `51695173733`, commit `b1fc15082`, one round). iOS 26.5 ran every check;
on iOS 27.2 every launch failed and every row is `timeout` (`simctl` "found nothing to terminate"): an app built with
the iOS 27 SDK without the scene life cycle does not launch, as Apple's TN3187 says it would ("In the next major release
following iOS 26, UIScene lifecycle will be required when building with the latest SDK; otherwise, your app won’t
launch."). A harness fault: the probe then adopted a scene delegate, nothing else changed.

**Pilot 2, 2026-12-25, not counted** (run `51698544112`, commit `c7cf71495`, one round): no timeout on either runtime;
its harness is the counted run's but for the rounds. Raw rows of both: [`ios-shell/`](ios-shell/) (`pilot-b1fc15082*`,
`pilot-c7cf71495*`).

### Results of the run (2026-12-25)

**Measured, behaviour only**, counted run `51699962146` at commit `2d2f57652` (the protocol above, pushed before it), 90
rows, no timeout and no miss: [`ios-shell/rows-2d2f57652.jsonl`](ios-shell/rows-2d2f57652.jsonl), the runtimes as read
in [`ios-shell/rows-2d2f57652-runtimes.jsonl`](ios-shell/rows-2d2f57652-runtimes.jsonl) (iOS 26.5 WebKit
`8624.2.5.10.4`, iOS 27.2 WebKit `8625.2.8.10.7`, as the listing read them). `verdict.py` on the rows gives the table.
**Every check gave one outcome in all three rounds on its runtime, and every row matches its prediction.**

| check | iOS 26.5 (3 of 3) | iOS 27.2 (3 of 3) |
| --- | --- | --- |
| i1 (W1) | R as predicted: not isolated, the post throws `DataCloneError` | **E**: isolated, the memory posts, each side sees the other's write, `Atomics.wait` `"ok"`; `typeof SharedArrayBuffer` `"undefined"` |
| i1c-global (W1) | R as predicted: the pool's posts throw `DataCloneError`, module never ready | **E**: `av1_open(2)` = 0, three 64×64 frames decoded |
| i1c-plain | no thread (module never ready; R by the rule, as 12-22) | no thread: the module ready, `av1_open(2)` = −48 (the global absent) |
| w2, w2-localnet (W2) | E: isolated, shared, `typeof SharedArrayBuffer` `"function"`; the page loads **without** the ATS key too | E, the same |
| w2c-plain, w2c-global (W2) | E: `av1_open` = 0, three frames, with or without the definition | E, the same |
| w2-socket (W2) | E: opens, 64 KiB and 4 MiB echoed exact | E |
| w4 (W4) | E: the https page isolated; the delegate **is asked** for `127.0.0.1:<port>` (server trust) each round, trust `ok`, both echoes exact | E, the same |
| i1b, i2, i3, i3-localnet, i4, i5 | as 12-22 | as 12-22 |

**Verdict, per runtime, with its scope** (iPhone 16 simulator, behaviour only; fixtures and limits as the protocol's;
a device owed by A1):

* **iOS 27.2 (WebKit 7625.2.8.10.7): W1 holds.** The app's own page, served on its scheme with COOP and COEP, is
  isolated, shares a `WebAssembly.Memory` with its workers and runs a threaded decoder, once the page defines the
  `SharedArrayBuffer` global from that memory's buffer. Nothing in the design changes.
* **iOS 26.5 (WebKit 7624.2.5): W1 does not hold**, as the source predicts; **W2 and W4 both keep both** there (and on
  27.2): the loopback page is isolated and reaches the loopback socket, and the https page reaches a loopback `wss://`
  whose certificate only the app trusts, the delegate being asked.
* **Which iOS first carries it** (derived, not run): 27.0 and 27.1 carry `7625.1.29.10.29` and `.10.33`; the branch
  `7625.1` contains `312800@main` (§Why: the bisection to `WebKit-7625.1.29`) but those two builds were not read nor run.

**What the client and the decoder build need if W1 is taken** (derived from the rows and the code): nothing changes in
the product today. The start-up guard no longer refuses a page that is not isolated (`client/transport/consumer.js`
since `ad333f40f`), and the shipped decoders are single-threaded (`docs/decode/README.md` §Threads). A threaded build,
if one is ever shipped for the iPhone, must define the global from its memory before the glue runs on iOS 27 (i1c-plain
against i1c-global) and fall back to one thread on iOS 26; that is a decision about shipping threads, not a defect, so
no fix row is appended.

### In plain words, for the owner (the run)

We ran the probe app on the newest iPhone simulators GitHub offers, iOS 26.5 and iOS 27.2, and read which WebKit each
carries from its own files. On iOS 27.2 the app's own page can now share memory between threads and decoded a test
video with a threaded decoder: the WebKit change of May 2026 is in it, so the design keeps its page as it is. On iOS
26.5 it still cannot, as the source said. There, two other ways both work: the app serving the page from a small web
server on the phone's own address, or our web page talking to the app over a secure local connection whose certificate
the app vouches for (the app is asked, and its answer is honoured). Neither is needed for today's product, which
decodes one thread per worker; they matter only if we ship multithreaded decoding for large single images on iPhones
still on iOS 26. All of this is a simulator on a Mac; a real iPhone must confirm it.
