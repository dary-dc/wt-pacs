state: done
started: 2026-12-22 22:34 UTC
heartbeat: 2026-12-22 22:47 UTC
by: ZbnCywuw
outputs: findings docs/queue/AV1-LOSSLESS-TO-LAB-REVIEW/findings.md at e6b8feb82; ready to merge claude/av1-lossless-to-lab bb2922223 (PR 675); fix rows AV1-LOSSLESS-TO-LAB-FIX, -REVIEW

## Plan

Blind review of PR 675 (`claude/av1-lossless-to-lab` bb2922223), this row's work being `d8dffb3f0..bb2922223` (base: release-v0 524e57ed0 + av1-unused-out).
1. Same bytes: decode every lossy AV1 series fixture the repository holds through each product decoder (browser client's JS + dav1d WASM in node, native `decode.rs`) at the base and at the tip, interleaved in one script, and compare a hash per frame; any difference is a blocker.
2. Claims rerun: the refusals by name (split, rct, depth 12, three planes, non-4:0:0, av1 without lossy) and the lab's lossless encode/decode path still working.
3. Mutants redone: the five the row names (decode.cpp 4:2:0 as grey, native split, native series, ingest refusal, dav1d any layout), plus one of my own on the lossy path.
4. Nothing outside the brief: every changed file read for a lossy-path change; the simpler form looked for.
5. Gate: `scripts/gate.sh --brief` on the tip in this container (steps it cannot run named), CI's run read.
Ends "ready to merge: branch, commit" or the fix rows appended. Not merged (Rows table).

## Resume

2026-12-22 22:43 UTC: 23:35 same bytes: 21/21 lossy ingests identical, 718/718 JS and 718/718 native decodes identical (rows c79fa32e6); mutants 5/5 redone killed, mine: native offset survives (m1); gate --quick running in /tmp/rv/tip; next: findings, fix row
2026-12-22 22:36 UTC: 22:50 plan pushed; worktrees /tmp/rv/{base=d8dffb3f0,tip=bb2922223}; ingest tools building into /tmp/rv/ibuild; next: same-bytes script over lossy fixtures, base vs tip, JS and native
2026-12-22 22:34 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PR 675 (`claude/av1-lossless-to-lab` `bb2922223`, work `d8dffb3f0..bb2922223`): **no blocker**; findings `docs/queue/AV1-LOSSLESS-TO-LAB-REVIEW/findings.md`.
Same bytes (measured, behaviour only, base and tip interleaved): 21 of 21 lossy-view series written byte-identical by both trees' ingest (7 synthetic 64×48 grey sets, unsigned 5–16 bits, signed 8 and 10, at Q8 G1, Q8 G8, Q24 G4); 718 of 720 frames identical through each tree's browser client (dav1d WASM in node) and native client, the committed depth-cut, g8–g10 and g8x20 included; the 2 others are a split lossless payload the tip refuses by name, as briefed. Rows and tools in `same-bytes/` (c79fa32e6); a planted offset bug shows up in 194 frames.
Limits: synthetic sets at one size; WebCodecs not run here (CI's Chromium steps); the native client decodes units alone, so in-group frames fail alike on both trees.
Claims rerun: native decode tests, av1.test.mjs, the refusal and merge tests pass; the lab still writes lossless AV1 byte-identical to before. CI run 51180387255 at 7c3ffca03 GATE OK; the tip differs only by the workflow's removal and one line-doc line. This container's gate stops at a missing wasm-pack build (named, not installed).
Mutants: the row's five killed; four of mine killed; the native offset mutant survives (m1: the removed s11/s13 were its only test). Fix row AV1-LOSSLESS-TO-LAB-FIX and its review appended. n1: COMPLEXITY-SUMMARY §4's text still says it waits on a phone run (coordinator's one-line fix).
ready to merge: claude/av1-lossless-to-lab, bb2922223 (not merged, per the row).
For the owner: removing lossless AV1 from the product left the visually lossless AV1 view exactly as it was. Every test series comes out of the ingest and the two viewers byte for byte the same as before. One test that guarded the native viewer's handling of signed images went away with the lossless files. A small follow-up row puts a test back.
