# Native

Last verified 2026-12-26 (the release's viewer over the app's view and its fixes, and while hidden; the paint under the page on Android), 2026-12-23 (the viewer in an app shell, with no socket, and the paint under the page), 2026-12-22 (the studies gathered on `claude/release-gather-studies`, draft PR #624), 2026-12-05 against `claude/native-off` (§In flight), 2026-11-15 otherwise. **Work state: paused** (the owner, 2026-11-15:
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

* **The studies gathered** (2026-12-22): `claude/release-gather-studies`, over #623, holds each one below at its reviewed
  commit (#601 with #585 and #584, #615, #597, #611, #613, #616, #618, #600); draft PR #624, its blind review next.
* **An app shell around the page**: Tauri 2 with a loopback relay recommended provisionally
  ([`../native/evidence/app-shell-options.md`](../native/evidence/app-shell-options.md), PRs 575 and 581, the last review
  owed). The local link's cost, theory only ([`local-link-cost.md`](../native/evidence/local-link-cost.md), #597); the page
  over `lab/loopback-relay` against its own session, timed in headless Chromium
  ([`relayed-page-cost.md`](../native/evidence/relayed-page-cost.md), #611; owed: its line in the native design's §Open 4).
* **The viewer in an app shell** (2026-12-23): `claude/viewer-in-app-shell`, `lab/viewer-shell/`, the shipped page in
  WKWebView (iOS simulator) and an Android WebView (emulator) over `lab/loopback-relay`, which now carries the opening
  ask; the start-up guard relaxed on that branch only. Results:
  [`../native/evidence/viewer-in-app-shell.md`](../native/evidence/viewer-in-app-shell.md); reviewed and fixed (an iOS rerun:
  the stall of 1 fill in 24 on iOS 18.6 did not recur, cause not found); its fix review next. Owed: the owner's word on the start-up guard and on the cache below iOS 26; the
  painter's fractional cells on a GPU (`client/paint/README.md`), which the emulator's Δ 1 at DPR 2.63 falls under.
* **The viewer with no socket to the app** (2026-12-23): `claude/app-trial-no-socket` (draft PR into
  `claude/viewer-in-app-shell`), the client `app` over the app's scheme (iOS) and a message port or shared memory
  (Android), and the WebView's own HTTP/3 across emulated switches. Results:
  [`../native/evidence/viewer-without-socket.md`](../native/evidence/viewer-without-socket.md); reviewed, its fixes in
  (2026-12-23: no runner path, the switch gaps recomputed, the move read in the net log, the scheme's close its abort,
  a split header tested, seven mutants killed); the fixes' review next.
  Owed: START-LOSS-REDIAL (a session lost before `started` ends the page); the owner's choice of link.
* **The paint under the page** (2026-12-23, Android 2026-12-25): `claude/app-trial-paint-under-page` (iOS, draft PR
  into `claude/app-trial-no-socket`) and `claude/paint-under-page-android` (draft PR into it): `lab/app-painter` under a
  transparent page, iOS 18.6 and 26.2 simulators and an Android 36 emulator (`UnderActivity.kt`, CI 51741637147):
  outcome A on both ([`paint-under-page.md`](../native/evidence/paint-under-page.md)). Owed: the Android row's blind
  review; a phone's feel (an S23 cell proposed); the product viewer carrying the mode; `Painter::paint` on a BGRA
  painter (found, not fixed: paused path).
* **The release's viewer over the app's view** (2026-12-25): `claude/under-page-whole` (draft PR 906 into
  `claude/paint-under-page-android`): every control but telemetry and the strip, no frame or decoder in the page (CI
  51821556002, [`under-page-whole.md`](../native/evidence/under-page-whole.md)), reviewed. Its fixes, each a
  draft PR into the one before: the network change (PR 920, CI 51840469224; owed: iOS on a device); a failed ask dials
  again (PR 947, by reading, CI 51870236459); dials beside the view's loop, each step asking a slice not held (PR 953, CI
  51941100638, its mutant killed 3 of 3; owed: iOS); a session that fails its first asks is a failed dial (PR 981, by
  reading, CI 51931034432); a server's restart, QUIC keys from the TLS key and a 1 s keep-alive (PR 956,
  [`server-restart.md`](../transport/evidence/server-restart.md); the interval, the owner); a server that accepts and
  closes is dialled once a second (PR 995, CI 51957149569). Joined on
  `claude/under-page-whole-together`, each visit as alone (CI 51954748487; with 995, CI 51971254189). Owed: iOS; its review.
  While hidden (2026-12-26, draft PR 1004 into it, CI 51980770255): a view owing frames dials every 31 s with the screen
  off, and at home until the freeze about 70 s in; one owing nothing does not
  ([`view-while-hidden.md`](../native/evidence/view-while-hidden.md)). Owed: its fix (no dial while hidden) and review.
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
