state: done
started: 2026-12-25 04:37 UTC
heartbeat: 2026-12-25 04:45 UTC
by: rK41GBeb
outputs: claude/work-ledger docs/queue/WKWEBVIEW-PAINT-STEPS-FIX-REVIEW/; claude/app-features-by-route 8b568563a (line doc); fix rows appended

## Plan

Blind (wrote none of WKWEBVIEW-PAINT-STEPS, its review or its fix). Two branches, read as the fix left them.
1. Correction in place (`claude/app-features-by-route` `f28624dd2`): Results 4's order 6 line, Verdict 4's *Found*, Results 5's
   `cleared.log` sentence read against the raw rows of run 51711966549 order 6 and the review's findings; retracted text
   corrected, not dropped; nothing else in the diff from its parent.
2. Code (`claude/viewer-controls-early` `aedcfc11b`, PR 862): the diff against `claude/release-v0` `2b7610d05`; each moved
   handler (keys, wheel, drags, resize, any other) read for a use of what `connectView()` or `pairing` give.
3. Rerun `client/viewer/early-key-check.mjs` on the fix (passes) and on release-v0's `viewer.js` (fails), interleaved twice.
4. Look for the simpler form; gate steps this container can run; CI's run on PR 862 read.
Ends "ready to merge: branch, commit" for each branch, or fix rows appended to the queue file.

## Resume

2026-12-25 04:38 UTC: 04:50 UTC: plan pushed; diff read (viewer.js, test). Next: cargo build --release series-server pack-series on claude/viewer-controls-early aedcfc11b, rerun early-key-check.mjs fix/base interleaved ×2
2026-12-25 04:37 UTC: claimed. Next: the brief.

## Result

Done, one blocker: not ready to merge. Findings: `docs/queue/WKWEBVIEW-PAINT-STEPS-FIX-REVIEW/findings.md`.
(1) The correction in place on `claude/app-features-by-route` `f28624dd2` holds against run 51711966549's rows (order 6: first key left `1 / 80`, seven keys moved six slices, `owed` `7 / 80`, *measured*); its "now fixed" waits on B1 (m1: PR 862 is a draft).
(2) `claude/viewer-controls-early` `aedcfc11b` (PR 862): the moved block read handler by handler, none needs the dial or the pair; `early-key-check.mjs` rerun interleaved with release-v0's `viewer.js` (the mutant): fix 5/5 pass, mutant 5/5 fail.
B1: order 6 ran the on-demand preset, where `showFrame(0)` after the awaits undoes an early step: one key while the dial is held shows `2 / 8 · …`, then `1 / 8` once it settles (*measured*, the review's probe, 2 of 2); `showFrame(view.current)` keeps `2 / 8` (2 of 2). The test runs the default preset and cannot see it. Fixtures: headless Chromium in a cloud container, TS client, 8 grey slices; behaviour only.
Gate: comment budget ok, links as the base (3 unresolved, none the branch's); the full gate not run (no WASM build here). CI did not run on PR 862 (no check run).
Fix rows appended: WKWEBVIEW-PAINT-STEPS-FIX-2 and its review. Line doc: `claude/app-features-by-route` `8b568563a`.
For the owner: the change that lets the viewer answer the arrow keys before its connection is ready works, but in the "on demand" setting, the one the iPhone check used, the viewer then jumps back to the first picture once the connection is ready, undoing the reader's press. A one-word change fixes it; it is queued with its review.
