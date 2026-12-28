# App

Last verified 2026-12-28 (`claude/app-routes-joined-2`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back. Each route understood from its
sources first, Android and iPhone apart; checked where emulators, simulators and one Android phone can; what only an
iPhone can show named so, tried once a direction is chosen.

## In flight

Each page below, reviewed blind to no blocker, is gathered on `claude/app-docs-gather`, a draft PR into
`claude/release-v0` replacing the PRs named; each review's minors are in its findings on the work ledger.
**12-26, `claude/app-studies-gather`** (draft PR 990 into `claude/app-docs-gather`): PRs 940, 954, 926, 933, 970, 967,
971, 944 and 982 merged as reviewed, their minors answered (the PR's body); PRs 966 and 974 left out (the relay's endpoint). **12-27, `claude/app-routes-joined`** (draft PR 1064 into `claude/app-docs-gather`): PRs 1007, 1005, 1024, 1008, 1006,
1022, 1016, 1010 and 1011 merged as reviewed; [`../app/README.md`](../app/README.md) joined (the shells of A,
D beside C); three pages corrected in place. Left out, named: PRs 1015 and 1023 (Safari pages, on
`claude/safari-bitmap-handoff`), PR 1059 (the Android paint's cause, into `claude/page-whole-iphone`). Then 1014, 1018, 1013 merged.

**12-27, `claude/route-a-app-shared-memory`** (draft PR into `claude/app-docs-gather`, PR 966 merged in): the whole
Android app over `app-session.ts`, every arm exact and proved on an emulator, 16 KB pages, one death, not recurring in 40 more (PR 1079):
[`app-links-in-the-whole-app.md`](../app/evidence/app-links-in-the-whole-app.md). Fixed 12-27: non-text dropped, the rubbish reaches the ports (run 52176005281).
**12-28, `claude/page-redials-on-a-full-memory`** (draft PR 1082): no re-dial on its own hold, counted per gift ([page](../app/evidence/redial-while-the-page-holds-the-memory.md)).
**12-27/28, `claude/route-a-phone-kit-2`** (PR 1083, on PR 1076): the links' phone sitting, kit, dry runs; reviewed with its fix, PR 1086: [`links-on-a-phone.md`](../app/evidence/links-on-a-phone.md).
**2026-12-28, `claude/route-a-phone-kit-2-fix`** (draft PR 1086 into it): the browser's DevTools on the kit's own socket, every call refused unless the arm's package answers; the fill's δ a GiB, the decision's first row amended to need it under 2.8; the app's own renderer; dry run 52206690095. Reviewed, no blocker.
**12-27, `claude/links-leanest-first`** (draft PR 1067 into `claude/app-docs-gather`): §A's links leanest first; `page-kept-whole.md` §1, answer and plain words take `app-session.ts`, the loopback the fallback (its return, leads).
* **The page's process ends** (12-27): [`route-a-process-gone.md`](../app/evidence/route-a-process-gone.md): both recover; a ring a process, PR 1078.

* **Joined 12-27**: every feature by the documents, the pieces of work, the iPhone's paint, the rewrite with a chosen QUIC,
  React Native around our page and with no web view, Capacitor, how an app is stacked, which toolkits run the page. Owed
  from them: the hand-off on a device; the cause of iOS's two heights; the Android paint's fix; React
  Native's redial fix.
* **Route A's cost on one S23** (2026-12-27): [`../app/README.md`](../app/README.md) §Results and gap 1, from the reviewed
  record; `claude/route-a-phone-cost-joined`, then `-idle` (processor at the fill's end), draft PRs into `claude/app-docs-gather`. Open: gap 1.
* **Figures a later run overtook** (2026-12-27): `claude/app-figures-superseded`, on PRs 1067, 1069, 1070, draft PR 1073
  into `claude/app-docs-gather`: corrected in place, old words quoted; README §Each choice and the runs under it. Its review's
  fixes (Tauri's runs, 1.90 ×) in; their review owed.

* **The ways, from zero; the trials compared; iOS's buffers; every way** (2026-12-23): [`ways-into-an-app.md`](../app/evidence/ways-into-an-app.md)
  §5, §7 to §9; read, not run; PR 707. Two trials queued from it: the named buffer on iOS 27, and the app's paint under a transparent page.
* **Each way judged** (2026-12-24): [`routes-compared.md`](../app/evidence/routes-compared.md); read, not run;
  PR 707.
* **Computers** (2026-12-24): [`app-on-computers.md`](../app/evidence/app-on-computers.md), seven ways; theory; PR 831.
* **The native decision** (2026-12-24): [`../app/decision.md`](../app/decision.md), its §1 (what each change keeps), §3 (0-RTT
  at the open, "not now" provisional), §7 (what native removes and when); theory first; PR 823. `migrating-client.md`,
  `candidate-discovery.md` and `native-migration.md` corrected in step. What it owes on a phone is its §Owed.
* **What each family costs the device** (2026-12-24): [`client-cost-emulated.md`](../app/evidence/client-cost-emulated.md),
  one emulator, ratios only; **not route A's cost** (corrected 12-26).
* **The page inside an app, on a phone: the kit and the commands** (2026-12-24): job `app-shell-phone-cell.yml`, the
  commands for [`viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md) §On a phone, `client-cost-emulated.md`
  §On a phone and [`decoders-in-app-shell.md`](../native/evidence/decoders-in-app-shell.md), each run once on an emulator,
  the fallback form (`LINK=fallback`) among them; PR 844; nothing on a phone.
* **Where the resources go, by route** (2026-12-24): [`resources-by-route.md`](../app/evidence/resources-by-route.md);
  theory; three defects of the run to their fix row; PR 832.
* **The page's needs against every way** (2026-12-24): [`features-by-route.md`](../app/evidence/features-by-route.md),
* **The ways, from zero; the trials compared; iOS's buffers; every way** (12-23): [`../app/evidence/ways-into-an-app.md`](../app/evidence/ways-into-an-app.md)
  §5, §7 to §9; read, not run; PR 707. Two trials queued from it: the named buffer on iOS 27, and the app's paint under a transparent page.
* **Each way judged** (12-24): [`../app/evidence/routes-compared.md`](../app/evidence/routes-compared.md); read, not run;
  PR 707. The app's own memory and processor per way, on one emulator: a runner row queued.
* **Computers** (12-24): [`app-on-computers.md`](../app/evidence/app-on-computers.md), seven ways; theory; PR 831.
* **The native decision** (12-24): [`../app/decision.md`](../app/decision.md), its §1 (what each change keeps), §3 (0-RTT
  at the open, "not now" provisional), §7 (what native removes and when); theory first; PR 823. `migrating-client.md`,
  `candidate-discovery.md` and `native-migration.md` corrected in step. What it owes on a phone is its §Owed.
* **What each family costs the device** (12-24): [`../app/evidence/client-cost-emulated.md`](../app/evidence/client-cost-emulated.md),
  one emulator, ratios only; **not route A's cost**: that arm's QUIC ran off the device (corrected 12-26).
* **The page inside an app, on a phone: the kit and the commands** (12-24): job `app-shell-phone-cell.yml`, the
  commands for [`viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md) §On a phone, `client-cost-emulated.md`
  §On a phone and [`decoders-in-app-shell.md`](../native/evidence/decoders-in-app-shell.md), each run once on an emulator,
  the fallback form (`LINK=fallback`) among them; PR 844; nothing on a phone.
* **Where the resources go, by route** (12-24): [`../app/evidence/resources-by-route.md`](../app/evidence/resources-by-route.md);
  theory; three defects of the run to their fix row; PR 832.
* **The page's needs against every way** (12-24): [`../app/evidence/features-by-route.md`](../app/evidence/features-by-route.md),
  33 needs crossed with the web views; read; the floor WebView 120.
* **The needs, used on emulators and simulators** (12-25): [`../app/evidence/features-by-route/probe.md`](../app/evidence/features-by-route/probe.md),
  the probe `lab/devices/features-probe/`, workflows `app-features-probe`, `wkwebview-webtransport`, `wkwebview-paint-steps`,
  `wkwebview-hashes` and `old-webview-slider`; PR 838. Verdicts 4 to 6: §13's steps pass in WKWebView, WKWebView dials by
  `serverCertificateHashes` with no CA trusted, the slider reversed on WebView 120; the early-controls fix is PR 862.
  **Held out as a product change:** the app's origin listed (`857e5ee20`, `f49d66796`, reviewed), on
  `claude/app-features-by-route` for a release merge: PR 838 stays open for it. Owner: accept the reversed slider or floor 124.
* **A port to our worker** (12-25): [`../app/evidence/port-to-worker.md`](../app/evidence/port-to-worker.md), the
  emulator and two simulators, behaviour only, workflow `port-to-worker`; PR 870.
* **Every door from the app's memory to our page on iOS** (12-26): [`../app/evidence/iphone-memory-doors.md`](../app/evidence/iphone-memory-doors.md),
  WebKit's source and two iOS 26 simulators, behaviour only, workflow `iphone-memory-doors`; `claude/iphone-memory-doors`
  (from `claude/app-docs-gather`); fixed 2026-12-26; gathered. iOS 27.2: the named buffer live, main thread only, page-aligned (PR 1074). Owed: the app's own data-channel peer.
* **The named buffer as the iPhone's link** (2026-12-27): [`../app/evidence/iphone-named-buffer-link.md`](../app/evidence/iphone-named-buffer-link.md),
  iOS 27.2, 26.5 simulators; `claude/iphone-named-buffer-link`; the scheme stays. Owed: Q5, an iPhone; for
  [its stops](../app/evidence/scheme-check-stops-short.md) (unsettled; no on-time reference) PR 1092; hand-off: no fix (PR 1093); relay bytes as they land: PR 1085.
* **The viewer in a Tauri app** (2026-12-25): [`../native/evidence/viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)
  §Where the start stops; PR 847.
* **What each link costs over a session, beside the page's own WebTransport** (2026-12-25): [`../app/evidence/link-total-cost.md`](../app/evidence/link-total-cost.md),
  one emulator and one simulator, ratios only, the phone's kit (`link-total-cost-kit`) and its commands; workflow
  `link-total-cost`; on `claude/link-total-cost`, draft PR 908 into `claude/app-docs-gather`. The `app` client's
  telemetry and close and the shared ring's overwrite fixed there (`3ab256512`). The S23's links sitting ran 12-26
  (`page-kept-whole.md` §1). Owed: Android's scheme carrier, not built.
* **Computers, every reason but the network** (2026-12-25): [`../app/evidence/computer-native-reasons.md`](../app/evidence/computer-native-reasons.md);
  (from `claude/app-docs-gather`); fixed 12-26; gathered. Owed: where the app stops on iOS 27, then its named buffer; the app's own data-channel peer.
* **The viewer in a Tauri app** (12-25): [`../native/evidence/viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)
  §Where the start stops, workflow `app-shell-tauri-arm`; PR 847.
* **What each link costs over a session, beside the page's own WebTransport** (12-25): [`../app/evidence/link-total-cost.md`](../app/evidence/link-total-cost.md),
  one emulator and one simulator, ratios only, the phone's kit (`link-total-cost-kit`) and its commands; workflow
  `link-total-cost`; on `claude/link-total-cost`, draft PR 908 into `claude/app-docs-gather`. The `app` client's
  telemetry and close and the shared ring's overwrite fixed there (`3ab256512`). The carrier posts from the relay's thread
  (`aeadd76c2`): the port's sends stay on the UI thread; `read.py` reads the two main threads apart (`6d7af16c4`). Owed: the kit of a run at or after
  `aeadd76c2` on the S23; Android's scheme carrier, not built.
* **Computers, every reason but the network** (12-25): [`../app/evidence/computer-native-reasons.md`](../app/evidence/computer-native-reasons.md);
  read, theory, provisional on the receive-cost test on computers; none stands while the phones keep the page, the browser
  stays; with native screens it is a second viewer to keep (fix 12-26, PR 926); `app-on-computers.md`'s Linux claim corrected.
* **The leanest link on the iPhone** (12-25): [`../app/evidence/leanest-link-on-the-iphone.md`](../app/evidence/leanest-link-on-the-iphone.md),
  WebKit's source and three iOS 26 simulators, behaviour only, workflow `link-iphone-lean`; `claude/link-iphone-lean`
  (from `claude/app-docs-gather`, `claude/app-trial-no-socket` merged in); PR 923. Owed: the viewer's scroll load (queued).
* **The page kept whole, the smallest complete app** (2026-12-25): [`../app/evidence/page-kept-whole.md`](../app/evidence/page-kept-whole.md),
  read and counted; `claude/page-kept-whole`, PR 933, its fix reviewed; §8, the app away and back (2026-12-26, workflow
  `page-whole-background`, run 51904392537, one emulator cell), PR 970, reviewed; both gathered. Owed: an iPhone for the
  socket reclaim.
* **The page untouched, its bytes on our own connection** (2026-12-25): [`../app/evidence/page-through-our-proxy.md`](../app/evidence/page-through-our-proxy.md),
  the web view's proxy to `lab/page-relay`, the emulator and the iOS 26.5 simulator, behaviour only, workflow
  `page-through-our-proxy`; PR 909. Its fix's review owed.
* **Every way to share or pass a frame, against the page's own transports** (2026-12-25):
* **The page kept whole, the smallest complete app** (12-25): [`../app/evidence/page-kept-whole.md`](../app/evidence/page-kept-whole.md),
  read and counted; `claude/page-kept-whole`, PR 933, its fix reviewed; §8, the app away and back (12-26, workflow
  `page-whole-background`, run 51904392537, one emulator cell), PR 970, reviewed; both gathered. Owed: the S23's kit for
  the loopback link; an iPhone for the socket reclaim.
* **The page untouched, its bytes on our own connection** (12-25): [`../app/evidence/page-through-our-proxy.md`](../app/evidence/page-through-our-proxy.md),
  the web view's proxy to `lab/page-relay`, the emulator and the iOS 26.5 simulator, behaviour only, workflow
  `page-through-our-proxy`; PR 909. Reviewed: the server end's address and safety lines corrected in place; its fix's review owed.
* **Every way to share or pass a frame, against the page's own transports** (2026-12-25):
  [`../app/evidence/link-share-or-pass.md`](../app/evidence/link-share-or-pass.md); read at Chromium 162.0.8239.0 and
  WebKit-7626.1.17.10.8, nothing run; Android's port ties the page's WebTransport (3 + D) above 64 KiB and costs one
  more at or below (4 + D, a floor; corrected 12-25), its shared memory beats it (1 + D); on iOS the scheme ties it and both pass the page's main thread. Owed: the lean ring and the lean iPhone link.
* **The links' S23 sitting** (12-26): [`../app/evidence/link-total-cost.md`](../app/evidence/link-total-cost.md)
  §The S23 sitting, pre-registered at `27529b50e`: the bar (`ws` against `wt`), the total, a 25-minute budget, one
  resumable command and `table.py`; kit `links-phone-kit` and its dry run on an emulator, workflow `links-phone-kit`; on
  `claude/links-phone-kit`, draft PR into `claude/ring-fewer-notices`; corrected in place 2026-12-26 at `3625bb87d` (the server on `bbr-bound`, review B1); dry run 51923069213 green. Gathered. Ran on the S23 12-26 (`page-kept-whole.md` §1).
* **Apple's QUIC move** (12-27): `.handover` documented for QUIC (WWDC22 10078), untried; the pages corrected in place,
  `claude/features-apple-quic-moves`, PR 1068.
* **Route A's downsides** (2026-12-27): [`../app/evidence/route-a-downsides.md`](../app/evidence/route-a-downsides.md), not
  run; `claude/route-a-downsides`, PR 1072; first link as `page-kept-whole.md` §1. Owed: the page's process forced to end.
* **Not gathered:** `claude/paint-under-page-android`, `claude/webview-fetch-fill-cell` (own client and server code, an old base).

* **The routes with no link inside the app; every way the page and a native part talk** (12-25):
  [`../app/evidence/routes-without-a-link.md`](../app/evidence/routes-without-a-link.md) and its §7; theory, provisional;
  PRs 848, 853, each review's blockers fixed in place. Owed: messages only (K-h) on Android (queued).
* **Every channel inside a native app, the frameworks, the routes searched wide, our logic in an engine with no web view,
  every route by every channel** (12-25): [`channels-native-code.md`](../app/evidence/channels-native-code.md),
  [`channels-cross-platform.md`](../app/evidence/channels-cross-platform.md), [`routes-wide-search.md`](../app/evidence/routes-wide-search.md),
  [`engine-without-web-view.md`](../app/evidence/engine-without-web-view.md), [`routes-by-channel.md`](../app/evidence/routes-by-channel.md);
  theory, provisional; PRs 864 to 868. Owed: the planner on one engine.
* **Every channel on computers** (12-25): [`../app/evidence/channels-desktop.md`](../app/evidence/channels-desktop.md),
  read; PR 875, reviewed, no blocker.
* **A view our GPU painter draws in a Valdi screen, and in a Skip one** (12-25): [`routes-wide-search.md`](../app/evidence/routes-wide-search.md) §7;
  PR 878, reviewed, no blocker. Owed: Valdi's trial of behaviour (queued).
* **One real iPhone without owning one** (12-25): [`iphone-by-the-minute.md`](../app/evidence/iphone-by-the-minute.md); PR 881; closed (the owner).
* **Can the app be Rust completely** (2026-12-25): [`../app/evidence/rust-only-how-far.md`](../app/evidence/rust-only-how-far.md);
* **One real iPhone without owning one** (12-25): [`../app/evidence/iphone-by-the-minute.md`](../app/evidence/iphone-by-the-minute.md);
  read; PR 881, reviewed; closed by the owner's rule (12-25).
* **Can the app be Rust completely** (12-25): [`../app/evidence/rust-only-how-far.md`](../app/evidence/rust-only-how-far.md);
  read; PR 889, reviewed, no blocker.
* **The product's features by route, our Rust holding the connection** (12-25): [`../app/evidence/features-native-routes.md`](../app/evidence/features-native-routes.md);
  read; PR 888, fixed at `ddbddd48a`, its fix's review owed.

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and B's and C's memory and processor; §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §The owner's choices.
