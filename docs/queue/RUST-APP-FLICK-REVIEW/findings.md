# RUST-APP-FLICK-REVIEW: findings (2026-12-26, blind)

Under review: PR 943, `claude/rust-app-flick` `79e6138cf` into `claude/rust-app-drag`. The reviewer wrote none of it.
**No blocker. Ready to merge: `claude/rust-app-flick`, `79e6138cf`** (not merged: see *Gate*).

## Checked

* **Protocol first (measured).** `9d22b372b` pushed 2026-12-25 22:58:46 UTC (the repository's activity feed), the fix
  `e31e61d31` at 22:58:47, run 51860913110 started 22:58:49. The only run on the branch.
* **Rows recomputed** from `docs/native/evidence/rust-app/flick-run-51860913110/android/` by a script of the review's,
  not `arms.py`: plain 15/15, plain-three 15/15, open-three 15/15, undone 12/15 (8, 15, 38), aside 14/15 (38), open 0
  (the first arm's last move at 1, then no rows). Equal to the page. Every arm starts inside the upright slider
  (x0 42, x1 1038, width 1080). Paints in `plain`: 153, 108.07–362.35 ms, as the page says. `plain`'s verdict passes, drag included.
* **Source (Slint 1.19.1, crates.io, read 2026-12-26).** `widgets/common/slider-base.slint`: on `PointerEventKind.up` it
  calls `released(root.value)` and returns, so the release carries no position, as S5 says; `moved` sets
  `pressed-value + size-to-value(mouse-x - pressed-x, width - ref-size)`. `typeloader.rs`: the style is "fluent" when
  none is set; `widgets/fluent/slider.slint`: the thumb `width: 20px`, its x `(parent.width - self.width) * value / range`.
  So the fix's `(x - 10px) / (width - 20px)` puts the thumb's centre under the finger. The `TouchArea`'s parent
  (`probe`) is at the window's origin, so `slider.absolute-position` is the right place for it.
* **Mutant.** `undone` (own-touch off) is the fix taken out in the same build: 12/15 counted, 7/15 in the rerun.
* **Nothing outside the brief:** the workflow (branch list, `arms.py` step), `run.sh` (two visits), `arms.py`,
  `lib.rs`/`viewer.rs` (the aside lever), `app.slint`, the evidence page, `design.md`'s one line, the line doc. Comment budget ok.

## Rerun from the review's seed (run 51867537924 at `c6faec791`, `claude/rust-app-flick-review`; measured, behaviour only)

Every arm a 200 ms `input swipe` to three quarters, from `random.Random('6113-<visit seed>')` starts in the slider's
left half (x0 + 4 .. x0 + (x1 - x0)/2); the drags also wait for the slider inside the window. Rows in `run-51867537924/`.

| visit | within 42 ± 3 |
|---|---|
| plain (fix) | **15 of 15** (starts 138–390 px) |
| plain-three (fix) | **15 of 15** (56–538) |
| open (fix, gesture, slider left open) | **15 of 15** (138–535: no start in the back-gesture edge) |
| open-three (fix) | not read: harness (M1) |
| undone (Slint's slider alone) | 7 of 15 (32–42) |
| aside (Slint's slider, paint off the thread) | 9 of 15 (35–43) |

Fixtures: `dbts_a1` (56 frames); one API 36 x86_64 emulator, SwiftShader, GitHub Linux runner; injected input. No time
here is a phone's. The trial's checks pass in `plain`; `alter` and `deaf` caught.

## Findings

* **M1 (the harness, not this change; for RUST-APP-DRAG-FIX).** In the rerun's `open-three`, after the rotate step
  the rows' last layout was a portrait window with a landscape slider (row 112: width 1080, slider x1 2358) for 36 s,
  until the next row (116, after the first tap). The rows file is rewritten only when a row is appended, so the review's
  wait (slider inside the window, DRAG-FIX's planned form) timed out at 30 s and `slider()` read x1 2358: starts to
  1047 px, ends at 1779 px on a 1080 px screen, every arm at 55. A wait on the file cannot see a layout that comes with
  no row. The counted run is not touched by it (all starts inside). Noted under RUST-APP-DRAG-FIX-REVIEW's brief.
* **m1.** The verdict's "Slint's own slider loses a fast flick to any thread that is busy" says more than was shown: with
  the window's thread free (`aside`) it still lost 1 of 15 counted and 6 of 15 of the review's 200 ms swipes. §2's
  hedge is right; the verdict's sentence wants "even with the paint off the thread".
* **m2.** `Paint::Aside` (about 70 lines of `lib.rs`) stays for an arm set aside. Simpler: drop it, the page citing
  `e31e61d31` for a rerun. Kept, it is a lever a later row can use; either is defensible.
* **m3.** The brief's other form of (a), the value set from the probe's release row, is not named on the page as
  weighed. The chosen form is no larger and also drops the slider's relative arithmetic.

## Gate

On the merged tree (`claude/rust-app-drag` + this branch, scratch `0e91e1f59`): `scripts/gate.sh --brief` stops at
prerequisites (no `transport_wasm_bg.wasm`; no wasm32 target or wasm-pack here, and no tool is installed):
`gate.log`. `--parts lab,native` exit 0 with five steps skipped for missing tools (numpy, lavapipe, ingest build,
netem): `gate-parts.log`. The merge rule asks the gate green on the merged tree, so nothing is merged. CI's gate does
not run on a PR into this branch.
