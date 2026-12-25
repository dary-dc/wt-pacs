# Native

Last verified 2026-12-24 (the reconnect-only cases, the memory rule's design, phones first; which phone first: §Waits for the owner; the visit count of Apple devices; when an app hears a network change), 2026-12-23 (the probe's loopback fix onto the release), 2026-12-22 (the studies gathered on `claude/release-gather-studies`, draft PR #624; the phone harness's make-before-break, #615), 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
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

A native client without the browser's limits, for HTJ2K and AV1, phones first and computers second (corrected 2026-12-24,
[`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product), that earns its place only where it beats the browser on a
measurement.

## In flight

Finished entries leave this file; the longer 12-22 text: `git show f09556301:docs/lines/native.md`.
* **Merged 2026-12-24:** the cases only a reconnect serves (#821, [`../native/evidence/reconnect-only-cases.md`](../native/evidence/reconnect-only-cases.md);
  owed: the owner's run of `lab/visit-report/pauses.py` on the deployment's reports); the memory rule that follows the device, a
  design (#820, [`../native/evidence/memory-that-follows-the-device.md`](../native/evidence/memory-that-follows-the-device.md); owed: peak resident memory by part, the phone test of its §5); phones first in the pages (#824).
* **When an app hears a network change** (2026-12-24, `claude/app-network-callback-times`, draft PR into
  `claude/release-v0`): a logging app, `D_os`'s reader and the page, pre-registered before the emulator's behaviour
  run: [`../native/evidence/network-callback-times.md`](../native/evidence/network-callback-times.md). The review's fix
  (`claude/app-network-callback-times-fix`, draft PR into it, 12-24): a move to no network heard by an `onLost` before
  the line, the log's clock checked. Owed: its review; the phone's run, beside the planned network-change sitting's switches.
* **The phone harness** (#615, `claude/native-switch-harness` `8cf66ed85`): a `close` row when the old connection
  closes after the new one is up; the aarch64 client built in CI with its sha256 (`.github/workflows/switch-client-android.yml`).
* **`native-fill` closes on every exit** (2026-12-23, `claude/native-fill-close`, draft PR into `claude/release-v0`): it
  returned before its CONNECTION_CLOSE left about three exits in four, so the server held the place to its idle timeout;
  `Session::close` now awaits the endpoint's idle, at most 1 s. Test `client/native/tests/exit.rs`. The lab's `cold_fill` awaits that close too (2026-12-23;
  unawaited, the now-async close never ran); its review is owed.

* **The server bound before it serves** (2026-12-24, `claude/server-bound-address`, draft PR into `claude/release-v0`):
  `BoundServer::bind` then `serve`; `--port 0` read back, so the native client's and the switch-client's test servers no
  longer probe a port; `series-probe`'s test reads the port from the banner. The server's own tests bind port 0 and dial the port read
  back (2026-12-24, `claude/server-test-ports` on top of it, draft PR into `claude/server-bound-address`).

* **A frame cut by the app link's loss** (2026-12-24, `claude/truncated-frame-owed`, draft PR into `claude/release-v0`):
  the contract's `aCutIsTheSessionsLossOnlyAtItsEnd` and a downloader test; the trial's app carrier fixed on
  `claude/truncated-frame-owed-port` (`6204ea562`); the port's change visit rerun on `claude/truncated-frame-owed-run`.
  The link check's fail on `docs/CLIENTS.md` closed by the page's commit beside its path (2026-12-24).

* **A Compose Multiplatform app, tried** (2026-12-23, `claude/app-trial-compose`, `lab/compose-app/`): the core over
  UniFFI painting into the platform's view, on an Android emulator and the iOS simulator
  ([`../native/evidence/compose-app.md`](../native/evidence/compose-app.md)), PR 734, reviewed; with PRs 720 and 738
  in `claude/release-gather-2` (2026-12-23), the lab lock resolved again and `lab_lock_follows_root` empty. Owed: one copy
  of `display.rs` and `decoders.sh`, now in both `lab/rn-app/core/` and `lab/compose-app/core/`.

* **The studies gathered** (2026-12-22): `claude/release-gather-studies`, over #623, holds each one below at its reviewed
  commit (#601 with #585 and #584, #615, #597, #611, #613, #616, #618, #600); draft PR #624, its blind review next.
* **Where the page's boundary with a native part sits** (2026-12-22, survey, nothing run): six options by boundary;
  the wire (a), one Rust source (d) and, on Android only, shared memory (b) worth a trial, each named on an emulator;
  a shipped engine and a helper app ruled out on iOS by sourced constraints
  ([`../native/evidence/native-parts.md`](../native/evidence/native-parts.md), `claude/native-parts-survey`, draft PR 630);
  corrected 12-22 after its blind review (iOS's binary route by the app's scheme restored), its fix review next.
* **An app shell around the page**: Tauri 2 with a loopback relay recommended provisionally
  ([`../native/evidence/app-shell-options.md`](../native/evidence/app-shell-options.md), PRs 575 and 581, the last review
  owed). The local link's cost, theory only ([`local-link-cost.md`](../native/evidence/local-link-cost.md), #597); the page
  over `lab/loopback-relay` against its own session, timed in headless Chromium
  ([`relayed-page-cost.md`](../native/evidence/relayed-page-cost.md), #611; owed: its line in the native design's §Open 4).
* **The app shell probe** (`lab/devices/app-shell-probe/`, #584 in #601): isolation, a streamed app response and every
  local link timed against the local link study's §5 checks. On an Android 16 emulator in CI, behaviour only (#618,
  [`app-shell-emulator.md`](../native/evidence/app-shell-emulator.md)). Since 2026-12-23 (#717 onto the release,
  `claude/release-probe-loopback`, its review owed): the echo binds `127.0.0.1` and hands the page its URL, a test dials
  it, no action bar covers the buttons, the driver taps each at its place; both faults' mutants caught on the release's tree (run 51365349956). On iOS 18.6 (below the floor, `CLIENTS.md` §Apple versions the product assumes) and 26.2 simulators (#616, [`ios-shell.md`](../native/evidence/ios-shell.md)); owed: a device, and
  the owner's word on relaxing the client's isolation guard inside an iOS app.
* **`lab/switch-client/`** (#585 in #601): native reconnect against migration and the do-nothing control, rtnetlink or
  stall trigger, paced or fill asks; its phone harness (#615: `phone.py`, binding by `android_setsocknetwork`, a `cpu`
  row each second). The emulated switch (#613, [`migration-arms-emulated.md`](../native/evidence/migration-arms-emulated.md)):
  I1–I4 as predicted, every bound arm moves or re-dials, C0 dies during a fill; D1 made make-before-break. Both are merged
  here, so the harness carries the fixed D1. Owed: the phone run (`native-migration.md` §5.3), another row's.
* **Reconnect against migrate, theory and protocol** ([`../native/evidence/native-migration.md`](../native/evidence/native-migration.md),
  PR 582, fixed after its blind review; the fix's review owed). network-change.md's native-migrating row (`R + X(F)`)
  carries the same amplification-limit gap, for that file's line.
* **A client that keeps its connection across a network change** (documents only): four candidates at their best, the
  choice open: [`../native/design.md`](../native/design.md) §Open 1–5, [`migrating-client.md`](../native/evidence/migrating-client.md)
  (PR 587); one minor and four nits owed at the next edit; a `design.html` owed. The survey beyond A–D
  ([`candidate-discovery.md`](../native/evidence/candidate-discovery.md), #597). Code claims re-read at the release (#600).
* **`client/native/`** rides `claude/unified-client` to `main` through #367 then #250 (the owner's word). It is not
  served by the image nor used by the page. Fresh cloud sessions skip the gate's lavapipe and Xvfb steps by name.
* **Lab settings inside the product window**: `window.rs` carries `--cine-hz`, `--busy-ui-ms`, `--steps`,
  `--steps-via`, `--stamp-painted` (off by default), and `count.rs` stamps every hop always. Owed: an inventory of each
  setting and its move as a draft PR; the owner's yes before any removal.
* **Keep the crate on `main`, or off until the shape is decided**: the owner's; removing it touches the workspace, the
  lockfile, the image, the server's `wt-pacs/1` ALPN and the gate.
* **Off the default paths** (`claude/native-off`, draft #496, unreviewed): `wt-pacs/1` only under `--raw-quic`; the crate
  out of `default-members`.
* **Seen, not traced**: in a `view` cine run with `--check` each frame was decoded twice; a failed cache write still
  marks the frame written. Theory first, then a failing test.

## PRs

| PR | what | state |
| --- | --- | --- |
| #367, #250 | the demo tip, then `claude/core`, into `main` | open; the owner's word |
| #277, #278 | parity with the browser's display controls and cine; the window timed against the browser (interim) | on `claude/core-fold-2026-10-30`, unreviewed as product |
| #584, #618, #717 | the app shell probe; on an Android emulator; its loopback and title-bar fix | #584 in #601, #618 reviewed, both gathered into #624; #717 reviewed, composed onto the release on `claude/release-probe-loopback`, that review owed |
| #211 | step 1's lab check behind the relay (`claude/native-core-2`) | open; run 2026-10-28, a tie ([`../client/evidence/native-client-wire-parity.md`](../client/evidence/native-client-wire-parity.md)); whether a tie closes step 1 is the owner's |

## Owed runs

All paused with the line; the order to resume them is [`../native/README.md`](../native/README.md) §Status.

* **For the migrating client** ([`../native/evidence/migrating-client.md`](../native/evidence/migrating-client.md) §4, §5):
  the switch client on the phone, the probe, the split of the browser's wait, the phone's fetch arm; then a head-to-head
  on one phone, pre-registered, which waits for B's held request and D's three changes. Its fixes' review left one major
  (H7's polled fallback adds the poll period to a wait that already holds it), two minors and two nits, owed before any run.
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
Which phone is tried first (2026-12-24): public sources put iOS at a quarter to three quarters of doctors' phones, by country
more than profession; the deciding count is a deployment's visit reports, `deploy/visit_devices.py`
([`../app/evidence/readers-devices.md`](../app/evidence/readers-devices.md)), not yet run on one; since 2026-12-24 a visit report
counts an iPad as `ios` and Safari on iOS 26 as 26 (draft PR, stacked on that page's).

## Pointers

`docs/native/` (`README.md` §§2–8, `quic.md`, `quic-compared.md`), `docs/WIRE.md` §The raw QUIC mapping,
`docs/glossary.md` (native cache, paint thread, credit, hop, `wt-pacs/1`), `lab/window-harness`, `scripts/gate.sh`'s
native steps, `README.md` §Prerequisites; `claude/demo-clean:docs/reviews/experiments-off.md` item 10,
`claude/merge-plan:docs/reviews/merge-plan.md` §4, `claude/lines-ready:docs/reviews/lines-ready.md` §7.
