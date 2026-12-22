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

None yet.
