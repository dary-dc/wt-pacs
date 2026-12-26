# App

Last verified 2026-12-26 (the product's features by route, its fix reviewed; WKWebView dials by `serverCertificateHashes` with no CA trusted; §13's steps in WKWebView pass on a simulator; the slider reversed on WebView 120, an emulator's preview image; WebTransport in WKWebView and Lockdown Mode run on a simulator; each way judged on cost, upkeep and exposure; the page's needs against every way, and run on emulators and simulators). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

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
* **The page's needs against every way** (2026-12-24): [`../app/evidence/features-by-route.md`](../app/evidence/features-by-route.md),
  33 needs from the code crossed with the web views by how the page is served, and each need's native counterpart; read,
  not run; `claude/app-features-by-route`, a draft PR into `claude/app-options`. Reviewed 2026-12-24: two blockers (the oldest WebView, the paint on WebKit); corrected in place 2026-12-24 (the floor 119, the paint on WebKit partly, software AV1, Lockdown Mode); re-reviewed 2026-12-24: one blocker (`URL.canParse` makes the floor 120); corrected again 2026-12-24 (the floor 120, six minors); its review 2026-12-24: one blocker (the slice slider's vertical form needs WebView 124; the page has no CSS need); corrected a third time 2026-12-24 (n36, the CSS; the floor 120 kept with the slider's cost on 120–123 named; `viewport-fit` 135 a cell per route); its fix review 2026-12-24: no blocker, three wording minors, not merged; the probe next.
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

* **The product's features by route, our Rust holding the connection** (2026-12-25): [`../app/evidence/features-native-routes.md`](../app/evidence/features-native-routes.md),
  19 features of today's viewer and 10 wanted against A, B and six no-page routes; read, not run; `claude/features-native-routes`,
  draft PR 888 into `claude/app-features-by-route`; reviewed blind (one blocker: a loss longer than one dial is owed only
  where the core dials once, Cu and B), fixed at `ddbddd48a`, the fix reviewed blind 12-26, no blocker: ready to merge at `bb8af91f6`.

## Owed

* The page's own WebTransport from Android's loopback origin, on iOS 27; a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed; §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
