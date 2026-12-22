# Native

Last verified 2026-12-22 (the phone harness), 2026-12-21 (the app shell, the migrating client, `lab/switch-client/`, the app shell probe), 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
Last verified 2026-12-22 for the emulated switch run and its fix (§In flight), 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
Last verified 2026-12-22 for the iOS shell entry; 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
Last verified 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise; the app shell probe 2026-12-21 (its timed local links), on an emulator 2026-12-22 (fixed after review the same day). **Work state: paused** (the owner, 2026-11-15:
"for now, we are pausing the native path. we will merge it, and in the future keep experimenting with it"). No row
builds or measures it; the crate rides the merges, off the served path. What was found and how to resume:
[`../native/README.md`](../native/README.md) §Status.
The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The native design, its decisions and results:
[`../native/README.md`](../native/README.md) (§6 the measurements and their results, §7 the decisions), [`../native/quic.md`](../native/quic.md);
the browser client's design it mirrors: [`../client/design.md`](../client/design.md); the results folded 2026-11-14:
[`../client/evidence/native-client-milestones.md`](../client/evidence/native-client-milestones.md),
[`native-window-against-browser.md`](../client/evidence/native-window-against-browser.md),
[`native-client-parity.md`](../client/evidence/native-client-parity.md). Its decisions: the README's §7.

## Goal

A native client without the browser's limits, for HTJ2K and AV1, computers first and phones last, that earns its place
only where it beats the browser on a measurement.

## In flight

* **An app shell around the page** (2026-12-20): Tauri 2 with a loopback relay recommended provisionally:
  [`../native/evidence/app-shell-options.md`](../native/evidence/app-shell-options.md), draft PR 575 into `claude/release-v0`;
  its two unknowns read in Chromium 153 and WebKit source with the probe's pre-registered checks (§9; draft PR 581 into
  `claude/app-shell-options`); each blind review's blockers corrected the same day (B1, B2), the last review owed.
  Android isolates with the allowlist on WebView 153+ and a `Document-Isolation-Policy` header; WKWebView installs the
  `SharedArrayBuffer` global only on a page loaded through the network, while an app-scheme page still shares memory with
  workers through a shared `WebAssembly.Memory`; WebView does not gate loopback, WKWebView blocks it from an `https` page;
  the product's cine needs no `SharedArrayBuffer` (only `configOf`'s guard does).
* **`lab/switch-client/`** (2026-12-21, draft PR 585, reviewed, no blocker): native reconnect against native migration
  and the do-nothing control (`--mode reconnect|migrate|none`), rtnetlink or stall trigger, paced or fill asks, a row per
  event; Linux x86_64 and Android aarch64; an emulated switch in network namespaces ran here (it works, no time claimed;
  README). Owed: a run on a device by `docs/native/evidence/native-migration.md`'s protocol (another row's). Its phone
  harness (2026-12-22, `claude/native-switch-harness`, draft PR 615 into `claude/lab-tools`; reviewed, its blocker and
  minors fixed the same day, the fix's review owed): `phone.py`, the setting, the Wi-Fi command, binding by
  `android_setsocknetwork`, the seeded blocks, Wi-Fi on after every cycle and a cycle without it skipped; the client's
  `cpu` row each second for §5.3's saturation rule; fake adb and aarch64 build only.

* **The local link's cost, page to native part** (2026-12-21; with three other studies on `claude/release-studies`, a draft PR into `claude/release-v0`):
  [`../native/evidence/local-link-cost.md`](../native/evidence/local-link-cost.md), theory only; none of the three links
  binds on the 2026-12-10 LTE rows; reviewed blind 2026-12-21 (PR 593), its findings closed the same day (the Android
  WebSocket's reads after a gap, the checks W1t and W1r restated), the fix reviewed with no blocker and its minors closed; owed: the timed probe checks of its §5.
* **The switch arms on an emulated switch** (2026-12-22, `claude/native-switch-emulated`, draft PR 613 into
  `claude/release-v0`): `native-migration.md` §5.1 I1–I4 and §5.2 run with `lab/switch-client/` at `3687932f5`, netem on
  GitHub's Linux runner, 960 runs: I1–I4 as predicted, every bound arm moves or re-dials and none is moved passively, C0
  dies during a fill (78 of 80); the page, the rows and the verdict:
  [`../native/evidence/migration-arms-emulated.md`](../native/evidence/migration-arms-emulated.md). Its blind review
  found D1 not make-before-break on Wi-Fi appears; fixed in `lab/switch-client/` (`3cf8ed38b`) and the four
  Wi-Fi-appears cells rerun (run 50964160084, 320 runs, captures kept), C0's fill scoped and struck for the phone's
  fill, the page corrected in place. Owed: the fix's blind review; the phone harness (`claude/native-switch-harness`)
  carries the earlier D1 and needs the same fix; the phone run (§5.3), another row's.
* **`client/native/`** rides `claude/unified-client` to `main` through #367 then #250 (the owner's word). It is not
  served by the image nor used by the page. Fresh cloud sessions skip the gate's lavapipe and Xvfb steps by name.
* **Lab settings inside the product window**: `window.rs` carries `--cine-hz`, `--busy-ui-ms`, `--steps`,
  `--steps-via`, `--stamp-painted` (off by default), and `count.rs` stamps every hop always; the cleaning rule says no
  lab code in product modules. Owed: an inventory of each setting and its move (a lab example or a `lab` feature) as
  a draft PR; the owner's yes before any removal.
* **Keep the crate on `main`, or off until the shape is decided**: the owner's; removing it touches the workspace, the
  lockfile, the image, the server's `wt-pacs/1` ALPN and the gate.
* **Off the default paths** (2026-12-05, `claude/native-off`, draft #496 into `claude/release-2026-12-04`, for the release after, unreviewed): the server offers
  `wt-pacs/1` only under `--raw-quic`; the crate is out of `default-members` (`-p native-client` builds it, as the gate
  does). The image still copies the crate, which the workspace needs to resolve.
* **The app shell probe** (2026-12-21, draft #584 into `claude/release-v0`, reviewed, no blocker):
  [`lab/devices/app-shell-probe/`](../../lab/devices/app-shell-probe/README.md), an Android `WebView` app recording
  isolation, a streamed app response, and the cost of each local link (loopback WebSocket, app scheme, reply proxy idle
  and busy, message port, shared-buffer message) at 262 144 B frames and a 34 MB fill, interleaved by round, against
  `claude/local-link-cost` §5's pre-registered checks. Built, unit tests and desktop smoke green. iOS is not probed.
  Owed: the run on the owner's phone.
* **The page in an app, its local link timed** (2026-12-22, `claude/relay-hop-cost`, draft PR into `claude/release-v0`):
  `lab/loopback-relay` relays the page's WebSocket onto raw QUIC; the product's page over it against its own session
  in headless Chromium, four emulated links. Results and limits:
  [`../native/evidence/relayed-page-cost.md`](../native/evidence/relayed-page-cost.md). Reviewed 12-22: the first-frame claim corrected in place (the direct arm lacked the opening ask), the minor
  findings folded in. Owed: its line in
  [the native design](https://github.com/dary-dc/wt-pacs/blob/claude/lab-tools/docs/native/design.md)'s §Open 4 (on `claude/lab-tools`, PR 601, not on this branch); the gate's run on
  CI (this container lacks `wasm-pack`).
* **The app shell on iOS, on a simulator** (2026-12-22, `claude/local-link-ios`, draft PR into `claude/release-v0`):
  the iOS checks of the app-shell probe run on a macOS runner's simulator, iOS 18.6 and 26.2;
  [`../native/evidence/ios-shell.md`](../native/evidence/ios-shell.md). Owed: its blind review; a device to confirm;
  the owner's word on relaxing the client's isolation guard inside an iOS app.
* **The app shell probe** (2026-12-21, draft #584 into `claude/release-v0`): [`lab/devices/app-shell-probe/`](../../lab/devices/app-shell-probe/README.md),
  an Android app with a plain `WebView` that records isolation (with and without the allowlist), a streamed app
  response, and the cost of a loopback WebSocket, a message port and a reply proxy for the client inside an app (the
  unknowns of #575), in two builds targeting API 37 (cleartext allowed by config, and the platform default). Built and
  smoke-tested in the cloud; both reviews' findings closed 2026-12-21; owed: the review of the second fixes, then the run on the owner's phone,
  judged by the checks pre-registered in a dated section of the app shell study. iOS is not probed.
  Extended 2026-12-21 with *Local links, timed* (`page/links.js`): every Android link (loopback WebSocket, the app's
  scheme, the reply proxy idle and behind a busy UI thread, the message port, the shared-buffer message where offered)
  timed at 262 144 B frames and a 34 MB fill, interleaved by round, against the local link cost study's §5 checks
  (branch `claude/local-link-cost`); its protocol and verdict rule fixed in the work ledger before any run. Built,
  unit tests and desktop smoke green, mutants caught. Reviewed 2026-12-21: one blocker (the fill thresholds were the
  study's 16-frame bands for a 130-frame fill) and minor findings, all closed 2026-12-21: the thresholds restated from the
  study's script at 130 frames, the frame rule allowing half the clock bracket, the clock mapping tested in the smoke.
  Owed: the review of those fixes, then the run on the phone.
  On an Android 16 emulator in CI (2026-12-22, draft #618 into `claude/app-shell-probe`, branch `claude/local-link-emulator`):
  every functional check of the probe and of the local links, behaviour only, on the image's WebView and a Chromium
  snapshot's; results in [`../native/evidence/app-shell-emulator.md`](../native/evidence/app-shell-emulator.md). It found
  the echo listening on `::1` only (fixed there: it binds `127.0.0.1`) and the first two buttons under the action bar from
  targetSdk 35 (not fixed: the phone's run needs it fixed or another way to press them).
  Reviewed 2026-12-22: one blocker (a personal path in the workflow, failing the gate's check), fixed 2026-12-22 with the
  page's three wording findings; owes the fix's review.
* **Seen, not traced**: in a `view` cine run with `--check` each frame was decoded twice; a failed cache write still
  marks the frame written. Theory first, then a failing test.
* **A client that keeps its connection across a network change** (2026-12-21, documents only): four candidates, each at
  its best, the runs that choose, the choice open: [`../native/design.md`](../native/design.md) §Open 1–5,
  [`../native/evidence/migrating-client.md`](../native/evidence/migrating-client.md); `claude/migrating-client-design`, draft PR 587,
  reviewed blind 2026-12-21 (an advocate per candidate); its findings closed on the same PR 2026-12-21: B on Android
  written with a request held open and put in the runs that choose, C's UI cost per app shape, D's liveness check
  (theory), the bound's and the Apple elimination's wording. The fixes' blind review 2026-12-21: all closed, no blocker; one minor (C on a phone re-opens the shape the owner decided 2026-10-29, say so) and four nits, owed at the next edit. Owed: a `design.html` beside [`design.md`](../native/design.md),
  the design drawn (`CLAUDE.md` §Docs), once the review holds.

* **Reconnect against migrate, theory and protocol** (2026-12-21, `claude/native-migration-theory`, draft PR into
  `claude/release-v0`, unreviewed): [`../native/evidence/native-migration.md`](../native/evidence/native-migration.md),
  the OS signals, quinn's rebind at the lab's pin, what a command-line client over `adb` can reproduce, the predicted
  waits per arm and switch, and the pre-registered emulated and phone runs. PR 582; reviewed blind 2026-12-21 (four
  blockers), fixed 2026-12-21 in place: arm E's cost under the server's amplification limit, the arms' sockets bound
  before the switch, a fill state on the phone with its own rule, the always-on setting interleaved, the dual-stack
  reset. Owed: the fix's blind review; the switch client (`lab/switch-client/` on PR 585 at `3687932f5`, built beside it) run by that protocol,
  interventions first: it binds by source address, so the phone's binding by `netId` (§4, I8) is owed by it.
  network-change.md's native-migrating row (`R + X(F)`) carries the same amplification-limit gap, for that file's line.

* 2026-12-22: the native studies' code claims re-read at `claude/release-v0` (`claude/old-base-audit`, draft PR, review
  owed): the app shell's fetch list gains the visit report and the dialling link, which the shell opens without its dialling
  fields; the pinned quinn crates' diffs leave every quote unchanged.

* **Which ways keep a reader's frames coming across a network change** (2026-12-21): a survey beyond the design's A–D on
  `claude/migrating-client-design`, and whether the goal is the reader's wait rather than migration:
  [`../native/evidence/candidate-discovery.md`](../native/evidence/candidate-discovery.md), `claude/candidate-discovery` (PR 596)
  merged into `claude/release-studies`; blind-reviewed and corrected 2026-12-21 (a ninth family, I, a device tunnel
  that roams; the window's depth per round); the correction reviewed with no blocker and its minors closed 2026-12-21
  (a family change after the preferred address is a re-dial; the operator's ATSSS named, outside the product's reach).

## PRs

| PR | what | state |
| --- | --- | --- |
| #367, #250 | the demo tip, then `claude/core`, into `main` | open; the owner's word |
| #277, #278 | parity with the browser's display controls and cine; the window timed against the browser (interim) | on `claude/core-fold-2026-10-30`, unreviewed as product |
| #584 | the app shell probe (`lab/devices/app-shell-probe/`) | draft; the local links' review fixes owe their review |
| #618 | the probe on an Android emulator in CI; the echo's IPv4 bind; the smoke's stamp check | draft; review's blocker fixed, owes the fix's review |
| #211 | step 1's lab check behind the relay (`claude/native-core-2`) | open; run 2026-10-28, a tie ([`../client/evidence/native-client-wire-parity.md`](../client/evidence/native-client-wire-parity.md)); whether a tie closes step 1 is the owner's |

## Owed runs

All paused with the line; the order to resume them is [`../native/README.md`](../native/README.md) §Status.

* **For the migrating client** ([`../native/evidence/migrating-client.md`](../native/evidence/migrating-client.md) §4): the
  switch client emulated then on the phone (PR 585), the Android WebView probe (PR 584), the split of the browser's wait
  (PR 583), the phone's cells with stock HTTP/3 for B on Android (the fetch arm, PR 586); then a head-to-head on one
  phone, A or C against B on Android (a request held open) against D at its best, pre-registered 2026-12-21
  ([`../native/evidence/migrating-client.md`](../native/evidence/migrating-client.md) §5): it waits for B's held request
  at the pace (the fetch arm) and D's three changes, built and reviewed, and for the runs above. Its blind review 2026-12-21
  found two blockers, one major, four minors and two nits; all closed in §5 the same day (B's held request carries no
  frame, the frames one GET per ask; Q ranked with the lag from its rtnetlink notice to the OS's default-network event;
  the setting contrast paired within a block and split; D's liveness check fixed and dry-run first; a refuter per ranked
  cell; a lead above 0.17 s; a commanded switch only). The fixes' blind review 2026-12-21: all closed, no blocker;
  one major (H7's polled fallback adds the poll period to a wait that already holds it), two minors (Q's lag stated in
  §5.7 and the refuters; the held response's rate fixed and in H4) and two nits, owed before any run.
* **The local links on the phone** (the phone session's, after the review of its fixes): *Local links, timed* once, on
  charge, about 25 minutes; W1r's read sizes need a WebView net log taken outside the probe.

* **The view-worker design natively**, pre-registered in [`../native/README.md`](../native/README.md) §The comparison
  and never run: owed the runner (a Williams square with an A/A arm, the relay cells, 1-core pinning, the `/proc`
  saturation guard, `VmHWM`) and the synthetic 3328 × 4096 series; a build, then the run by a session that wrote
  neither.
* **The fill on one Android phone** against Chrome on the same phone, after the ARM decoder port
  ([`../decode/README.md`](../decode/README.md) §Not yet tried); its inputs the phone session's runner and the phone
  run's link profile. The iOS stage runs only if it shows a gain the browser lacks.
* **The painter's proof and the fill on a GPU desktop** (the owner's machine): the first numbers that are not software
  rendering.
* **Transport** ([`../native/quic.md`](../native/quic.md) §6): which native clients reach the server; the macOS receive
  path (no Apple hardware here).

## Waits for the owner

Whether and when to resume: paused 2026-11-15, the web's mobile options explored first (the owner;
`claude/work-ledger:docs/queue-client-2026-11-14.md` amendments 18, 19; #396), and 10 bits on hardware the goal, for
which the native planes rank first on phones (`claude/hw10-routes:docs/decode/hardware-10bit.md`, #392).
Any merge, close or removal (the lab settings, the crate, #277, #278, #211); [`../native/README.md`](../native/README.md)
§7's open decisions (the cache's policy, the intended use with a regulatory specialist, distribution); a toolkit or a
transport choice; the crate's workspace membership.

## Pointers

`docs/native/` (`README.md` §§2–8, `quic.md`, `quic-compared.md`), `docs/WIRE.md` §The raw QUIC mapping,
`docs/glossary.md` (native cache, paint thread, credit, hop, `wt-pacs/1`), `lab/window-harness`, `scripts/gate.sh`'s
native steps, `README.md` §Prerequisites; `claude/demo-clean:docs/reviews/experiments-off.md` item 10,
`claude/merge-plan:docs/reviews/merge-plan.md` §4, `claude/lines-ready:docs/reviews/lines-ready.md` §7.
