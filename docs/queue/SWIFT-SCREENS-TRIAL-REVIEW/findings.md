# SWIFT-SCREENS-TRIAL-REVIEW: findings

Blind review of `claude/swift-screens-trial` at `f3654b362` (PR 885, draft, into `claude/release-v0`), 2026-12-25.
The reviewer wrote none of the work.

## Checked

* **Protocol first.** Page at `c7e4e3d60` (13:53:46 UTC) before every run. The amendment `1862b16d8` (13:55:36) came
  after run 51795683682 started (13:55:30), but that run failed and is not counted. The amendment `79685f260`
  (14:07:16) came 6 s after the counted run 51797110249 started (14:07:10) on `734607e0e`. It names the server's
  commit, which the run's own workflow already pinned, and it changes no prediction or pass (m4).
* **The rows recomputed** (*measured*, from the committed rows). 12 of 12 visits in both runs: `pass` true; first,
  jump and scroll `worst` 0; the fill's `seen` 56 exact and 0 inexact; jump at 28 and scroll at 38, both exact; screen
  `worst` 0. For iOS 18.6, the `sums.txt` hashes equal those of Compose run 51312043180 line for line. All six
  runtimes' sums are identical.
* **The verdict rerun.** It ran here on run 51801297363's artifact `swift-app-xcode-16-4`, with `visit.json` rebuilt
  from the run's `demo-series` metadata, and gave the same two passing rows. Mutants redone: a flipped byte in
  `first.samples`, `jump.rgba` or `scroll.samples` exits 1, and so does a fill of 55 + 1. A screenshot pixel altered
  by 40 inside the view still **passes**: `pass` does not include `screen` (m1).
* **Lines counted again**, at `734607e0e` by the page's rule (`wc -l` of the hand-written files). Every figure matches:
  core 448; common Kotlin 231; Gradle 82; UniFFI runner 15; Compose iOS 195; Swift iOS 395; Android 152.
  With blank and comment lines removed, the Swift arm's iOS part is 301, against Compose's 171 of its own plus 280
  shared (451). The order between the arms stays the same.
* **The code stays inside the brief.** Outside `lab/swift-app/` the changes are: one `pub use` in the Compose core
  (`cfg(target_vendor = "apple")`); `BUNDLE=` and `PROCESS=` in `compose-app/ios/run.sh`, with the old defaults kept;
  the workspace member and its lock entry; one line of `docs/native/design.md`; the line doc. The workflow follows the
  CI rules: it runs on a push to its own branch only, with `contents: read`, no secret and actions pinned. No existing
  workflow is touched. Nothing simpler was found than a plain header with eight calls.
* **The gate.** `--quick --no-browser --parts lab` is green here in 232 s (`gate.log`). The product part stops at the
  missing wasm-pack build, as the trial reported. No CI check ran on the tip (a docs-only commit; the workflow ignores
  `docs/**`). A scratch merge onto `claude/release-v0` `851d5130c` is clean, and every line doc is within 12 288 bytes.

## Is an arm below its best?

Neither, on what is decided. Neither arm is below its best on bindings or the compositor. On lines, the Swift side's
`Visit.swift` ports only the plain visit, while `Visit.kt` also carries the idle and change visits (about 20 lines).
The page says so, and the effect favours neither arm in the verdict. On size, both arms are below what a shipped
build would be (m2).

## Minor (no fix row; for the row that gathers minors)

* **m1.** §The run lists the screen among the passes "as `verdict.mjs` reads them". `verdict.mjs` reports `screen`
  without gating on it, as the Compose trial's C6 chose. The claim holds because every row shows `worst` 0, but the
  check's own check does not cover the screen. The wording should say the screen is read from the rows.
* **m2.** Both apps are linked by `swiftc` without `-dead_strip`, as simulator builds that are neither thinned nor
  store builds. The Swift core also carries the Compose core's UniFFI scaffolding: `libswift_app_core.a` is 16 062 496
  bytes against 16 052 664. *Theory:* dead-code stripping shrinks both, and Compose's statically linked Skia probably
  shrinks more. "Under a quarter" should carry that scope. Size is not part of the decision's outcome table.
* **m3.** In the brief's "falls" row ("as many … lines as Compose's iOS half"), read literally as Compose's iOS-only
  195 lines, Swift's 395 meets it too. P3, pre-registered, read "the iOS half" as including the shared Kotlin (523).
  The verdict should name both readings: it stands for an iPhone on its own, and on lines it falls when the iPhone is
  added to an Android app. The page already gives both numbers.
* **m4.** "amended at `1862b16d8` and `79685f260` before any counted run": the second came 6 s after the counted run
  started (see above).

Ready to merge: `claude/swift-screens-trial`, `f3654b362` (not merged, as the row says).
