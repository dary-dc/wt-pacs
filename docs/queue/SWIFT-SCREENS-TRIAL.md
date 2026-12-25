state: done
started: 2026-12-25 13:47 UTC
heartbeat: 2026-12-25 15:16 UTC
by: FCQtZ5Dg
outputs: claude/swift-screens-trial f3654b362, PR 885

## Resume

2026-12-25 14:55 UTC: PR 885 open; rerun 51801297363 building apps; next: §Rerun sizes, ledger done with scratchpad result
2026-12-25 14:47 UTC: PR 885 open; rerun 51801297363 (stripped sizes) in its macOS jobs; next: §Rerun, ledger done
2026-12-25 14:43 UTC: draft PR 885; scratch merge onto release-v0 clean, line docs in size; waiting rerun 51801297363 for stripped sizes, then §Rerun and ledger done
2026-12-25 14:42 UTC: results pushed; rerun 51801297363 at c0bb1464c for stripped sizes; next: add §Rerun with its rows, scratch-merge onto release-v0 + line-doc size, draft PR, ledger done
2026-12-25 14:41 UTC: rows of run 51797110249 committed (6/6 visits pass, mutants red); size-step fix pushed, its rerun gives stripped sizes; next: Results in swift-app.md, line doc, PR into claude/release-v0
2026-12-25 14:26 UTC: run 51797110249 at 734607e0e: both apps built on leg 1, visits running; next: download artifacts into docs/native/evidence/swift-app/run-51797110249-734607e0e/, write Results
2026-12-25 14:07 UTC: 734607e0e: server built at 0e00b66f4 (release-v0's server does not build on macOS); run on 734607e0e pending; next: read jobs, results, counts
2026-12-25 13:55 UTC: f1f645e39 workflow, then protocol amended (both apps on both legs); CI run on f1f645e39 running; next: read run jobs, fix build if red, write Results with counts (lines, bindings, threads, layers, sizes, upgrade, viewer controls)
2026-12-25 13:53 UTC: c7e4e3d60: lab/swift-app, swift-app.yml, protocol page pushed; CI run on push; next: read the run (gh api actions runs for branch), fix the build if red, then the side-by-side counts
2026-12-25 13:50 UTC: Branch claude/swift-screens-trial from release-v0 2b7610d05, nothing yet; next: lab/swift-app (Rust C ABI crate over compose-app-core, SwiftUI app, build.sh), workflow swift-app.yml, evidence page docs/native/evidence/swift-app.md pushed before the counted run
2026-12-25 13:47 UTC: claimed. Next: the brief.

## Result

Done. The recommendation stands on what it was read for; its cost is the screens written twice.
`lab/swift-app/`: the Compose trial's Rust core unchanged (one `pub use` line) behind eight `extern "C"` calls and a hand-written `wtpacs.h`; a SwiftUI screen with the `CAMetalLayer` view; the plain visit ported from `Visit.kt`; `verdict.mjs` unchanged. Protocol pushed at `c7e4e3d60` before the counted run.
Measured, CI runs 51797110249 at `734607e0e` and 51801297363 at `c0bb1464c` (bytes) (behaviour only, simulators): 6 of 6 plain visits pass (iOS 18.6 with Xcode 16.4; iOS 26.2 and 26.5 with Xcode 26.6). First, jump and scroll are exact to the byte, the fill is 56 of 56 exact, and the screen equals the paint. The paints' hashes equal the Compose trial's run 51312043180 line for line. Flipping one byte of a kept sample, or of a kept paint, turns the verdict red.
Side by side: Swift has one hand-written binding and nothing generated; Compose on iOS has two generated (UniFFI's Swift 812 lines plus a 615-line header; Kotlin's 331-line export header). The app is 8.3 MB against 37.9 MB (simulator builds, 6.8 MB against 30.0 MB stripped). For the iPhone alone that is 395 lines of its own against Compose's 195 of its own plus 328 shared. The screen code is about the same size in each language (Swift 243, Kotlin 231). No thread is crossed in either; there are one and two language boundaries. Compose built unchanged with Xcode 26.6 too.
Today's viewer has 13 controls neither trial has, about 860 lines in `client/viewer/` (listed with files and ranges). That list is the price of "every screen again".
Found: `server/` on `claude/release-v0` does not build on macOS (`set_tcp_user_timeout`). PR 798 carries the fix, so no fix row; the trial serves from `0e00b66f4`, as the Compose trial did.
Gate: `--quick --no-browser --parts lab` green here. The full gate needs wasm-pack, which this container lacks. CI's gate did not run.
Outputs: `claude/swift-screens-trial`, draft PR 885 into `claude/release-v0`; `docs/native/evidence/swift-app.md`, its rows, one line of `docs/native/design.md`, the native line doc.
Owner: whether one shared screen code is worth a heavier app and two generated bindings. Nothing here measured a phone.
