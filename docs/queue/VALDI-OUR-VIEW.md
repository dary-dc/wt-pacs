state: done
started: 2026-12-25 13:44 UTC
heartbeat: 2026-12-25 13:51 UTC
by: Tfy8BwjY
outputs: claude/valdi-our-view 9fbdf695a, draft PR 878 into claude/channels-joined

## Plan

Decided: whether Valdi goes to a trial or falls, by reading its source at a named commit; Skip's ComposeView for (1), (2).
Options, simplest first: (a) the reading shows a native view our painter owns (CAMetalLayer / SurfaceView or TextureView)
lives in a `<custom-view>` through layout, reuse and scrolling, gestures reach it, a Rust library links: specify the
smallest trial (emulator + simulator, behaviour only); (b) one cell fails by a quoted line (view recycled and its surface
torn down with no hook, no native gesture, interpreted engine that cannot load the planner): Valdi falls on that cell;
(c) a cell is not answerable from source: say so and name the trial that would answer it.
Checked: clone Snapchat/Valdi and skiptools/skip-ui at a commit, quote file:line for every cell, name what refutes each.
Output: a section of docs/app/evidence/routes-wide-search.md on claude/valdi-our-view (from claude/channels-joined), the
line doc, a draft PR into claude/channels-joined; gate run locally, CI not run (rule of this file).

## Resume

2026-12-25 13:50 UTC: 14:40 §7 pushed, claude/valdi-our-view 25bd2f137; next gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/VALDI-OUR-VIEW/gate.log), draft PR into claude/channels-joined, done
2026-12-25 13:48 UTC: 14:20 reading done (Valdi@2b02652b8, skip-ui@ff3af493); next: write §7 of docs/app/evidence/routes-wide-search.md on claude/valdi-our-view, line doc, gate, draft PR into claude/channels-joined
2026-12-25 13:46 UTC: 13:58 reading Valdi@2b02652b8 (clone /tmp/src/Valdi): recycling opt-in both phones, Android backend default, touches via ValdiTouchTarget read; next threads, engine, bindings, size, Skip; then write §7 of routes-wide-search.md on claude/valdi-our-view
2026-12-25 13:44 UTC: claimed. Next: the brief.

## Result

Valdi stands, going to a trial of behaviour (*derived* from source read at Valdi `2b02652b8` and skip-ui `ff3af4936`; nothing built or run): `routes-wide-search.md` §7 on `claude/valdi-our-view` 9fbdf695a, draft PR 878 into `claude/channels-joined`.
(1) Reuse is opt-in on both phones (`SCValdiViewTransaction.mm:263`, `ViewRef.kt:202`), so our view and its surface are destroyed with their element. Off-screen elements are not inflated (`limitToViewport` defaults to true). Valdi's own Android `AnimatedImageView` already holds a TextureView or SurfaceView drawn from a background thread.
(2) On iOS, touches come by UIKit's hit test. On Android the root takes every touch, and a native view receives the MotionEvent only through `ValdiTouchTarget`: one main-thread hop, none through script.
(3) Rust bindings come with Valdi (`valdi_rust_module`, `Uint8Array` as `BytesView` with no copy), built with Bazel's `rules_rust`. Our crate builds with Cargo.
(4) The engine is JavaScriptCore on iOS (interpreted) and QuickJS on Android, with a native-C mode. The mobile build has `allowJs: false`, so the planner's `.js` files become TypeScript first.
(5) Release helloworld is 8.3 MB .ipa and 11.4 MB .apk. Memory is not stated.
(6) MIT licence; 1.0.0 on 2026-11-30; 58 author addresses in 90 days. Open issues not read: GitHub's API answered 403.
(7) Skip's `ComposeView` is plain Compose, so the view lives in `AndroidView` as in N-pl.
The smallest trial is specified in §7.
Fixtures and limits: two source trees read by `git grep`; no device, simulator or emulator. Gate: the full gate stops at its prerequisites (the transport WASM is missing in this container). Its doc steps are green (`docs/queue/VALDI-OUR-VIEW/gate-docs.log`). CI did not run.
No defect or waste the reader, server or network pays for was found, so no fix row.
For the owner: Valdi's code lets our painter sit inside its screens. The costs are Bazel for builds and rewriting the planner into TypeScript. Next is a small simulator and emulator trial that only shows the behaviour.
