state: started
started: 2026-12-07 13:21 UTC
heartbeat: 2026-12-07 13:23 UTC
by: rJ9YXDxM
outputs: claude/snapped-quad 05a80bf69; rows in docs/queue/SNAPPED-QUAD/
## Resume
Done: claude/snapped-quad 05a80bf69 (the quad on the kept box, corners from the integer kept pixels; mutants adapted); check.mjs twice (identical, all pass), mutants (rule 2 holds), the scissor head's cells for rule 4; rows in docs/queue/SNAPPED-QUAD/. Next: timing, from the branch checkout: NODE_PATH=$(npm root -g) ROWS=snap-vs-scissor-rows.json node docs/client/evidence/picture-edge-rows/cost.mjs SCISSOR_WORKER 100 (SCISSOR_WORKER = git show 9dc330535:client/paint/paint-worker.js); A/A from a 9dc330535 worktree with the same routed file.

## The rule (pre-registered 2026-12-07 13:21 UTC, before any row)

Candidate: the place pass's quad drawn on the kept whole-pixel box (corners at the kept pixels' edges, texture coordinates from the same map), no scissor. Baseline: PR 506's head 9dc330535 (the quad one pixel past the box, the scissor keeps the box). SwiftShader (Playwright's Chromium, ANGLE over Vulkan) in this container.

It **adopts on claude/snapped-quad** only if all four hold:

1. **Exact.** check.mjs, every cell at DPR 1 and 2, run twice: every exact cell equals the reference to the code and every edge cell covers exactly the reference's pixels, both runs.
2. **Mutants killed.** Each of these is caught by at least one exact or edge cell: the snap dropped (the corners on the unsnapped box, no scissor: the parent's rasteriser tie); the kept pixels' bottom and right in, top and left out; the quad moved by 1/512 px. And the tie turned either way (corners nudged 1/8 px down and up): every edge cell holds. A mutant that survives fails the rule.
3. **No slower.** cost.mjs's 512² pan (place-only paint), snap against scissor, 100 interleaved rounds, paired; an A/A (scissor against scissor) of 100 rounds the same way. Fails if the snap is slower in significantly more rounds (one-sided sign test p < 0.05) **and** its paired median exceeds the A/A's |paired median|. The 4096 x 3072 new frame is reported, not decided (its A/A read -32 ms on 12-06).
4. **Reported, not decided:** every fractional cell's max |Δ| and share differing against the reference, both arms, side by side.

GPU cells: not runnable here; written as a local command for the owner's machine. A verdict here is SwiftShader's only.
