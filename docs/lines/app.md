# App

Last verified 2026-12-31 (the first packets on the new network lost, `lab/migration` third table and page §8, fixed after its review); 2026-12-31 (what decides whether a connection that never rebinds goes on, `lab/migration` second table); 2026-12-30 (a connection that moves without rebind, `lab/migration`); 2026-12-27 (a redial asks only what is owed); 2026-12-26 (how the relay names its series, a proposal, #969 in gather 12); 2026-12-25 (the browser under test named by its package; the app's pages gathered onto the release in one merge, `claude/app-docs-gather`). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
[`../app/README.md`](../app/README.md).

## Goal

The reader's viewer in a phone app on Android and Apple devices, going on across a network change, frames exact, no
slower than the browser's viewer, the least new code to keep, the browser a way back.

## In flight

* **A connection that moves without `rebind`** (2026-12-30): [`../../lab/migration/README.md`](../../lab/migration/README.md),
  five cases on an emulated switch, 25 of 25, behaviour only; draft PR 1104 into `claude/release-v0`. Its blind review
  found two causes removable without a failure; fixed 2026-12-30 (each connection keeps its port; the silent move is the
  keep-alive's), the rebind and pause-dropped mutants now fail; the fix's blind review queued.
  The gate here stopped at its prerequisites (the WASM client unbuilt in the container); CI on the PR is the gate's run.
* **What decides whether it goes on, and how soon** (2026-12-31): [`../transport/evidence/migration-by-the-system.md`](../transport/evidence/migration-by-the-system.md),
  the README's second table on `claude/migration-what-decides-it` (PR 1104 merged in), draft PR 1105 into `claude/release-v0`;
  six cases 30 of 30, the receive-only shares, one mutant per case, qlog packet numbers; `moves-ipv6` owed a host with
  IPv6. Its blind review held two blockers, fixed in place 2026-12-31: TCP's refusal at its kernel source (page §4, with the
  address-kept rows) and the 15 s ping's derived wait in `../native/design.md`; the fix's blind review queued.
* **The first packets on the new network lost** (2026-12-31): page §8 and the README's third table, same branch and PR 1105;
  a 2 s drop of the server's packets on the new link, idle limit 30 s, five cases 25 of 25 and 6 of 6 cuts that moved
  first; one mutant per case. Every client that went on sending moved again after quinn gave the first move up at
  3.07 s; the one with nothing more to send timed out. The native keep-alive's options tabled in §8, none chosen.
  Reviewed blind (two blockers); fixed 2026-12-31 on the same branch: moves and give-ups counted from quinn's own log,
  `lost-owed-ack`'s `stayed` runs checked against the hold's input count, rerun (25 side by side, 5 more cuts, 100 of
  `lost-keep-alive`), §8 corrected in place, the README's results cut to a pointer. Its review queued.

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
  the fallback form (`LINK=fallback`) among them, its server and the page kept's relay told at launch; PR 844 (reviewed at
  `273c00677`, in gather 11); nothing on a phone.
* **The browser under test by its package** (2026-12-25): every lab script that drives a browser over adb attaches only to
  the DevTools socket answering as the package named, none taken by default on a phone, and `bench_read.py` prints
  *undecided* where the page's table says neither tie nor gap ([`../../lab/phone/README.md`](../../lab/phone/README.md)
  §Which browser DevTools reaches); `claude/phone-chrome-by-package`; tests with a fake `adb`; no emulator run; PRs 913, 914 (the emulator scripts too), in gather 11.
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
* **The viewer in a Tauri app** (2026-12-25): [`../native/evidence/viewer-in-tauri.md`](../native/evidence/viewer-in-tauri.md)
  §Where the start stops, workflow `app-shell-tauri-arm`; PR 847.
* **How the app's relay names its series** (2026-12-26): [`../design/raw-quic-series.md`](../design/raw-quic-series.md);
  read, a proposal for the owner: the relay dials WebTransport, no server change owed; reviewed, its link and the tie's scope fixed (per frame: theory), the fix reviewed; #969 in gather 12.
* **A redial asks only what is owed** (2026-12-27): `client/native::view::sessions` gives a new session the want less
  what it delivered; [`idle-session-redial.md`](../native/evidence/idle-session-redial.md) §A redial asks only what is owed;
  `claude/native-redial-owed`, reviewed, in gather 15 (`claude/release-gather-15`). The React Native trial core's own
  stand-in (PR 1011's branch) is removed there once this lands.
* **Not gathered:** `claude/paint-under-page-android` and `claude/webview-fetch-fill-cell` (their pages rest on client and
  server code of their own, on a base 980 commits behind the release).

## Owed

* The page's own WebTransport in each web view, from Android's loopback origin and on iOS 27 (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
