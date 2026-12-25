state: done
started: 2026-12-25 04:57 UTC
heartbeat: 2026-12-25 05:03 UTC
by: swdL8W3s
outputs: findings f93880652 on claude/work-ledger; claude/app-features-by-route 15723b1fc; ready to merge claude/viewer-controls-early e5fff3c49 (PR 862)

## Resume

2026-12-25 04:58 UTC: claimed; read both branches' diffs (viewer.js:211 one argument, early-key-check both presets, probe.md wording); next: cargo build --release series-server pack-series in /tmp/wt-rev, rerun fix/zero/after mutants interleaved 3 each
2026-12-25 04:57 UTC: claimed. Next: the brief.

## Result

Done, no blocker. B1 and m1 of WKWEBVIEW-PAINT-STEPS-FIX-REVIEW closed (`docs/queue/WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW/findings.md`).
B1: `viewer.js:211` `showFrame(view.current)`, the only change to `viewer.js`; `View.show` still posts the slice, and an unstepped page still shows slice 1.
Rerun (*measured*), interleaved, seed 122505, 3 each: fix 3/3 pass in both presets; `showFrame(0)` mutant 3/3 fail on-demand only ("1 / 8" once settled); block-after mutant (built from the fix's own file, the move alone undone) 3/3 fail in both presets. Fixtures: headless Chromium (SwiftShader) in this container, TS client, 8 grey slices, the server held by SIGSTOP; behaviour only.
m1: `probe.md` Verdict 4 and the owner's paragraph say "waiting for review (PR 862)", corrected in place; nothing else changed.
Gate on the scratch merge into `claude/release-v0`: comment budget, line-doc sizes, links (the base's same 3) pass; the full gate not run (no WASM build here); CI did not run (0 check runs on `e5fff3c49`).
n1 (minor): `docs/client/design.md:61`'s rule does not say the early step is kept once the dial settles.
Ready to merge: `claude/viewer-controls-early`, `e5fff3c49` (PR 862). Ready to merge: `claude/app-features-by-route`, `15723b1fc` (the correction at `c2ba6cba6`, plus this review's line-doc entry).
For the owner: the fix holds. A key pressed while the viewer is still connecting moves the picture, and it stays where you moved it once the connection settles, in both loading modes. Undoing either half of the fix makes the test fail every time. The full gate still has to run on PR 862 on a machine that has the WASM build.
