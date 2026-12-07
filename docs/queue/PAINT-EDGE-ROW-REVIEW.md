state: done
started: 2026-12-06 20:10 UTC
heartbeat: 2026-12-06 20:16 UTC
by: Bn2xs4fk
outputs: findings here and in PR 506's body; this status folder (the head's and the parent's cells, mutants, a scratch probe of a snapped quad with its check and cost rows); nothing changed on claude/paint-edge-row, nothing merged
## Resume
Done. Nothing to resume. Next, as the brief says: the coordinator's GPU run on PR 506's head (check.mjs --renderer gl; mutants --renderer gl), and the coordinator's word on the slowdown (F1) before any merge.
## Result
**No blocker in the code.** Reviewed `claude/paint-edge-row` at `9dc330535` against `claude/eval-release` `c5b811b9b`. Labels: *measured* (re-run here: Playwright's Chromium, SwiftShader over ANGLE Vulkan, this container's 4 cores), *derived* (by hand or from the rows), *theory*.
Fixtures and limits: the check's synthetic frames (grey8, rgb8, u16, ct12s, s8, the new 40 x 24 edge8); SwiftShader only; no GPU, phone, Firefox, or a DPR that is not whole; the native painter seen only in the PR's CI log.

1. **The cells do put edges on centres** (*derived*, three by hand; canvas 100 x 72 CSS px). edge8 zoom 85/80 r0 at DPR 1: s*dw x s*dh = 42.5 x 25.5, x0 = floor(28.75) = 28, y0 = floor(23.25) = 23, so the right edge is 70.5 and the bottom 48.5, both centres. The same at DPR 2 (200 x 144): x0 = 78, y0 = 59, right 120.5, bottom 84.5. r90 at DPR 1: 25.5 x 42.5, x0 = 37, y0 = 14, right 62.5, bottom 56.5. "y on centre@2": pan 0.25 CSS = 0.5 device, y0 = 60 + 0.5, top 60.5 and bottom 84.5. The parent's coverage errors match: 42 px (one row of 42) and 2 x 40 px (top lost, one extra) at r0.
2. **The fault and the fix reproduce** (*measured*). The parent's paint-worker.js under the new cells: 32 FAIL, 16 a DPR, exactly the zoom and y-on-centre cells, columns never (`swiftshader-parent-cells.txt`). The head: every exact and edge cell passes, deterministic over two runs (`swiftshader-head.txt`).
3. **No exact cell moved** (*measured*): head against parent, every non-edge line identical but 26 fractional lines' shares (max |Δ| unchanged everywhere), as the PR says.
4. **The tie turned either way holds** (*measured*): `mutants` reproduces `swiftshader-mutants.txt` line for line, the 1/8 px nudge both ways "every edge cell holds"; each new mutant caught (40, 8, 24 edge cells; 61 exact for the scissor dropped).
5. **The timing re-read from the rows** (*derived*): cost-rows.json 512² pan paired median +0.0175 ms, IQR 0.005 to 0.035, 78/100 slower (sign test p 2e-8); A/A +0.0025, 50/100. A rerun here (*measured*, `cost.txt`): +0.025 ms, 74/100 (p 2e-6). The slowdown is real on SwiftShader, about 20 % of a 0.1 ms place-only paint.
6. **The native painter was run, by CI** (N1, words): the PR's gate job (2026-12-06 20:00:04 UTC, wgpu on lavapipe) printed "every 1:1 whole-pixel cell equals the reference to the code; every edge cell covers its pixels". The evidence's "not run here (no lavapipe in this container)" and the PR body's "the native painter not run" should say so, corrected in place.
7. N2 (no change asked): the brief's "both flips" is covered by four turns x flipH (flipV is r180 + flipH).

**F1, for the coordinator (the standing rule: a slowdown blocks).** My reading: not a blocker. The parent breaks the painter's contract on every renderer tried (SwiftShader and two GPUs), the cost is 10-25 µs a paint on a software renderer, and no correct alternative probed here is measurably cheaper. **A scratch probe** (`probe-snapped-quad.diff`, not pushed to the branch): the quad drawn exactly on the kept whole-pixel box, its texture coordinates from the same map, no scissor. Every exact and edge cell passes; its two rule mutants are caught (48 and 32 cells); against the scissor 0.000 ms, 47/100 (p 0.62), against the parent +0.010, 64/100 (p 0.007). Unexpectedly it brings the fractional cells nearer the reference (*measured*, SwiftShader): the fractional pan's max |Δ| 4-5 to 0-1, zoom 1.37's 2 to 0 (`probe-snapped-check.txt`); *theory*: corners on whole pixels escape the vertex's sub-pixel snapping, which the README's "fixed-point filtering weights" guess did not check. A candidate for its own row, one candidate a row (Amendment 24); it does not hold this PR.

**For the owner, in plain words.** I checked the fix from scratch. The test pictures really do put the picture's edge through the middle of a row of screen pixels; the old painter really did get one row wrong there; the new one gets every case right, also when the graphics chip's choice is pushed one way or the other; nothing that was right before changed. The fix costs a few hundredths of a millisecond a picture on the software renderer, which I think is worth a correct border. I also tried a simpler fix, drawing the picture's rectangle exactly on whole pixels: it was as correct, cost no more than the scissor, and made zoomed and panned pictures closer to the exact answer. That could be a later small change. A real GPU still has to run the new check before the merge.

## Coordinator's word on F1 (2026-12-07 13:10 UTC)

Not a blocker. The rule that a slowdown blocks compares against a correct alternative. The parent draws a wrong row on every
renderer tried, so its speed is not a baseline, and no correct form probed here is measurably cheaper. The snapped-quad probe is
queued as its own row, SNAPPED-QUAD (`docs/queue-2026-12-05.md`). The GPU run on PR 506's head (`check.mjs --renderer gl`, mutants
`--renderer gl`) is still owed. It is local, on the owner's machine.
