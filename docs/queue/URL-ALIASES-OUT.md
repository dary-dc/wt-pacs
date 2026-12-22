state: done
started: 2026-12-22 23:14 UTC
heartbeat: 2026-12-22 23:31 UTC
by: U9qBAcpV
outputs: claude/url-aliases-out, 4a03ea707, PR 685

## Resume

2026-12-22 23:20 UTC: 146b25022 pushed; gate stops at prerequisites (no wasm-pack: client/transport/wasm/pkg missing, not installed per procedure); building series-server to run level-check, series-check, check.mjs ts arms by hand
2026-12-22 23:19 UTC: 146b25022: docs corrected; next: gate --brief (log to ledger), viewer checks run_check.sh arms, demo/series/level-check, PR
2026-12-22 23:18 UTC: 748c643a7: setters rewritten to ?preset= (check.mjs --preset); next: docs (README, client/README, ARCHITECTURE:98,747, api-v0 D3), then gate, viewer checks per arm, PR
2026-12-22 23:17 UTC: 2dbaf9fd7: presets.js refuses ?fill/?window, viewer.js ?view= refusal gone, tests fail-first shown; next: rewrite setters (check.mjs --preset, demo/series/level-check, order-trace, lab levers/check-page, total-time run.mjs, window-v0, ranked-deep-cause, window-strip), then docs
2026-12-22 23:15 UTC: branch claude/url-aliases-out at release-v0 524e57ed0; next: presets.js refuses ?fill=/?window= by name (findings M1), viewer.js drops ?view= refusal, every setter to ?preset=
2026-12-22 23:14 UTC: claimed. Next: the brief.

## Result

Done: `claude/url-aliases-out` at `4a03ea707`, draft PR 685 into `claude/release-v0`.
Change: `?preset=` is now the only name for data usage. A link with `?fill=` or `?window=` is refused by name (SURFACE-CENSUS-REVIEW M1), not opened under the default. `?view=` is no longer refused, so an old link opens the one view. Every setter was rewritten to `?preset=`, and `check.mjs` takes `--preset NAME` in place of `--fill 0` and `--window v0`. Docs were corrected in place, and api-v0 D3 is read as the preset, not its alias.
Tests that fail first (measured): `presets.test.mjs`, `crafted.mjs` and `levers.test.mjs` fail on the parent and pass at the tip. A mutant that drops `window` fails the unit test.
Viewer checks run here: `run_check.sh`'s ts arms (one container, headless Chromium with SwiftShader, loopback, the contract's grey frame ×3). These cover on demand, the strip under nearby, wider and on demand, tabs, phones, level (wider refused under level), finger and series. Also run: `order-trace.mjs` (same tree twice, its 3 mutants killed) and `node --test` on `client/view` and `client/viewer` (36 of 36).
Not run: `gate.sh` stops at its prerequisites because there is no `wasm-pack` here and the worker installs nothing (log in this row's folder). The WASM client's arms, `demo-check.mjs` (it needs the demo set) and Firefox did not run. Before merging, the review should run the gate where `wasm-pack` is installed.
Already failing on the parent: `crafted.mjs`'s `?client=ws` arm, here.
Left as they are: pinned historical harnesses (`lab/proposals/*`, `lab/window-v0/jump.mjs`), which run an old tree's viewer, and dated results.
In plain words: a link now names its data usage one way. An old shortcut in a link gets a clear refusal rather than quietly downloading the whole series, and an old view link simply opens the viewer.
