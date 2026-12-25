state: done
started: 2026-12-25 03:59 UTC
heartbeat: 2026-12-25 04:35 UTC
by: FSsQbrnG
outputs: claude/app-features-by-route f28624dd2; claude/viewer-controls-early aedcfc11b, draft PR 862 into claude/release-v0

## Resume

2026-12-25 04:09 UTC: Step 2 code on claude/viewer-controls-early (from release-v0 2b7610d05): controls moved above await connectView(); client/viewer/early-key-check.mjs passes 3/3, fails 2/2 on release-v0's viewer.js. Next: scripts/gate.sh --brief --log, draft PR into claude/release-v0, line doc, done.
2026-12-25 04:00 UTC: Step 1 done: correction in place on claude/app-features-by-route f28624dd2. Next: claude/viewer-controls-early from claude/release-v0 2b7610d05, move the controls' block above await connectView(), browser test + mutant, gate, draft PR into claude/release-v0.
2026-12-25 03:59 UTC: claimed. Next: the brief.

## Result

Done. (1) Corrected in place on `claude/app-features-by-route` `f28624dd2`: in Results 4, order 6's first key moved nothing, because the page had not yet registered its controls (*measured*, the row: seven keys moved six slices; the cause is *derived* from `viewer.js`). Only order 2's two steps and slice 6 were a later frame shown instead. Verdict 4's *Found* bullet now says what is done; Results 5's `cleared.log` sentence is fixed (review m1); the owner's paragraph gains one sentence.
(2) `claude/viewer-controls-early` `aedcfc11b`, from `claude/release-v0` `2b7610d05`, draft PR 862: the block of controls moved above `await connectView()`, nothing added. No handler needs the pair: the lossless button stays hidden until the exact series connects. One rule added to `docs/client/design.md`.
Test `client/viewer/early-key-check.mjs`: the series server is stopped, so the dial is held, and the first picture comes from the cache with the slider still hidden. The right arrow must then show `2 / 8`. Passes 4/4. Mutated (release-v0's `viewer.js`): fails 2/2, "1 / 8" left at "1 / 8". Fixtures: headless Chromium, TS client, one grey frame ×8; behaviour only.
Gate: `gate.sh --brief` stops at its prerequisites here (no WASM transport build; `wasm-pack` is not installed). CI did not run (no workflow on the branch or the PR). The steps were run one by one and pass, except `crafted.mjs` and `fallback-check.mjs`, which fail the same with the base and the fixed `viewer.js`, interleaved twice: both need the missing WASM. Logs: `docs/queue/WKWEBVIEW-PAINT-STEPS-FIX/`.
For the owner: when the first picture came quickly from the phone's own copy of the images, the viewer ignored the arrow keys and gestures for a moment, until its connection to the server finished. Now it listens from the start, so the first press always moves the picture. The full gate still has to run on PR 862 somewhere that has the WASM build.
