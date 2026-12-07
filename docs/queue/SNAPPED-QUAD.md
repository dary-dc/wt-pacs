state: done
started: 2026-12-07 13:21 UTC
heartbeat: 2026-12-07 13:44 UTC
by: rJ9YXDxM
outputs: claude/snapped-quad 7dbd22302 (from PR 506 head 9dc330535); draft PR 508 into claude/paint-edge-row; rows in docs/queue/SNAPPED-QUAD/ and docs/client/evidence/picture-edge-rows/
## Resume
Done. Nothing to resume. Next: SNAPPED-QUAD-REVIEW (blind); the GPU cells on the owner's machine (below).

## The rule (pre-registered 2026-12-07 13:21 UTC, before any row)

Candidate: the place pass's quad drawn on the kept whole-pixel box (corners at the kept pixels' edges, texture coordinates from the same map), no scissor. Baseline: PR 506's head 9dc330535 (the quad one pixel past the box, the scissor keeps the box). SwiftShader (Playwright's Chromium, ANGLE over Vulkan) in this container.

It **adopts on claude/snapped-quad** only if all four hold:

1. **Exact.** check.mjs, every cell at DPR 1 and 2, run twice: every exact cell equals the reference to the code and every edge cell covers exactly the reference's pixels, both runs.
2. **Mutants killed.** Each of these is caught by at least one exact or edge cell: the snap dropped (the corners on the unsnapped box, no scissor: the parent's rasteriser tie); the kept pixels' bottom and right in, top and left out; the quad moved by 1/512 px. And the tie turned either way (corners nudged 1/8 px down and up): every edge cell holds. A mutant that survives fails the rule.
3. **No slower.** cost.mjs's 512² pan (place-only paint), snap against scissor, 100 interleaved rounds, paired; an A/A (scissor against scissor) of 100 rounds the same way. Fails if the snap is slower in significantly more rounds (one-sided sign test p < 0.05) **and** its paired median exceeds the A/A's |paired median|. The 4096 x 3072 new frame is reported, not decided (its A/A read -32 ms on 12-06).
4. **Reported, not decided:** every fractional cell's max |Δ| and share differing against the reference, both arms, side by side.

GPU cells: not runnable here; written as a local command for the owner's machine. A verdict here is SwiftShader's only.

## Result

**Adopted on its branch: all four parts of the rule hold, on SwiftShader only.** `claude/snapped-quad` `809d2dac2`, draft PR 508 into `claude/paint-edge-row` (PR 506). Labels: *measured* (Playwright's Chromium, SwiftShader over ANGLE Vulkan, this container's 4 cores), *theory*. Fixtures and limits: the check's synthetic frames (grey8, rgb8, u16, ct12s, s8, edge8 40 x 24); no GPU, phone, Firefox, DPR that is not whole, or native painter.

The code is the review's probe with one change: the corners are taken straight from the integer kept pixels rather than recomputed through x0 + l*s*dw (the same quad, no float round trip).

1. **Exact** (*measured*): every exact and edge cell passes at DPR 1 and 2, two runs identical (`swiftshader-snap.txt`, `-run2`).
2. **Mutants** (*measured*, `swiftshader-mutants.txt`): corners on the unsnapped box 16 edge cells; kept rounding turned 24; 1/512 px move 16; nudged 1/8 px down or up, every edge cell holds. The first shows SwiftShader's tie does bite a quad on the box, so the snap is doing the work.
3. **Cost** (*measured*, 100 interleaved rounds): 512² place-only paint, snapped vs scissor paired median 0.000 ms (IQR -0.020 to 0.020), slower 45 / faster 48 / tied 7, one-sided sign test p 0.66; A/A scissor vs scissor 0.000 ms (IQR -0.015 to 0.020), 47/48/5. Not slower. 4096 x 3072 new frame unresolved (A/A -42 ms).
4. **Fractional cells** (*measured*, vs `swiftshader-scissor.txt` run the same day): none worse in max |Δ|, 16 of 50 better; largest 5 -> 1; every DPR 2 fractional pan and zoom 1.37 on rgb8, ct12s, s8 to 0. *Theory*: the scissor's corners sit a pixel out at fractional positions that the rasteriser snaps, shifting the interpolated map; whole-number corners do not move. Not traced inside SwiftShader.

Gate: `scripts/gate.sh --quick` green on the branch except `check_links.py`'s two broken links in `docs/cloud-queue.md`, which fail identically on PR 506's head (not this row's).

**Owed, local (the owner's machine with a GPU), on 809d2dac2:**
`NODE_PATH=$(npm root -g) node client/paint/check.mjs --renderer gl` and `NODE_PATH=$(npm root -g) node client/paint/check.mjs mutants --renderer gl`.

**For the owner, in plain words.** When the picture's edge lands exactly on the middle of a screen pixel, the graphics chip has to decide whether that pixel belongs to the picture, and the standard lets each chip decide its own way; PR 506 fixed this by drawing a slightly bigger picture and cutting it back with a "scissor". This row tried a simpler fix: draw the picture's rectangle so its corners sit exactly on pixel boundaries, so no pixel middle ever lands on the edge and there is nothing to decide. On the software renderer it is just as correct in every test, the deliberately broken versions are all caught, it is no slower (a tie in 100 paired rounds, as in the same-vs-same check), and it has a side benefit: zoomed and panned pictures come out closer to the exact answer (the worst pixel was off by 5 grey levels, now by 1). It also removes a few lines. It still needs the same check on a real graphics card before anything merges; the choice between merging PR 506 as is or with this change on top is the reviewer's and then yours.
