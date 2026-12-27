state: done
started: 2026-12-27 05:27 UTC
heartbeat: 2026-12-27 05:52 UTC
by: ejkuQmjT
outputs: claude/android-paint-place 5bc451d8a0, draft PR 1062, run 52063176083

## Resume

2026-12-27 05:51 UTC: b-commit results pushed (fill 48/48 worst 0 vs parent 24/24 at 1; FETCH 0; bench +0.5 ms at 512² SwiftShader). Next: line doc app.md, scratch merge line-doc size check, draft PR into claude/android-paint-level, ledger done.
2026-12-27 05:37 UTC: Waiting on run 52063176083 (android job). Gate cannot run here: client/transport/wasm/pkg missing and wasm-pack/wasm32 not in this container (not installed, per procedure); comment budget ok, voi 15/15, paint-worker 3/3, check.mjs and mutants green by hand. Next: artifact -> lab/page-whole/rows/place-52063176083/ [skip ci], results section, line doc, draft PR into claude/android-paint-level.
2026-12-27 05:33 UTC: Bench rows committed (fix ~0.5 ms slower at 512² on SwiftShader, tie at 4096x3072). Run 52063176083 in progress (52063294125 cancelled: README-only duplicate). Next: wait, fetch artifact, rows to lab/page-whole/rows/place-52063176083/ [skip ci], results in page-whole-android.md, line doc, gate, draft PR into claude/android-paint-level.
2026-12-27 05:32 UTC: e740e9303e pre-registration, 47e0e42038 workflow+probe FETCH arm pushed; run 52063176083 (android-paint-level) in progress, ~45 min. Next: bench interleaved with parent locally; then read the run's artifact (gh api runs/52063176083/artifacts), commit rows to lab/page-whole/rows/place-52063176083/, results in page-whole-android.md, README client/paint, line doc, gate, draft PR into claude/android-paint-level.
2026-12-27 05:30 UTC: d70c36f2d0 pushed: place pass by texelFetch, mutants; check green locally (exact 0, fractional max 1), mutant half-texel caught by 69 exact cells. Next: probe FETCH arm, workflow android-paint-place (12 fill + 6 parent fill + 3 paint seeded), bench interleaved with parent.
2026-12-27 05:29 UTC: Claimed 05:27. Branch claude/android-paint-place from claude/android-paint-level 250603db18 (local, not pushed yet). Baseline check.mjs green locally. Next: place pass by texelFetch in client/paint/paint-worker.js, mutants in check.mjs, probe FETCH arm, workflow on the new branch (12 fill + 6 parent fill + 3 paint, seeded).
2026-12-27 05:27 UTC: claimed. Next: the brief.

## Result

Done 12-27. The place pass now reads four texels with `texelFetch` and weighs them by reference.js's own bilinear formula from gl_FragCoord. The picture texture is NEAREST and the coord varying is gone (`client/paint/paint-worker.js`). Branch claude/android-paint-place at 5bc451d8a0, draft PR 1062 into claude/android-paint-level, not merged.
Measured, run 52063176083 (API 36 emulator, WebView 133; pre-registered at e740e9303e; 21 visits in a seeded order, none missed):
- The fill: worst 0 in 48 of 48 read-backs. The parent's paint (250603db18), interleaved, was worst 1 in 24 of 24.
- The probe: FETCH had 0 wrong pixels at all 4 geometries (LINEAR still 172 254 wrong). The paint module was worst 0 on the demo-sized frame. Fractional cells were at most 1 (the parent reached 5).
- Locally, SwiftShader: check.mjs passes, every exact cell 0 at DPR 1 and 2, every fractional cell at most 1 (was up to 5). The half-texel-offset mutant is caught by 69 exact cells.
- Bench, interleaved 4+4: about 0.5 ms slower per paint at 512² on SwiftShader, with no overlap between the arms' medians. At 4096x3072 the two overlap.
- Option (2) was not built: it would leave fractional views to the GPU's filter.
Not run: the gate stops at its prerequisites here (the WASM client is not built, wasm-pack is absent, nothing installed); CI's gate did not run. Run by hand: the comment budget, voi 15/15, paint-worker 3/3. The workflow android-paint-level now triggers on this branch too.
Not measured: any phone's GPU, any GPU time.
Docs: page-whole-android.md §The place pass's fix; client/paint/README.md; viewer-in-app-shell.md's cause corrected in place; lines/app.md.
In plain words: the emulator's graphics chip smoothed the picture imprecisely, so some grey levels came out one step off. The viewer now does that smoothing itself, with the same sum our reference check uses, and the emulator's picture is exact every time. In a software renderer it costs about half a millisecond a picture. On a real phone's graphics chip it should cost almost nothing, but that is not yet measured.
Owner: none. The review (ANDROID-PAINT-PLACE-FIX-REVIEW) decides the merge and the 0.5 ms.
