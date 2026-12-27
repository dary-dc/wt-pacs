# App

Last verified 2026-12-27 (the relay's opening envelope alone as it lands, `claude/relay-forward-as-read`; the phone's kit for the page kept over our transport, `claude/page-whole-phone-kit`; the page kept whole built once on Android, `claude/page-whole-android`; the smallest complete app of the page kept whole, `claude/page-kept-whole`; the app's pages gathered onto the release in one merge, `claude/app-docs-gather`; the iPhone's leanest link on `claude/link-iphone-lean`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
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
* **The first picture over the app's relay** (2026-12-26): [`../app/evidence/relay-first-picture.md`](../app/evidence/relay-first-picture.md),
  theory from the source, then one traced run (job `relay-first-picture.yml`, one emulator, 4 rounds); the dry run's gap
  not reproduced, dial to last byte (a) − (b) +2 to +94 ms both signs, the relay's whole-envelope read 25 to 46 ms (corrected after review); `claude/relay-first-picture`,
  draft PR 1002 into `claude/page-whole-phone-kit`. The relay now forwards frame 0 64 KiB at a time as it lands (12-26,
  `claude/relay-forward-as-read`, draft PR 1017 into `claude/relay-first-picture`; job `relay-forward-as-read.yml`, run
  51991858629): the tail after its last read 4 to 13 ms; a message per read was worse (run 51989314751). Its review's B1 (12-27): every
  stream taking the socket at its head made an ask wait behind a fill; now only the opening envelope forwards as it lands (`758d42010`,
  run 52038967489: frame 0 still in the ms of its last read, the page's tail 8 to 36 ms). Owed: the fix's review.
* **The page kept whole, built once on Android** (2026-12-26): [`../app/evidence/page-whole-android.md`](../app/evidence/page-whole-android.md),
  `lab/loopback-relay` as a library and `lab/page-whole/android`, the emulator and this container, behaviour only,
  workflow `page-whole-android`; `claude/page-whole-android`, draft PR 966 into `claude/page-kept-whole`. The return's
  fix (12-26, run 51915619804): the relay ends the page's session at the loss; no failed ask. The return's dial
  (12-26, run 51924264368): the system cuts a backgrounded app's network; a dial at the return gained nothing and sent a
  frame twice, withdrawn. The iOS shell's scheme link carries the relay's key (12-26, run 51932889018, the job's `[ios]`):
  56 of 56 exact on iOS 18.6 and 26.2, the mutant 403. Owed: the blind reviews; the S23.
* **The page kept over our transport inside the app, the phone's kit** (2026-12-26): [`../app/evidence/page-whole-phone-cost.md`](../app/evidence/page-whole-phone-cost.md),
  `lab/page-whole/cost` (one command: the app with our QUIC in its process, the same shell on the web view's own
  WebTransport, Chrome, Compose; one server, one network, each visit proving its arm), workflow `page-whole-phone-cost`;
  `claude/page-whole-phone-kit`, draft PR 1000 into `claude/page-whole-android`. Dry run 51972366658: 8 of 8 counted, both
  mutants void, nothing decided (an emulator). Owed: the blind review; the S23's run; the first picture's 0.8 s (queued).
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

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
