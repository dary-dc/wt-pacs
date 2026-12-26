# The page kept whole, built once on iOS: does Android's Rust library serve it as it is?

*Protocol pushed 2026-12-26 by one session before any counted run; the results below it are added as they land.
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (a simulator or a runner shows behaviour and
order; no time from one is a phone's, and times are quoted only between arms interleaved on one machine).*

## The decision

[`page-kept-whole.md`](page-kept-whole.md) §6 step 6 is iOS's shell: the scheme serving the page, the relay through C,
the path monitor. §4 estimates its Swift at about 70 lines and its C entry at about 20, beside one Rust library shared
with Android. [`page-whole-android.md`](page-whole-android.md) built that library and Android's shell.

| outcome | leads to |
| --- | --- |
| one Rust library serves both systems and Swift stays near 70 lines | the count is a fact; a device is all that is owed |
| it does not | what iOS needs of its own, counted |

**The library is used as it is.** A change it needs is made for both systems and named here. *Made:* one line,
`mod ios;` under `#[cfg(target_os = "ios")]`, beside `mod android;`; the C entry `lab/loopback-relay/src/ios.rs`
is the same three calls as `android.rs` (start, network changed, stop), and `lab/page-whole/ios/relay.h` declares them.

**What is iOS's own** (*theory*, from the code):

* The page is served in the app's process by `WKURLSchemeHandler` (`page-kept-whole.md` §1), so there is no page
  server, no fixed port and no cookie: the page's door is not a socket. Only the relay listens, on port 0, and its
  door is the per-launch key in the upgrade's query, as on Android.
* iOS gives a network no handle like Android's `Network.getNetworkHandle()`. The shell names one by the interface the
  path leaves by and its gateways (`App.swift` `networkName`), and starts the relay on the monitor's first path, so no
  session opens before the network is named.
* The page on the app's scheme is never cross-origin isolated (`viewer-in-app-shell.md`), so it decodes on one thread;
  the product starts without isolation (`client/transport/consumer.test.mjs` `aPageNotIsolatedStarts`).

**Predictions**, each with what refutes it:

* The library builds for `aarch64-apple-ios-sim` as a static library with no change but the module line. *Refuted* by
  any other edit the build asks for.
* Every frame exact in a fill and on demand, through the relay in the app. *Refuted* by a frame that differs or never
  comes.
* The relay's door refuses an upgrade from another process on the loopback without the launch's key, or with a wrong
  one (403, 403), while the page in the app fills. *Refuted* by a 101. Its mutant (the key left out of the page's
  `ws_url`) draws nothing and leaves 403s in the relay's log.
* With the server's UDP dropped (`pf` on the runner, the simulator sharing its loopback), the relay gives up QUIC at
  1 s and the same frames come over the server's WebSocket. *Refuted* if the first frame waits near 30 s or a frame
  differs.
* The app sent away for 60 s and brought back shows the page as it was and answers the next ask. *Refuted* if not.
* Counts: Swift near 70 for the shell, the C entry near 20, the shared Rust as Android's plus the module line.
  *Refuted* past about 1.25 × either estimate.

**What the simulator cannot show, owed to an iPhone and never inferred here:** a real change of network (the
simulator's path is the Mac's; the path monitor's call is built and its first path seen, nothing more); suspension as
a phone does it (a simulator's background app is not frozen as a phone's; Apple's advice to close a listening socket
in the background, TN2277, quoted in `page-kept-whole.md` §1, is not exercised); memory and its limits; any time.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1`, built on an `ubuntu-24.04` runner (the job of
`page-whole-android.yml`), served by `series-server --raw-quic --websocket` on GitHub's `macos-15` runner (arm64),
`lab/safari-session/macos_build.py` letting the server build there. One iPhone 16 simulator of runtime iOS 26.2. The
app is `lab/page-whole/ios`: `App.swift` (the shell, counted), `Lab.swift` (the lab's visits, not counted), linked with
the relay's static library. The page is the product's viewer from the branch's tree, its `ws` client as shipped.

*Visits* (`lab/page-whole/ios/run.sh`; the app installed fresh before each, so no cache carries over): `fill` and
`on-demand` (the viewer's own check, `?check=1`, every frame's bytes against its hash); `first` (the first picture's
time from the page's load, `drive.js`); `on-demand` and `first` again with the server's UDP port dropped; `return`
(the first picture, a jump and five scrolls, the doors knocked on from the host with `curl`, the app sent away to
Settings for 60 s, brought back, a slice asked). Three rounds, each round's six visits in an order seeded before the
run (`20261226 + round`). *Mutant:* the key left out of `ws_url`, one `fill`.

*Read from each row:* the check's verdict and frame count; the first picture's time; the relay's log (which upstream,
its 403s); the doors' answers. *Counts* by `page-kept-whole.md` §4's rule, Swift by the Kotlin rule.
