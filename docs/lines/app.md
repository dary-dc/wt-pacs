# App

Last verified 2026-12-25 (the app's pages gathered onto the release; every route by every channel, joined; a port to our worker, run; WKWebView dials by `serverCertificateHashes` with no CA trusted; §13's steps in WKWebView pass on a simulator; the slider reversed on WebView 120; the page's needs against every way, run on emulators and simulators). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

* **Our logic in an engine with no web view** (2026-12-25): [`../app/evidence/engine-without-web-view.md`](../app/evidence/engine-without-web-view.md),
  every engine (JavaScriptCore, Android's JavaScriptEngine, Hermes, V8, QuickJS) and `client/` by file; read, not run;
  `claude/channels-engine-without-web` from `claude/page-native-channels`, draft PR 866 into it. Owed: the planner on one engine, emulator and simulator.
* **The ways, from zero** (2026-12-23): [`../app/evidence/ways-into-an-app.md`](../app/evidence/ways-into-an-app.md),
  `claude/app-options` from `claude/app-frameworks`, draft PR 707; reviewed blind, four blockers, corrected in place
  2026-12-23 (its §7); the fix's own blind review next.
* **The trials compared** (2026-12-23): the evidence's §5 rewritten as one frame a way, Android and iOS apart, each
  way advocated before the table was final; the front page's table in step; on `claude/app-options`, PR 707. Reviewed
  blind, five blockers (among them `Network.framework`'s documented QUIC move), corrected in place 2026-12-23 (its §7);
  the fix's own blind review next. The page's own WebTransport's cells owed until its trial ends.
* **iOS's buffers and our JavaScript on the platform's engine** (2026-12-23): the evidence's §8, 5.3's iOS column,
  5.14 and 5.15; read, not run; on `claude/app-options`, PR 707. Blind review: Swift's buffer copies twice in the app
  (5.3 corrected per API), the shipped engine itemised (5.14); fixed, its fix review next.
* **Every way, from zero** (2026-12-23): the evidence's §9, the iPhone's ways from WebKit's public headers, Android's
  shorter, the Rust bindings; read, not run; on `claude/app-options`, PR 707. Reviewed blind, three blockers; fixed
  2026-12-23 (every way's copies to App Store, five rows added, an advocate per finalist), its fix review next. Two
  trials queued from it: the named buffer on iOS 27, and the app's paint under a transparent page.

* **Each way judged** (2026-12-24): [`../app/evidence/routes-compared.md`](../app/evidence/routes-compared.md), a row
  per way and sub-option on what it keeps, its copies and decode, its transport's server cost (on both CPU bounds), who
  maintains each dependency, the stores' rules, exposure and what breaks it; read, not run; on `claude/app-options`, PR
  707. Reviewed blind, three blockers, corrected in place 2026-12-24 (its §10); the fix's own blind review next. The app's own memory and processor per way, on one emulator: a runner row queued.
* **Computers** (2026-12-24): [`../app/evidence/app-on-computers.md`](../app/evidence/app-on-computers.md), seven ways
  (Electron, Tauri 2, the system web view held directly, a browser with a local program, the phone's app on the
  computer, none in version 1, the browser kept); theory from official pages; `claude/app-on-computers`, draft PR 831 into
  `claude/app-options`; reviewed blind 2026-12-24, no blocker.
* **The native decision** (2026-12-24): [`../app/decision.md`](../app/decision.md), each step's pros and cons, theory
  first; `claude/native-transport-decision`, PR 823, a draft into `claude/app-options`; reviewed, corrected in place
  (iOS's page on one thread, noticing net of Android's `change`), then again (Android's gain under 0.8 s if the page's
  dial is fast, each outcome tied to building), its fix review next. What it owes on a phone is its
  §Owed. Its §7 (2026-12-24) lists what native removes and when: little by itself; a *now* list for the owner's yes;
  raw QUIC must first carry the session's address; reviewed blind, corrected in place 2026-12-24 (`recycle()` and
  `end_stream` kept for owed runs, each piece's users named), its fix review next. Its §3 (2026-12-24) weighs 0-RTT at the open on an address used
  before: one `R` for any frame, unweighed, "not now" provisional on the open's wait on a phone (§Owed 7); its blind review next.
  Its §1 (2026-12-24) holds one table of what a port-only change, a move, a reconnect, a connection opened early and
  one held ready each keep or lose on the server, the wire and the client, and corrects the port-only window (kept for an
  IPv4 client since 2026-12-21); reviewed blind, corrected in place 2026-12-24 (read-ahead kept in the page cache, no
  changed series refused today, the move's wait `[2R, 3R] + X(f)`), its fix review next. `migrating-client.md`, `candidate-discovery.md` and
  `native-migration.md` corrected in place on the same branch.
* **What each family costs the device** (2026-12-24): [`../app/evidence/client-cost-emulated.md`](../app/evidence/client-cost-emulated.md),
  the page kept, Compose and the viewer in Chrome on one emulator, PSS and processor per visit, ratios only;
  `claude/app-client-cost` from `claude/app-options`, job `app-client-cost.yml`; protocol pushed before any run;
  measured: 21 of 21 visits exact, the page kept 1.98 × Compose's memory at peak, 1.73 × its processor, Chrome the same;
  reviewed with the phone's kit below, the peak ratio recomputed at 1.90 × (other apps' web view processes out).
* **The page inside an app, on a phone: the kit and the commands** (2026-12-24): `claude/app-shell-phone-cell`, job
  `app-shell-phone-cell.yml`: the shells' and Compose's APKs with the series they bundle and their SHA-256, the commands for
  [`viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md) §On a phone,
  [`client-cost-emulated.md`](../app/evidence/client-cost-emulated.md) §On a phone (pre-registered) and
  [`decoders-in-app-shell.md`](../native/evidence/decoders-in-app-shell.md) (pre-registered), each run once on an
  emulator (run 51681425642); draft PR 844; nothing on a phone. The fallback form (12-25): `LINK=fallback`, A5 run with
  UDP passing and dropped on the emulator (run 51725595071: WebTransport 5 of 5, dropped the WebSocket 5 of 5, all
  exact). Its reviews' fixes reviewed blind, no blocker at `1a046b39a`; the gate owed there (no WASM toolchain).
* **Where the resources go, by route** (2026-12-24): [`../app/evidence/resources-by-route.md`](../app/evidence/resources-by-route.md),
  theory on the run's per-process rows and the code: the gap is the second engine, not the decoders; three defects of the
  run (ticks, the relay's QUIC, the trial's unbounded store) to their fix row; on `claude/app-resources-theory`, PR 832. Reviewed blind, one blocker (R1's rule-out bound) and the coded size, corrected in place 2026-12-24 (its §Corrected); the fix's own blind review next.
* **The page's needs against every way** (2026-12-24): [`../app/evidence/features-by-route.md`](../app/evidence/features-by-route.md),
  33 needs from the code crossed with the web views by how the page is served, and each need's native counterpart; read,
  not run; `claude/app-features-by-route`, a draft PR into `claude/app-options`. Reviewed 2026-12-24: two blockers (the oldest WebView, the paint on WebKit); corrected in place 2026-12-24 (the floor 119, the paint on WebKit partly, software AV1, Lockdown Mode); re-reviewed 2026-12-24: one blocker (`URL.canParse` makes the floor 120); corrected again 2026-12-24 (the floor 120, six minors); its review 2026-12-24: one blocker (the slice slider's vertical form needs WebView 124; the page has no CSS need); corrected a third time 2026-12-24 (n36, the CSS; the floor 120 kept with the slider's cost on 120–123 named; `viewport-fit` 135 a cell per route); its fix review 2026-12-24: no blocker, three wording minors, not merged; the probe next.
* **The routes with no link inside the app** (2026-12-25): [`../app/evidence/routes-without-a-link.md`](../app/evidence/routes-without-a-link.md),
  theory: the link small in time, its memory and processor not separated from the engine's; only no web view saves the
  engine's floor. Android's web view HTTP/3 against its own re-dial first (a queued row specifies the cell), iOS
  the page kept first on an iPhone, provisional; `claude/app-routes-without-link`, PR 848, a draft into `claude/app-options`;
  its review's four blockers fixed in place, the fix's review next.
* **Every way the page and a native part talk** (2026-12-25): the same page's §7, every channel on Android and iOS,
  what the web view does with no part, and messages only (K-h) placed in the order; read and theory;
  `claude/page-native-channels`, PR 853, a draft into `claude/app-routes-without-link`; its review's two blockers fixed (the iOS order, the missing channels), the fix's review next. Owed: K-h's
  Android trial (queued).
* **Every channel inside a native app, in the cross-platform frameworks, and the routes searched wide** (2026-12-25):
  [`channels-native-code.md`](../app/evidence/channels-native-code.md), [`channels-cross-platform.md`](../app/evidence/channels-cross-platform.md),
  [`routes-wide-search.md`](../app/evidence/routes-wide-search.md); read; PRs 864, 865, 867 into `claude/page-native-channels`; reviewed by the joined page's review.
* **Every route by every channel, joined** (2026-12-25): [`../app/evidence/routes-by-channel.md`](../app/evidence/routes-by-channel.md),
  one table, the deciding sources opened again; no web view carries no frame through a script or a web engine; on iOS
  no web view (Swift first) ahead of messages only by the no-link rule; Valdi for the owner's look; theory, provisional;
  `claude/channels-joined`, PRs 864 to 867 merged in, draft PR 868 into `claude/page-native-channels`; its review's four
  blockers and five majors corrected in place 12-25 (Valdi's and Skip's native-view slots documented, UniFFI's direct
  mapping, Capacitor's `@UiThread` reply), no reordering; the fix's blind review found no blocker, ready at `d7297b7b0`.
  Owed: the same for computers (queued), Valdi's custom view read.
* **A port to our worker** (2026-12-25): [`../app/evidence/port-to-worker.md`](../app/evidence/port-to-worker.md), run on
  the emulator and two simulators, behaviour only: on Android the port skips the page's main thread; on iOS neither the open
  scheme response nor a loopback WebSocket from our worker does (the review's fix, run 51745743651);
  `claude/channels-port-to-worker`, PR 870, a draft into `claude/page-native-channels`; the fix's blind review found no blocker, ready at `3c600f750`.
* **The needs, used on emulators and simulators** (2026-12-25): [`../app/evidence/features-by-route/probe.md`](../app/evidence/features-by-route/probe.md),
  the probe `lab/devices/features-probe/` and its workflow `app-features-probe`, on `claude/app-features-by-route`;
  pre-registered, setup runs, counted runs 51687240464 (Android) and 51690580765 (iOS, Android replicated). Reviewed
  2026-12-25: rows and verdicts recompute; one blocker, the iOS "handshake complete" not shown by the server's log
  (`docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md` on the work ledger), corrected in place 2026-12-25: TLS's end is shown by the later runs' log, "by hashes" on iOS is not answered (the run's CA trusted), the review's three minors closed; the correction reviewed blind 2026-12-25, no blocker (`docs/queue/APP-FEATURES-PROBE-FIX-REVIEW/findings.md`). WebTransport in WKWebView and Lockdown Mode run 2026-12-25 (workflow `wkwebview-webtransport`, runs 51702958574 and 51706396155, `probe.md` §Results 2 and 3), reviewed blind 2026-12-25: rows, pins and pre-registration hold, no blocker, five minors for the gathering row (`docs/queue/APP-FEATURES-PROBE-2-REVIEW/findings.md`); §6 items 11 and 13 queued. The app's origin listed: `docs/WIRE.md` §Which pages may dial and `deploy/README.md` §Run it (2026-12-25, PR 838); reviewed blind 2026-12-25, one blocker (an app page on `localhost` dialling `localhost` is admitted by default), corrected in place 2026-12-25 with two `origin.rs` test cases, its blind review next.
* **§13's steps in WKWebView** (2026-12-25): `probe.md` Protocol 4, Results 4 and 5, Verdict 4; workflow
  `wkwebview-paint-steps`, runs 51711966549 and 51716190582 (the second with each origin's storage cleared), on
  `claude/app-features-by-route`, PR 838: passes for I-app and I-net on the iOS 26.5 simulator, no 15 s hold, the
  simulator's Safari the same. Reviewed blind 2026-12-25: pre-registered, every round recomputes, the pass stands; one
  blocker, a key not taken on a picture shown from the store (the viewer's controls registered after the dial and the
  pairing, `client/viewer/viewer.js`); its correction here (`f28624dd2`) and the viewer's fix, `claude/viewer-controls-early`, draft PR 862, reviewed blind 2026-12-25: the move holds (its test 5/5, the mutant fails 5/5), but in the on-demand preset an early step is undone when the dial settles (`showFrame(0)` after the awaits); fixed 2026-12-25 (`showFrame(view.current)`, the test in both presets, each mutant fails), PR 862 at `e5fff3c49` and the wording here ("waiting for review"), reviewed blind 2026-12-25: no blocker, both presets 3/3 and each mutant fails 3/3, ready to merge. The device check stays the owner's.
* **WKWebView by `serverCertificateHashes` with no CA trusted** (2026-12-25): yes on the iOS 26.5 simulator, I-app and
  Safari, 32 frames exact, a wrong hash refused (`probe.md` §Verdict 5, run 51720677422, workflow `wkwebview-hashes`);
  I-net not run (its https page does not load untrusted in the shell). Reviewed blind 2026-12-25: no blocker, ready to merge at `fe9e12eaa`; four wording minors, I-net named in the n12 line among them (`docs/queue/WKWEBVIEW-HASHES-UNTRUSTED-REVIEW/findings.md` on the work ledger).
* **An emulator with WebView 120 to 123** (2026-12-25): the released images for API 33 to 35 ship 101 to 113 or 124; the
  unlisted Android 15 previews `x86_64-VanillaIceCream_r01` to `_r03` ship 120 and 122 (found by the blind review,
  corrected in place in `probe.md` §Item 13). Run on `_r01` against API 36 (Verdict 6, 51723279595): the slider upright
  and draggable on 120 but bottom to top; the inset 0 below 135 (120, 133), read on 162. Reviewed blind 2026-12-25: no blocker, ready to merge at `a141bcea8`; three wording minors (`docs/queue/OLD-WEBVIEW-SLIDER-FIX-REVIEW/findings.md` on the work ledger). Owner: accept the reversed slider or floor 124.

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
