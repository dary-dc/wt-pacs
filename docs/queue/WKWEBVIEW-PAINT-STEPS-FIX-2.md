state: done
started: 2026-12-25 04:48 UTC
heartbeat: 2026-12-25 04:54 UTC
by: 2HMnp9TS
outputs: claude/viewer-controls-early e5fff3c49, draft PR 862 into claude/release-v0; claude/app-features-by-route c2ba6cba6

## Resume

2026-12-25 04:53 UTC: test pushed 70d11cc3e: fix 3/3 pass, showFrame(0) mutant fails on-demand 3/3, block-after mutant fails both 3/3 (runs in ledger); next: scripts/gate.sh --brief --log, line doc, PR 862 read
2026-12-25 04:50 UTC: step 3 pushed: claude/app-features-by-route 11acd8cbc (wording, m1); step 1 d79d43cea; next: early-key-check in both presets + mutants once the release build ends, gate, push
2026-12-25 04:49 UTC: step 1 pushed on claude/viewer-controls-early (showFrame(view.current)); next: early-key-check.mjs in both presets, mutate, gate; then the wording on claude/app-features-by-route
2026-12-25 04:48 UTC: claimed. Next: the brief.

## Result

Done. B1 and m1 of WKWEBVIEW-PAINT-STEPS-FIX-REVIEW closed.
(1) `claude/viewer-controls-early` `e5fff3c49` (draft PR 862 into `claude/release-v0`): after the dial and the pairing settle, the on-demand preset runs `showFrame(view.current)`, not `showFrame(0)`, nothing else changed. What it removes: the page moving the reader back to slice 1. The slice the reader is on is the one asked for on the wire, which is what the reader needs, so that rule does not stop the change.
(2) `client/viewer/early-key-check.mjs` now runs the default preset and `?preset=on-demand`, each in a new browser context (on-demand's first load waits for the first picture only). In each it checks that the number moves to `2 / 8` while the dial is held, that it still reads `2 / 8` when the slider shows, and that slice 2 is then shown. Run three times each in a seeded order (20261225; *measured*): the fix passed 3/3; the `showFrame(0)` mutant failed on-demand only 3/3 ("1 / 8" once settled); the block-after mutant (`claude/release-v0`'s `viewer.js`) failed both presets 3/3. Fixtures: headless Chromium (SwiftShader) in this container, TS client, one grey frame ×8. These are behaviour checks only, no times.
(3) `claude/app-features-by-route` `11acd8cbc`, `c2ba6cba6`: Verdict 4's bullet and the owner's paragraph now describe the fix as a change waiting for review (PR 862), corrected in place.
Gate: `gate.sh --brief` stops at its prerequisites here (no WASM transport build). By hand these passed: the comment budget, the line docs' size (client.md 12 283 bytes, also on the scratch merge with `claude/release-v0`), the links (3 unresolved, the same 3 as on the base), tsc, `check.mjs` with TS `--cine` and `--preset on-demand`, `early-key-check` and `finger-check`. Logs: `docs/queue/WKWEBVIEW-PAINT-STEPS-FIX-2/` on the ledger. CI did not run: there are 0 check runs on `e5fff3c49`.
For the owner: if you pressed a key while the viewer was still connecting, it moved the picture. In the mode that loads images only when asked, though, the viewer then jumped back to the first image on its own. Now it stays on the image you moved to, in both modes. The test covers both modes and fails if either part of the fix is undone. The full gate still has to run on PR 862 somewhere that has the WASM build.
