# Native

Last verified 2026-12-24 (the phone's reconnect arm and its build, the shared switch parts, their fix, the lab suite under load), 2026-12-23 (the first version's design, its protocol's fix and its emulated trial), 2026-12-22 (the studies gathered on `claude/release-gather-studies`, draft PR #624; the phone harness's make-before-break, #615), 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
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

Finished entries leave this file; the longer 12-22 text: `git show f09556301:docs/lines/native.md`.
* **The phone harness** (#615, `claude/native-switch-harness` `8cf66ed85`): a `close` row when the old connection
  closes after the new one is up; the aarch64 client built in CI with its sha256 (`.github/workflows/switch-client-android.yml`).

* **The first version across a network change** (2026-12-23, `claude/native-first-version`, PR 753): reconnect,
  make-before-break where the old path lives, no move ([`../native/design.md`](../native/design.md) §First version).
  Its trial, run in emulation (`claude/native-first-version-trial`, draft PR 768 into it;
  [`first-version-trial.md`](../native/evidence/first-version-trial.md)): P3–P5 hold, P1 and P2's formula refuted;
  make-before-break stays; the move or an ask by offset, and *nearby*'s depth, go to the owner. Reviewed: ready to merge.
  Its slow new connection fixed (`claude/native-new-connection-transfer`, draft PR into the trial's branch; §6 of the
  same page): quinn's BBR entered ProbeRtt at every connection's start; a quinn-proto patch removes it. Its blind review next.
  *Nearby*'s depth (`claude/native-nearby-depth`, from the fix's tip, draft PR 778 into the trial's branch;
  [`nearby-depth.md`](../native/evidence/nearby-depth.md)): the floor is 2 ahead at a 0.94 s pace, below *nearby*'s
  memory window, nothing to build. Its blind review next.
  The seven parts both orders share, the plain reconnect, in `client/native` (`claude/native-shared-switch-parts`, from
  *nearby*'s tip, draft PR 788 into it; [`shared-switch-parts.md`](../native/evidence/shared-switch-parts.md)): the trial's
  cells on it as the harness's reconnect, every frame exact. Its review's fix (2026-12-24): the tries as the browser's
  (§6), the lab's relays (§7; the slow-link relay's drops, 0 loaded since `496d2799b`, §7.5; the native silence test's second silence was those drops, §7.3; the reconnect test's third dial a 300 ms silence under load, now 3 s, §7.4; its port race the server's fix); CI's gate on
  `claude/release-native-shared-switch-parts`.
  The fixes' blind reviews next.
  The phone's reconnect arm (`claude/native-first-version-phone-arm`, from the shared parts' tip, draft PR into it): D1
  already is the first version's make-before-break, held to the emulated trial's flags by a test; the phone's build is
  `09deceb9c`'s (CI run 51666172183, [`native-migration.md`](../native/evidence/native-migration.md) §5.3). Its blind review next.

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
  [`app-shell-emulator.md`](../native/evidence/app-shell-emulator.md)): the echo now binds `127.0.0.1`; the first two
  buttons sit under the action bar from targetSdk 35 (not fixed: the phone's run needs it fixed or another way to press
  them). On iOS 18.6 and 26.2 simulators (#616, [`ios-shell.md`](../native/evidence/ios-shell.md)); owed: a device, and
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
| #584, #618 | the app shell probe; on an Android emulator | #584 in #601, #618 reviewed; both gathered into #624 |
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

## Pointers

`docs/native/` (`README.md` §§2–8, `quic.md`, `quic-compared.md`), `docs/WIRE.md` §The raw QUIC mapping,
`docs/glossary.md` (native cache, paint thread, credit, hop, `wt-pacs/1`), `lab/window-harness`, `scripts/gate.sh`'s
native steps, `README.md` §Prerequisites; `claude/demo-clean:docs/reviews/experiments-off.md` item 10,
`claude/merge-plan:docs/reviews/merge-plan.md` §4, `claude/lines-ready:docs/reviews/lines-ready.md` §7.
