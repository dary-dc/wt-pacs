state: started
started: 2026-12-23 08:26 UTC
heartbeat: 2026-12-23 08:26 UTC
by: sa63Pjka
outputs: (none yet)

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

2026-12-23 08:26 UTC: claimed. Next: the brief.

## Result
