# Native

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
