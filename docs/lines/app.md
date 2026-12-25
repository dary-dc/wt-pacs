# App

Last verified 2026-12-25 (the app's pages gathered onto the release in one merge, `claude/app-docs-gather`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
Last verified 2026-12-25 (every channel in each desktop shell). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
Last verified 2026-12-25 (every route by every channel, joined; Rust only, how far). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
Last verified 2026-12-25 (the product's features by route; WKWebView dials by `serverCertificateHashes` with no CA trusted; §13's steps in WKWebView pass on a simulator; the slider reversed on WebView 120, an emulator's preview image; WebTransport in WKWebView and Lockdown Mode run on a simulator; each way judged on cost, upkeep and exposure; the page's needs against every way, and run on emulators and simulators). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
Last verified 2026-12-25 (the smallest complete app of the page kept whole, `claude/page-kept-whole`; the app's pages gathered onto the release in one merge, `claude/app-docs-gather`; the iPhone's leanest link on `claude/link-iphone-lean`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

Each page below was reviewed blind to no blocker and is gathered on `claude/app-docs-gather`, a draft PR into
`claude/release-v0` that replaces the stack of PRs named; the minors each review left are in its findings on the work ledger.

* **The ways, from zero; the trials compared; iOS's buffers; every way** (2026-12-23): [`../app/evidence/ways-into-an-app.md`](../app/evidence/ways-into-an-app.md)
  §5, §7 to §9; read, not run; PR 707. Two trials queued from it: the named buffer on iOS 27, and the app's paint under a transparent page.
* **Each way judged** (2026-12-24): [`../app/evidence/routes-compared.md`](../app/evidence/routes-compared.md); read, not run;
  PR 707. The app's own memory and processor per way, on one emulator: a runner row queued.
* **Computers** (2026-12-24): [`../app/evidence/app-on-computers.md`](../app/evidence/app-on-computers.md), seven ways;
  theory from official pages; PR 831.
* **The native decision** (2026-12-24): [`../app/decision.md`](../app/decision.md), its §1 (what each change keeps), §3 (0-RTT
  at the open, "not now" provisional), §7 (what native removes and when); theory first; PR 823. `migrating-client.md`,
  `candidate-discovery.md` and `native-migration.md` corrected in step. What it owes on a phone is its §Owed.
* **What each family costs the device** (2026-12-24): [`../app/evidence/client-cost-emulated.md`](../app/evidence/client-cost-emulated.md),
  one emulator, ratios only, job `app-client-cost.yml`; the peak ratio recomputed at 1.90 × by the phone kit's review.
* **The page inside an app, on a phone: the kit and the commands** (2026-12-24): job `app-shell-phone-cell.yml`, the
  commands for [`viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md) §On a phone, `client-cost-emulated.md`
  §On a phone and [`decoders-in-app-shell.md`](../native/evidence/decoders-in-app-shell.md), each run once on an emulator,
  the fallback form (`LINK=fallback`) among them; PR 844; nothing on a phone.
* **Where the resources go, by route** (2026-12-24): [`../app/evidence/resources-by-route.md`](../app/evidence/resources-by-route.md);
  theory; three defects of the run to their fix row; PR 832.
* **The page's needs against every way** (2026-12-24): [`../app/evidence/features-by-route.md`](../app/evidence/features-by-route.md),
  33 needs crossed with the web views; read; the floor WebView 120.
* **The needs, used on emulators and simulators** (2026-12-25): [`../app/evidence/features-by-route/probe.md`](../app/evidence/features-by-route/probe.md),
  the probe `lab/devices/features-probe/`, workflows `app-features-probe`, `wkwebview-webtransport`, `wkwebview-paint-steps`,
  `wkwebview-hashes` and `old-webview-slider`; PR 838. Verdicts 4 to 6: §13's steps pass in WKWebView, WKWebView dials by
  `serverCertificateHashes` with no CA trusted, the slider reversed on WebView 120. The viewer's early-controls fix is PR 862
  (in a release batch). **Held out of this gathering as a product change:** the app's origin listed (`docs/WIRE.md`
  §Which pages may dial, `deploy/README.md` §Run it, `origin.rs`'s two test cases; `857e5ee20`, `f49d66796`, reviewed, no
  blocker), still on `claude/app-features-by-route`, for a release merge: PR 838 stays open for it, not replaced. Owner: accept the reversed slider or floor 124.
* **The routes with no link inside the app; every way the page and a native part talk** (2026-12-25):
  [`../app/evidence/routes-without-a-link.md`](../app/evidence/routes-without-a-link.md) and its §7; theory, provisional;
  PRs 848, 853. Owed: messages only (K-h) on Android (queued).
* **Every channel inside a native app, the frameworks, the routes searched wide, our logic in an engine with no web view,
  every route by every channel** (2026-12-25): [`channels-native-code.md`](../app/evidence/channels-native-code.md),
  [`channels-cross-platform.md`](../app/evidence/channels-cross-platform.md), [`routes-wide-search.md`](../app/evidence/routes-wide-search.md),
  [`engine-without-web-view.md`](../app/evidence/engine-without-web-view.md), [`routes-by-channel.md`](../app/evidence/routes-by-channel.md);
  read, theory, provisional; PRs 864 to 868. Owed: the same for computers (queued), Valdi's custom view read, the planner on one engine.
* **A port to our worker** (2026-12-25): [`../app/evidence/port-to-worker.md`](../app/evidence/port-to-worker.md), the
  emulator and two simulators, behaviour only, workflow `port-to-worker`; PR 870.
* **The leanest link on the iPhone** (2026-12-25): [`../app/evidence/leanest-link-on-the-iphone.md`](../app/evidence/leanest-link-on-the-iphone.md),
  WebKit's source and three iOS 26 simulators, behaviour only, workflow `link-iphone-lean`; `claude/link-iphone-lean`
  (from `claude/app-docs-gather`, `claude/app-trial-no-socket` merged in); PR 923. Owed: the viewer's scroll load (queued).
* **The page kept whole, the smallest complete app** (2026-12-25): [`../app/evidence/page-kept-whole.md`](../app/evidence/page-kept-whole.md),
  read and counted, nothing run; `claude/page-kept-whole` (from `claude/app-docs-gather`, PRs 899, 910, 923, 909 merged in), PR 933.
  Reviewed; corrected 12-25 in place (Android's two loopback doors, a fixed page port and a per-launch token; counts from
  named lines; noticing in the first version). Owed: the fix's review; the S23's kit for the loopback link.
* **The page untouched, its bytes on our own connection** (2026-12-25): [`../app/evidence/page-through-our-proxy.md`](../app/evidence/page-through-our-proxy.md),
  the web view's proxy to `lab/page-relay`, the emulator and the iOS 26.5 simulator, behaviour only, workflow
  `page-through-our-proxy`; PR 909. Reviewed: the server end's address and safety lines corrected in place
  (no client authenticated; which address the server saw); its fix's review owed.
* **The viewer in a Tauri app** (2026-12-25): [`../native/evidence/viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)
  §Where the start stops, workflow `app-shell-tauri-arm`; PR 847.
* **Every way to share or pass a frame, against the page's own transports** (2026-12-25):
  [`../app/evidence/link-share-or-pass.md`](../app/evidence/link-share-or-pass.md); read at Chromium 162.0.8239.0 and
  WebKit-7626.1.17.10.8, nothing run; Android's port ties the page's WebTransport (3 + D) above 64 KiB and costs one
  more at or below (4 + D, a floor; corrected 12-25), its shared memory beats it (1 + D); on iOS the scheme ties it and both pass the page's main thread. Owed: LINK-RING-LEAN, LINK-IPHONE-LEAN.
* **Not gathered:** `claude/paint-under-page-android` and `claude/webview-fetch-fill-cell` (their pages rest on client and
  server code of their own, on a base 980 commits behind the release).

* **One real iPhone without owning one** (2026-12-25): [`../app/evidence/iphone-by-the-minute.md`](../app/evidence/iphone-by-the-minute.md),
  thirteen needs against five services and a phone of one's own; read, nothing opened; a borrowed iPhone and a Mac meet every need at $0,
  no let phone reads the web process's memory; `claude/iphone-by-the-minute`, a draft PR into `claude/channels-joined`; blind review 2026-12-25: every quote holds; corrected in place the same day (the shell's end-of-process note goes to its own file, so the cell kit owes a device-log line; the verdict cell for cell; the return after 30 s; what the cheapest way cannot answer), PR 881 updated; fix review 2026-12-25: B1 to B3 and M1 to M5 closed, the verdict matches §2 cell for cell, the 17 new quotes hold, no blocker; three minors go to the cell kit (the kill note reaches a file only at the visit's next write; the device-log line's privacy and length).
  33 needs from the code crossed with the web views by how the page is served, and each need's native counterpart; read,
  not run; `claude/app-features-by-route`, a draft PR into `claude/app-options`. Reviewed 2026-12-24: two blockers (the oldest WebView, the paint on WebKit); corrected in place 2026-12-24 (the floor 119, the paint on WebKit partly, software AV1, Lockdown Mode); re-reviewed 2026-12-24: one blocker (`URL.canParse` makes the floor 120); corrected again 2026-12-24 (the floor 120, six minors); its review 2026-12-24: one blocker (the slice slider's vertical form needs WebView 124; the page has no CSS need); corrected a third time 2026-12-24 (n36, the CSS; the floor 120 kept with the slider's cost on 120–123 named; `viewport-fit` 135 a cell per route); its fix review 2026-12-24: no blocker, three wording minors, not merged; the probe next.
* **The routes with no link inside the app** (2026-12-25): [`../app/evidence/routes-without-a-link.md`](../app/evidence/routes-without-a-link.md),
  theory: the link small in time, its memory and processor not separated from the engine's; only no web view saves the
  engine's floor. Android's web view HTTP/3 against its own re-dial first (a queued row specifies the cell), iOS
  the page kept first on an iPhone, provisional; `claude/app-routes-without-link`, PR 848, a draft into `claude/app-options`;
  its review's four blockers fixed in place, the fix's review next.
* **Every channel on computers** (2026-12-25): [`../app/evidence/channels-desktop.md`](../app/evidence/channels-desktop.md),
  read: Electron, WebView2, WKWebView on macOS, CEF, Tauri, Qt, Compose for desktop; `claude/channels-desktop`, draft
  PR 875 into `claude/page-native-channels`; its review's two blockers and four minors fixed 12-25 (Electron's no copy
  needs context isolation off too; Tauri's "alone" qualified), the fix's review next, then the joined page.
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
  mapping, Capacitor's `@UiThread` reply), no reordering; the fix's review next.
  Owed: the same for computers (queued), the port to our worker (running).
* **A view our GPU painter draws in a Valdi screen, and in a Skip one** (2026-12-25): read at Valdi `2b02652b8` and
  skip-ui `ff3af4936`, [`routes-wide-search.md`](../app/evidence/routes-wide-search.md) §7; Valdi stands, a trial of
  behaviour specified there; `claude/valdi-our-view`, draft PR 878 into `claude/channels-joined`; its review's
  blocker and two majors corrected in place 12-25 (the planner loads as JavaScript once CommonJS, the hit-test path, a
  Metal view in Valdi's iOS tree), verdict unchanged; the fix's review next.
  Owed: the same for computers (queued), the port to our worker (running), Valdi's custom view read.
* **Can the app be Rust completely** (2026-12-25): [`../app/evidence/rust-only-how-far.md`](../app/evidence/rust-only-how-far.md),
  each need by route on both phones and the Rust toolkits from their own pages; read, not run; no Swift needed on the
  iPhone, Android's callbacks need Java bytecode (a crate's or a toolkit's, no route needs ours, theory);
  `claude/rust-only-how-far` from `claude/channels-joined`, draft PR 889; reviewed blind, one blocker (the web view's
  client classes are not a must), corrected in place 2026-12-25; the fix's review next.

* **The product's features by route, our Rust holding the connection** (2026-12-25): [`../app/evidence/features-native-routes.md`](../app/evidence/features-native-routes.md),
  19 features of today's viewer and 10 wanted against A, B and six no-page routes; read, not run; `claude/features-native-routes`,
  draft PR 888 into `claude/app-features-by-route`; reviewed blind (one blocker: a loss longer than one dial is owed only
  where the core dials once, Cu and B), fixed at `ddbddd48a`; its review FEATURES-NATIVE-ROUTES-FIX-REVIEW next.

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
