state: done
started: 2026-12-23 08:26 UTC
heartbeat: 2026-12-23 09:57 UTC
by: sa63Pjka
outputs: claude/app-trial-compose 3d25f708c, draft PR 734

## Plan

Decided by the brief: APP-TRIAL-REACT-NATIVE's series (`dbts_a1`), pass conditions (first frame, fill, jump, scroll exact and painted
equal to `paintReference`; the screen equal to the paint; Android's Wi-Fi lost and back) and table, with Compose Multiplatform.
Simplest first: (1) the plan in Rust, `client/native`'s `view.rs` `Store` (its `want` around the frame shown) and
`controller.js`'s display rule ported, so Kotlin holds only the visit and the view; the Kotlin port of the plan counted, not
built (theory, by module). (2) The binding: UniFFI's own Kotlin (JNA) on Android and its own Swift on iOS, the Compose UI in
common Kotlin calling an interface each side implements; the one call UniFFI cannot carry (a Java `Surface`) named, by JNI.
(3) The picture: our wgpu painter drawing into the platform's own view (a `SurfaceView` on Android, a `CAMetalLayer` view on
iOS), plus an offscreen paint read back for the rows only. Ruled out only by a sourced constraint or a build that fails, named
with its cause. Checked by: the protocol page pushed before the first counted run; a new workflow `compose-app.yml` on
`claude/app-trial-compose` (push-only, contents: read, actions pinned as `rn-app.yml`); `verdict.mjs` per visit; gate
`--quick` where the container runs it, each skipped step named. Android first; iOS simulator second; a part not done is the result.

## Resume

2026-12-23 09:55 UTC: 2026-12-23 10:45 UTC: rerun 51298676926 read, results + verdict + line doc pushed at 3d25f708c. Next: gate --quick, draft PR into claude/release-v0, ledger done.
2026-12-23 09:31 UTC: 2026-12-23 10:00 UTC: counted run 51293435174 at 0935f8345: C1-C5 pass both systems; C6 not compared on Android (system ANR dialog), differs on iOS (view scaled ~967x961). Rows + results pushed; rerun at ca6375dbb records view size, hides error dialogs. Next: read the rerun, its dated section, line doc, PR, done.
2026-12-23 09:04 UTC: 2026-12-23 09:23 UTC: first CI run 51289726708: app built on Android, run-as refused (not debuggable); iOS build.sh path bug. Fixed at 0935f8345, rerun in CI. Next: read it, fix, commit rows, results, PR.
2026-12-23 08:44 UTC: 2026-12-23 09:00 UTC: protocol page, core, app and compose-app.yml pushed at 0b998fb82 (claude/app-trial-compose). Next: read the CI run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/app-trial-compose), fix and rerun until the visits run; commit rows under docs/native/evidence/compose-app/run-<id>-<sha>/; results in the page; draft PR into claude/release-v0.
2026-12-23 08:26 UTC: claimed. Next: the brief.

## Result

Done. `claude/app-trial-compose` at 3d25f708c, draft PR 734 into `claude/release-v0`. The page is `docs/native/evidence/compose-app.md`; the protocol was pushed at 0b998fb82, before any run. The rows are under it: the counted run is 51293435174 and the rerun 51298676926.
The app is Compose Multiplatform 1.9.3 / Kotlin 2.2.21. `client/native` runs unchanged (session, decoders, check, `view.rs` plan, wgpu painter) behind UniFFI 0.33's own Kotlin and Swift bindings. The only hand-written binding is one JNI call, which hands the core the `SurfaceView`'s window. The painter draws into the platform's own view (an Android `SurfaceView`, an iOS `CAMetalLayer`), so no bitmap and no frame cross into Kotlin or Swift.
Measured, behaviour only, Android emulator API 36 and iOS 18.6 simulator. All 56 frames were exact, and the first, jump and scroll paints equalled the reference (max |Δ| 0): Android 4 of 4 visits per run, iOS 2 of 2. On Android, Wi-Fi lost and back gave one re-dial each, no frame lost.
The screen check: Android equals the paint (0 bytes, rerun). In the first run a "System UI isn't responding" dialog covered all 4 screenshots; the rerun hid error dialogs, as declared before it ran. On the iOS simulator the screenshot shows the exact paint enlarged by under 1 %, even though the view reports 960×960 px. Cause not found. No fix row: what the core presents is exact, and nothing of ours is known at fault. The run that decides is named: the same Metal view without Compose, and on an iPhone.
Lines written: Rust core 509, common Kotlin 219, Android 152, iOS 172. The plan here is `client/native`'s, not the browser's `controller.js`. Porting that to Kotlin would be about 660 lines (theory).
Not run here: `scripts/gate.sh --quick`, which stops at its prerequisites (no WASM pkg in this container). Checked by hand: lab crates build, clippy clean, lab lock follows root, comment budget, line doc size, personal paths, links.
For the owner: should the iOS screen difference get its own row (plain UIKit Metal view, simulator and an iPhone)?
