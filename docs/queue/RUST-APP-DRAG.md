state: done
started: 2026-12-25 19:53 UTC
heartbeat: 2026-12-25 22:15 UTC
by: vvSaF2Ky
outputs: claude/rust-app-drag, 19b3904e8, PR 929

## Resume

2026-12-25 22:09 UTC: waiting on confirm run 51851709187 android job
2026-12-25 21:59 UTC: waiting on confirm run 51851709187 android job
2026-12-25 21:49 UTC: waiting on confirm run 51851709187
2026-12-25 21:40 UTC: PR 929 draft into claude/rust-app-trial at d18ce1d21; RUST-APP-FLICK + review appended; gate log pushed (stopped at prerequisites: no wasm-pack); waiting on confirm run 51851709187 (merged tree, drags after rotate); then ledger.py done
2026-12-25 21:37 UTC: 8c9ca6a19: merged claude/rust-app-trial (its fit visit, stricter drag check) into this branch; CI run on it confirms; next: gate.sh --brief (log in ledger tree), draft PR, append fix row + review, done
2026-12-25 21:36 UTC: 6378f18d8: results written (back gesture is the cause, fixed by exclusion; fast flick short: paint on window thread + release ignored); confirm run on it in CI; next: gate.sh --brief, draft PR into claude/rust-app-trial, append fix row RUST-APP-FLICK + review, done
2026-12-25 21:31 UTC: waiting on counted run 51847393685 android job (four drag visits)
2026-12-25 21:21 UTC: waiting on counted run 51847393685 android job
2026-12-25 21:11 UTC: waiting on counted run 51847393685 (f248efd57)
2026-12-25 21:01 UTC: f248efd57: second try showed nav switch relaunches the activity; navigation now per visit (open, plain-three, plain, open-three, 15 arms each); counted run in CI; next: tabulate with scratchpad arms.py, commit rows, results
2026-12-25 20:56 UTC: still waiting on run 51843265970 android job (60 arms take ~15 min more than the trial)
2026-12-25 20:46 UTC: still waiting on run 51843265970 android job (ios green); next as before
2026-12-25 20:36 UTC: waiting on counted run 51843265970 (16047c2ff); tabulator in scratchpad arms.py; next: download rust-app-android, tabulate, commit raw rows, write results
2026-12-25 20:26 UTC: 16047c2ff: exclusion fix (Edges.java + keep_from_edges), 30 arms x {open, plain} visits, protocol revised; counted run on it in CI; next: wait, download rust-app-android, tabulate out/{open,plain}/drags/arms.jsonl against rows
2026-12-25 20:21 UTC: try 51840209917 read: the trial's swipe (from x=50 px) ends ~110 ms after the press (hover off at 35 logical px), motionevent from x=291 follows every move to 43; suspect the system back-gesture zone at the left edge cancelling the touch; run.sh loop lost its stdin to adb after arm 1 (fix: mapfile). Next: nav-mode arms, exclusion fix, rerun
2026-12-25 20:11 UTC: waiting on try run 51840209917 (750e04f37); next: download rust-app-android artifact, read out/plain/drags/arms.jsonl and rows.json
2026-12-25 20:01 UTC: b059f7514 protocol pushed; try run 51840209917 on 750e04f37 in progress; next: wait for it (gh api runs/51840209917), download rust-app-android artifact, read out/plain/drags
2026-12-25 20:00 UTC: 750e04f37 pushed (probe rows + 10 drag arms in plain visit, workflow on this branch); CI rust-app run on it is the try; next: protocol section in docs/native/evidence/rust-app.md §Drag, then read the try's artifact
2026-12-25 19:57 UTC: Branch claude/rust-app-drag from claude/rust-app-trial 24ee286bb pushed; next: pointer probe in app.slint, drag arms in android/run.sh, workflow on this branch, CI run
2026-12-25 19:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. Cause found (outcome a, where the press lands): Android's back gesture. Under gesture navigation a swipe starting within the edge's reach (the trial's press at 50 px, the thumb at 68 px) is taken by the system after its first moves; the slider hears the touch end at 67-160 px (measured, emulator, run 51847393685 at f248efd57, protocol pushed first).
Fix in lab/rust-app/: the slider's rectangle kept from the gesture via View.setSystemGestureExclusionRects (android/Edges.java, 15 lines; keep_from_edges in lib.rs), as Android's own SeekBar does unasked (S6); Slint 1.19.1 does not. Kept or under three-button navigation, the same drags follow.
Arms: 4 visits x 15 (start x input), navigation per visit. Open + gesture: 0 of 10 edge/thumb arms pass; kept: 13 of 15 (plain), 12 (plain-three).
Residual, every visit: fast swipes (200 ms, some 800 ms) land short (6-38 of 42): each frame's paint holds the window's thread 109-292 ms (SwiftShader) and Slint's slider takes no value from the release. Fix row RUST-APP-FLICK and its review appended.
Rerun on the tree merged with claude/rust-app-trial (51851709187 at 8c9ca6a19): plain passes every trial check, the corrected drag check included.
Fixtures: dbts_a1 (56 frames), one API 36 x86_64 emulator on a GitHub runner, injected input; behaviour only, no time is a phone's.
Gate: stopped at prerequisites (no wasm-pack here); comment budget, line-doc size, links (3 unresolved, same as target), personal paths run by hand; CI gate does not run on a PR into this branch.
Outputs: claude/rust-app-drag 19b3904e8, draft PR 929 into claude/rust-app-trial; docs/native/evidence/rust-app.md §The drag on Android.
