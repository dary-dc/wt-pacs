# App

Last verified 2026-12-26 (the picture against the frame loop on `claude/viewer-scroll-frames-ios`; the app's pages gathered onto the release in one merge, `claude/app-docs-gather`; the iPhone's leanest link on `claude/link-iphone-lean`; the viewer's scroll hold on `claude/viewer-scroll-hold-fix`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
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
  (from `claude/app-docs-gather`, `claude/app-trial-no-socket` merged in); PR 923. Its §Results 3 to be corrected (queued).
* **What holds the viewer's main thread in a scroll on iOS** (2026-12-25): [`../app/evidence/viewer-scroll-hold.md`](../app/evidence/viewer-scroll-hold.md),
  three iOS 26 simulators, behaviour only, workflow `viewer-scroll-hold`, run 51860602448: the earlier hold was the probe's
  message channel (0.02–0.67 on an empty page); the viewer holds 0.04–0.12, its code at most 2.4 %; nothing removed;
  `claude/viewer-scroll-hold-fix` (from `claude/release-v0`, PR 923's branch merged in); PR 928. Owed: whether our two
  workers' channel waits the same way per frame (queued).
* **Does the picture follow the page's slowed frame loop on iOS** (2026-12-26): [`../app/evidence/viewer-scroll-frames.md`](../app/evidence/viewer-scroll-frames.md),
  WebKit's source and three iOS 26 simulators, behaviour only, workflow `viewer-scroll-frames-ios`, run 51883261759: with
  no paint drawn the loop slows as much (88–248 frames a scroll phase against the viewer's 80–261, the empty page's
  160–300); a paint goes to the UI process outside the loop (theory); nothing changed; `claude/viewer-scroll-frames-ios`
  (from `claude/viewer-scroll-hold-fix`). Owed: the phone row reads the loop's gaps beside the paints.
* **The viewer in a Tauri app** (2026-12-25): [`../native/evidence/viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)
  §Where the start stops, workflow `app-shell-tauri-arm`; PR 847.
* **Not gathered:** `claude/paint-under-page-android` and `claude/webview-fetch-fill-cell` (their pages rest on client and
  server code of their own, on a base 980 commits behind the release).

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
