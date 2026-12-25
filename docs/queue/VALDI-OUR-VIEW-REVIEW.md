state: done
started: 2026-12-25 14:01 UTC
heartbeat: 2026-12-25 14:07 UTC
by: pJTz5Don
outputs: docs/queue/VALDI-OUR-VIEW-REVIEW/findings.md on claude/work-ledger; fix rows appended; PR 878 not merged

## Plan

Decided: whether §7 of routes-wide-search.md (claude/valdi-our-view 9fbdf695a, PR 878) holds, so Valdi's "stands, to a trial" can be used.
Simplest first: (a) every cited file:line and quote opened at Valdi 2b02652b8 and skip-ui ff3af4936, verbatim match checked;
(b) each stand-or-fall cell (reuse, scrolling, GPU surface, touches, Rust, engine, planner load) re-derived from the source, not from the page;
(c) look for source the page missed that would make Valdi fall (view destruction hooks, hitTest/gesture interception, threads).
Ruled out: nothing built or run (brief). Checked by: findings.md with each cell confirmed / wrong / unsupported; a wrong cell that moves the verdict is a blocker
and appends a fix row and its review; else minors. Ends "ready to merge: branch, commit" (not merged, per the row) or fix rows.

## Resume

2026-12-25 14:05 UTC: 14:35 every cell of §7 reopened at Valdi 2b02652b8, skip-ui ff3af4936 (clones /tmp/src); B1 planner-load reason refuted (.js srcs accepted, CommonJS loader), M1 iOS hitTest claim, M2 iOS Metal view exists; next findings.md, fix rows, done
2026-12-25 14:01 UTC: claimed. Next: the brief.

## Result

Not ready to merge: one blocker; the verdict holds (Valdi stands, to a trial of behaviour). Every cell of §7 (`claude/valdi-our-view` 9fbdf695a, PR 878) reopened at Valdi `2b02652b8` and skip-ui `ff3af4936`: `docs/queue/VALDI-OUR-VIEW-REVIEW/findings.md`.
B1: item 4's reason the planner "does not load as it is" (`allowJs: false`) is refuted. Valdi's rules take `.js` sources (`valdi_compiled.bzl:244`), and its own runtime loads `Long.js` on both phones (`Init.js:44`). What stops our planner is its ES module syntax inside Valdi's CommonJS wrapper (`JavaScriptUtils.cpp:808`; that point is *theory*). So the owner's cost "rewritten into TypeScript" is overstated: a mechanical conversion to CommonJS is enough.
M1: "no `hitTest:` override but in two text views" is false. There are 10 files, including the base `SCValdiView`. Its default calls `super`, so the conclusion holds, but a custom hit test above our view goes through script.
M2: a `CAMetalLayer` view already sits in Valdi's iOS tree (`<animatedimage>` → `SCValdiMetalSurfaceView`), which strengthens the verdict.
m1 to m4: Android layout path, two line numbers, the Android render backend unnamed, the beta count.
Confirmed as written: reuse opt-in on both phones, `limitToViewport`, Android's TextureView in the tree, `ValdiTouchTarget`, the Rust bindings, the engines, the sizes, the licence, Skip's `ComposeView` → `AndroidView`.
Fix rows appended: VALDI-OUR-VIEW-FIX and VALDI-OUR-VIEW-FIX-REVIEW. APP-ORDER-AGAIN now also needs the fix review. The fix row updates `docs/lines/app.md` on the author's branch; this review pushed no branch.
Fixtures and limits: two source trees read with `git grep`; nothing built or run; the issue tracker was unreachable (403).
For the owner: the check agrees that Valdi can hold our GPU view on both phones. One cost was wrong: our planner's code would not need rewriting in TypeScript, only a mechanical change of its import lines.
