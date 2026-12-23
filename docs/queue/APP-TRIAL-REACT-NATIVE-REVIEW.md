state: done
started: 2026-12-23 06:51 UTC
heartbeat: 2026-12-23 06:58 UTC
by: ZeNrDAGE
outputs: docs/queue/APP-TRIAL-REACT-NATIVE-REVIEW/findings.md on claude/work-ledger; PR 720 not merged; fix rows appended

## Plan

Decided: whether PR 720 (`claude/app-trial-react-native` e6a551666) holds as the trial's result, read blind against its brief and §Reviews.
Checks, cheapest first: (1) the protocol commit 2792a1fab precedes the counted run 51266081279 (c005a4c5b) and was not edited after it;
(2) the committed rows are the run's artifact, and 56/56 frames, max delta 0, re-dials, line counts, 752 untouched lines recompute from them;
(3) each claim stays inside its fixtures (emulator, simulator, Wi-Fi off/on as "the change", iOS change not run and its stated cause);
(4) the code: nothing outside the brief changed against release-v0 (client/, server/, existing workflows), the workflow obeys §CI machines
(push-only to its branch, contents: read, no secret, actions pinned), verdict.mjs mutated to show it fails a wrong paint;
(5) the simpler form looked for, and APP-OPTIONS-REVIEW B4 (downloader.js) read against what ran.
Blockers append a fix row and its review; else "ready to merge" is not this row's: it ends "not merged" with findings.

## Resume

2026-12-23 06:57 UTC: 07:30: B1 found (lab/Cargo.lock drift: 26 crates at versions Cargo.lock lacks, scripts/dep_audit.py fails on the merged tree); rows byte-identical to the artifacts; 5 verdict mutants killed. Next: findings.md, fix rows, result
2026-12-23 06:55 UTC: 07:10: recomputed from the bundle with the product's WASM decoder: digests of frames 0/28/38 match; frame 38's screenshot crop = paintReference, 0 bytes differ, Android and iOS (scratch tool). Next: verdict.mjs mutants, Rust read (asks across re-dial), findings
2026-12-23 06:53 UTC: 06:58: plan pushed; artifacts of run 51266081279 downloaded to scratch (rgba/samples not in them); reading rows, App.js, verdict.mjs; next: screen crops cross-checked, workflow and Rust read, findings
2026-12-23 06:51 UTC: claimed. Next: the brief.

## Result

PR 720, `claude/app-trial-react-native` at `e6a551666`, read blind; not merged. Findings: `docs/queue/APP-TRIAL-REACT-NATIVE-REVIEW/findings.md`.
Held: protocol `2792a1fab` before counted run 51266081279 (`c005a4c5b`), protocol text unchanged after; the 11 committed rows byte-identical to the artifacts; nothing in `client/`, `server/` or an existing workflow changed; the new workflow obeys §CI machines.
Recomputed (measured): the product's WASM decoder on the run's `dbts_a1.sbnd` gives frames 0, 28, 38 their digests; frame 38's reference paint equals the screenshot crop, 0 of 3 686 400 bytes differ, Android and iOS. 5 of 5 verdict mutants killed.
B1 (blocker): the gate's dependency step fails on the branch merged onto `claude/release-v0`: `lab/Cargo.lock` holds 26 crates at versions `Cargo.lock` lacks (wgpu/naga 30.0.2 vs 30.0.1, jni 0.21.1 vs 0.22.4, …); the app's painter was so built on other wgpu patch versions than the product's.
M1: after Wi-Fi returns nothing is asked (all frames already held), so "nothing lost" across the second change rests on a dial only. m1–m4: visit 1's asks were in fact owed across the re-dial; `decodeThread` names the collecting thread; frames 0/28's paints not recomputable (`.rgba` not uploaded); Xcode, emulator, pods unpinned. n1–n3 counts and a comment.
Appended: APP-TRIAL-REACT-NATIVE-FIX (lock to the root's versions, run repeated with paints uploaded) and its review.
Not run: `scripts/gate.sh` (the container lacks the WASM client's build); its absence checks, comment budget and line-doc size run on the merged tree; no line doc changed (no branch of this row's own).
In plain words: the app trial's results are real; I re-decoded the images myself and the phone screen matched our reference pixel for pixel on both systems. But the branch would turn the release's automatic checks red, because the app pulled slightly newer versions of some libraries than the product uses; that must be fixed and the run repeated. The "nothing lost across both Wi-Fi switches" claim is also only shown for the first switch.
