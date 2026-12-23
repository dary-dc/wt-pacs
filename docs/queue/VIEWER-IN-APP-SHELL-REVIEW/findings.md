# VIEWER-IN-APP-SHELL-REVIEW: findings

Reviewed: `claude/viewer-in-app-shell` at `1451d22d2` (draft PR 716), base `claude/release-v0` `2e57ee97a`; 2026-12-23 by a
session that wrote none of it. Not merged (the row says so; PR 716's body says not to merge it as is).

## Checked and holding

* **Protocol before the counted runs.** `b2b0bf444` (00:56 UTC) precedes both counted commits (`3426e7a67` 04:12, `e2e6652ac`
  06:00). `git diff b2b0bf444 e2e6652ac` on the page touches only §The page (Android's origin, marked *Corrected*) and adds
  setup runs 4 and 5; §The visits and the passes, §Predictions and §Limits are unchanged.
* **The table recomputes.** `verdict.py` on the two counted folders prints the page's table cell for cell; an independent
  count over the rows agrees: read-backs worst 1 on every Android check, 0 on iOS; cache read 56 on iOS 26.2 and on
  Android's *again*, 0 on iOS 18.6; isolation false on iOS and stock, true on snapshot; after every return the asked frame
  is `28 / 56` painted with `receivedBefore 7`, `receivedAfter 8` (12 of 12). The committed iOS rows are byte-equal to run
  51244816959's artifact `viewer-shell-ios`.
* **Code.** `cargo test -p loopback-relay` passes; mutants redone: `from`/`to` swapped, `frame` sent as `stream_frames`,
  only the query's first field read: each fails the test. The product's diff is the one guard in `consumer.js` (its test
  fails by design, as the PR says) and the lab's `hooks.js`; nothing else outside `lab/viewer-shell`, the relay, the
  workflow and `docs/`. The workflow is new, push to its own branch only, `contents: read`, no secret, every action pinned
  by commit. Merged in a scratch tree onto `claude/release-v0` `d38be878b`: no conflict, every line doc under 12 288 bytes.
  The gate does not run here (no `wasm-pack`: "missing client/transport/wasm/pkg/transport_wasm_bg.wasm"); `comment_budget.sh` ok.

## Blocker

**B1. A counted fill that stalled is reported as "no visit timed out" and "fill exact everywhere".** Row iOS 18.6, round 3,
visit *again* (`run-51244816959-3426e7a67/ios-rows.jsonl`): `received 51`, `exact 51` of `n 56`, `fillMs null`, status
"received 52, exact 52 … filling", third read-back `{"error": "never arrived", "i": 55}`: the fill stopped short until the
check's `deadline=300`. §Results says "Every visit wrote its row; no miss, no content or render process lost, no visit timed
out" and "Every frame of every visit passed its digest"; "the page still fills exact" (iOS 18.6) and the row's Result "Fill
exact (56/56 by digest) everywhere" do not hold for this visit. The table does not move (the visit's pass, *second visit
from the cache*, is 0 of 3 anyway), but the protocol names every failing part with its cause, and a fill that stops is one.
Beside it (*measured*, behaviour only, no time is a phone's): the same runtime's round-1 first fill took 48 410 ms where every
other iOS fill of this run and of both iOS setup runs took 2 to 18 s. The run's `relay.log` holds three
`session ended: connection lost: timed out` (the relay's QUIC side) and five WebSocket resets, untimestamped, so none can
be tied to a visit; `server.log` is empty. Cause not found here: the relay (lab), the server, or the page.

## Major

**M1. The Android paint "fail" is the painter's own documented bound, not a route cost.** The read-backs are at zoom 1 but
at the emulator's DPR: `1082x2273` device pixels, about 2.63 per CSS pixel, so bilinear at fractional positions.
`client/paint/README.md` (§The painter against `reference.js`) already measures on SwiftShader "at most 1 code on fit and
zooms 2 and 0.5 … Filtering weights in fixed point would explain this; not checked", and its exact cells are 1:1 at DPR 1
and 2 only. The protocol's rule (worst 0) is applied as written, rightly; but §Results' theory ("a rounding difference in
that translator's shader arithmetic"), the verdict's "the emulator's paint is off by one level" as a cost, and the line
doc's "a phone's viewer check for the emulator's off-by-one paint" ignore it. Say it is within the painter's measured
fractional bound at a non-integer DPR, and that a phone's GPU may also differ by 1 there (the README's own *unproved*).

**M2. The Android interception cost is stated past its evidence.** Setup run 5 is labelled *derived* and "Not traced", but
the verdict and the plain words state as fact that "an Android shell cannot serve this client from
`shouldInterceptRequest` (or `WebViewAssetLoader`)". The rows do not separate the explanations: `decoder.js` is logged
served once with 1, 2 or 3 decoders asked, and the page preloads `decoder.js` and `frame-buffer.js` itself
(`client/viewer/list.js` `VIEWER_CODE`), so which context fetched what is not shown. Scope it to this shell at WebView 133
and 162, or name and run the smallest check (a page on `appassets.androidplatform.net` starting a module worker inside a
worker with one static import, logging each intercepted path), and give the source if one documents it.

## Minor (none blocks)

* **m1.** The iOS counted run was a run started as a setup run (`3426e7a67`'s message: "the third setup run's Android
  rows … both runs take OUT absolute") and named counted after its rows were read (`4c497dac0`). No selection is seen: the
  iOS setup run at `f452cea5c` gives the same table cell for cell. Say so on the page.
* **m2.** The relay's wiring of the opening ask is untested: `if let Some(json) = opening` never taken still passes
  (mutant survives); only the CI runs show it.
* **m3.** `cargo fmt --check` and `cargo clippy -D warnings` fail on the relay (`result_large_err` on the upgrade closure,
  tungstenite's type); neither is in the gate.
* **m4.** The snapshot `SystemWebView.apk`'s digest is printed in CI but not committed with the rows (`webview-apk.sha256`).
