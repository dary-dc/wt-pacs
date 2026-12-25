# App

Last verified 2026-12-25 20:55 (each way judged on cost, upkeep and exposure; its cost to the device on an emulator). **Work state: documents, and lab trials on emulators and simulators.** The design and its evidence:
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
  per way and sub-option on what it keeps, its transport's server cost (NATIVE-LOAD-RUN), who maintains each
  dependency, the stores' rules, exposure and what breaks it; read, not run; on `claude/app-options`, PR 707; its blind
  review next.
* **What each family costs the device** (2026-12-24): [`../app/evidence/client-cost-emulated.md`](../app/evidence/client-cost-emulated.md),
  the page kept, Compose and the viewer in Chrome on one emulator, PSS and processor per visit, ratios only;
  `claude/app-client-cost` from `claude/app-options`, job `app-client-cost.yml`; protocol pushed before any run;
  measured: 21 of 21 visits exact, the page kept 1.98 × Compose's memory at peak, 1.73 × its processor, Chrome the same;
  its blind review next.

* **The page inside an app, on a phone: the kit and the commands** (2026-12-24): `claude/app-shell-phone-cell` from
  `claude/app-client-cost` with `claude/release-v0` merged, job `app-shell-phone-cell.yml`: the shells' and Compose's
  APKs (Compose for arm64-v8a) with the series they bundle and their SHA-256, the commands for
  [`viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md) §On a phone,
  [`client-cost-emulated.md`](../app/evidence/client-cost-emulated.md) §On a phone (its phone decision table and kill
  rule, pre-registered) and [`decoders-in-app-shell.md`](../native/evidence/decoders-in-app-shell.md) (pre-registered),
  each run once on an emulator (run 51681425642: every command ran; one finding acted on in the release's serve.sh); draft PR
  844 into `claude/release-v0`; nothing on a phone. Its review's fix (12-25): other apps' web view processes out of the
  page kept's cost and kills (the emulator's peak ratio 1.90 ×, recomputed), A3's table the plan's, the laptop serves A,
  A5's commands; the shell has no WebSocket fallback, so A5 waits on the queued fallback form. Its blind review next.
  The fallback form (12-25): `LINK=fallback`, the product's `ts` client to the server with its WebSocket served, A5 run in
  it with UDP passing and dropped on the emulator (run 51725595071: WebTransport 5 of 5, dropped the WebSocket 5 of 5, all exact).
  Its review's fix (12-25): the plan's A5 and the page's A5 commands now both the fallback form's; its review next.
  The fix review's fix (12-25): the plan's A3 at the recomputed 1.90 × (bound 2.05), an `am_kill` of a sampled web view
  pid tested, a web view process started mid-visit named as a limit; the gate owed (no WASM toolchain here); its review next.
  The server told at launch (12-25): the kit's fallback APK takes its server's transport file as a launch extra, so A5
  runs from the kit with no Gradle or SDK, UDP met by a silent port with no sudo (run 51802860263: as predicted, the
  rule and the port agree); the gate owed (no WASM toolchain here); its blind review next.
  The page kept told its relay at launch (12-25): the kit's page kept dialled the emulator's `10.0.2.2`; now `run.sh`
  tells it `127.0.0.1` (`kept-relay.patch`, run 51823578306: 6 of 6 through `adb reverse`, the mutant stops at its first
  visit); the kit for A3 is that run's; CI's gate green; its blind review next.

* **The page kept on one iPhone: the cell's table, its kit and its commands** (2026-12-25):
  [`../app/evidence/iphone-cell.md`](../app/evidence/iphone-cell.md), `claude/iphone-cell-kit` from
  `claude/app-shell-phone-cell`, job `iphone-cell-kit.yml`: decision.md §4's refutations as eight outcomes with a bound
  each, pushed before any run; the kit is the existing iOS shell (`lab/viewer-shell/ios/cell.sh`), Safari on the same
  phone as the control, both through the product's `ts` client to the Mac; for a borrowed iPhone and a Mac only (no let
  phone reads the web process's memory), free; dry run on the iOS 26.5 simulator (runs 51814722911, 51823209339,
  51833092367): every visit ran, and an altered frame, a stopped web process and a killed one each reached their row; the
  phone's memory reading (Instruments) not dry-run; nothing on a phone; draft PR 896. Reviewed blind; fixed 12-25: no step needs
  a phone or a Mac at hand, rows 5–8 read on a phone's rows only, each row leads where decision.md §4 says, every kill,
  void and bound tested and mutated. Its review next; a free cloud trial only on the owner's word.

## Owed

* The page's own WebTransport in each web view (queued); a change with a frame on the wire; any change on iOS, `.handover` on a `Network.framework` part among them; the
  browser's viewer with frames held ahead; .NET MAUI and full Rust named, not planned; every way on a phone, timed, and its memory and processor (the emulator's ratios to check); §5.2's iOS copies, version and stop cells from §9.5's scheme advocate.
* The owner's choices: [`../app/README.md`](../app/README.md) §Open.
