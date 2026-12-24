state: done
started: 2026-12-24 02:21 UTC
heartbeat: 2026-12-24 02:58 UTC
by: xD1rk9xH
outputs: claude/nearby-strip-design, dad9fa091, PR 799

## Resume

2026-12-24 02:53 UTC: 02:53 d4557522d: fix built and tested (8 mutants killed, scratch), rows + play cells committed; (b) not reproduced in the stand-in unless decode is slower than the play. Next: evidence page docs/client/evidence/nearby-window.md, design.md lines, line doc, draft PR, appended rows for the product's (b) run.
2026-12-24 02:41 UTC: 02:41 5ea05ea0b: fix (a)(c) built: windowOf in controller.js, wholeGroups toLast in downloader.js; window/controller/presets/downloader tests pass. Next: gate --quick, mutants, strip before/after (node), evidence page docs/client/evidence/nearby-window.md, then (b).
2026-12-24 02:27 UTC: 03:00 30a0ae86c: promise-vs-held test in window.test.mjs (fails on release at G 8: over 1224, split 2792, short 394, strays 48 places; G 1 clean), rows docs/client/evidence/raw/nearby-window/release-8d8f81d40.jsonl. Next: fix (a)(c) in controller.js decodedCount/wantOrder by frames; then (b) order of decodes in a play.
2026-12-24 02:24 UTC: 02:45 read the brief, controller.js wantOrder/decodedCount, store.js, downloader wholeGroups/serveKept, window.test.mjs's world; branch claude/nearby-strip-design at release-v0 8d8f81d40, nothing pushed yet. Next: a node test (window.test.mjs) printing the promised window beside the held one at every frame, both ways, W 4..n, g 1 and 8.
2026-12-24 02:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: `claude/nearby-strip-design` dad9fa091, draft PR 799 into `claude/release-v0`; page `docs/client/evidence/nearby-window.md`.
Promise written first (§1) and held at every frame, both ways and three jumps, W 4 to 50, g 1 and g 8, 9 588 places, by `window.test.mjs` (derived, node stand-in, no cache/link/paint).
Release 8d8f81d40: g 1 matches everywhere; g 8 over W 1 224 places (store's floor of two groups, design), split by group count 1 582 (design, (c)), short 394 (fault: W 17-23, and W 49-50 never wants 48, 49), strays 48 (fault, (a): at the end 6 frames of the place before held).
Fix, one rule for g 1 and g 8: the window in frames (`wantOrder` loses its group branch, `windowOf` replaces `decodedCount` and rests the run's lowest frame on a keyframe where the frames below are ahead), the downloader decodes a group only to its last frame wanted, the store's budget is W. Every place matches after it; never more than W held.
No more decodes: a pass up then down at W 15, 34+40 -> 35+36; W 24, 26+32 -> 26+26. One cost: under g frames decoded twice once a pass at the series' top reading down. Reading down in groups the ahead count cycles 14..7 (10 promised): stated in the promise.
8 mutants killed. Every node test the gate runs passes, comment budget and links pass; the full gate stops at the WASM client prerequisite here (gate.log), and no CI ran on this branch.
(b) not reproduced: in the stand-in the reader outran only when decode was slower than the play (400 ms, one decoder), the same on both trees; ahead-first decode order tried, no change, not kept.
Appended NEARBY-PLAY-TIME and its review: the product's play timed per stage, decode rate first.
Read beside NEARBY-SMALL-WINDOW: its `?held=N` is in neither tree here; nothing of its scope taken.
Owner: whether reading down in groups may hold a share other than 3:1 (the keyframe edge) rather than decode frames it lets go.
