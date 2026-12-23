state: started
started: 2026-12-23 08:26 UTC
heartbeat: 2026-12-23 09:55 UTC
by: sa63Pjka
outputs: claude/app-trial-compose 3d25f708c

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
