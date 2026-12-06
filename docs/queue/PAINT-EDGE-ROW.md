state: done
started: 2026-12-06 19:21 UTC
heartbeat: 2026-12-06 20:06 UTC
by: RMSQyP9y
outputs: claude/paint-edge-row 9dc330535 (from claude/eval-release c5b811b9b), draft PR 506 into claude/eval-release, not merged; docs/client/evidence/picture-edge-on-a-pixel-centre.md and its rows; cloud/ rows here
## Resume
Done. PR 506's CI (gate, deploy) green on 9dc330535 at 2026-12-06 20:06 UTC. Nothing left to this row. Owed after PAINT-EDGE-ROW-REVIEW, before any merge: the coordinator's GPU run on PR 506's head (check.mjs --renderer gl; mutants --renderer gl).
## Prediction (2026-12-06 19:23 UTC, before the cells; *theory*)
* The reference draws device row Y when its centre's display coordinate b = Y + 0.5 - y0 satisfies 0 <= b < dh: the top edge in, the bottom out (reference.js). Columns the same: the left in, the right out.
* The painter leaves the edge to the rasteriser. A fragment whose centre lies on an edge is covered by one of the two triangles that could share it, and which is not fixed by OpenGL ES (to be quoted from the spec at its source).
* Window space in GL runs upward; the canvas's rows run downward. A rule that takes the top and left edges in, applied to rows running up, takes our bottom edge in and leaves our top edge out: one whole row wrong at each horizontal edge on a centre, both edges at once, the full width; columns unaffected (x is not flipped). This is what the two GPUs showed (gpu/README.md).
* SwiftShader (ANGLE over Vulkan, the cloud's renderer): predicted to show the same fault as the NVIDIA card, which ran the same ANGLE Vulkan backend (*theory*, moderate: the flip is ANGLE's, the rule the Vulkan driver's).
* Off centre (0.25 px) and whole pixels: no wrong row on any renderer. Away from the edge rows: the fractional bounds already reported (|d| <= 5).
* The viewer can produce an edge on a centre by itself: fit (s x dh with a .5 fraction, the measured 362-wide case), zoom (+/- keys 1.25/0.8, ctrl-wheel 1.1), and a pan whose CSS px times a non-whole devicePixelRatio is a half (client/viewer/viewer.js pointermove, size()).
## Result
**First, for the coordinator: a measured slowdown under the standing rule.** A place-only 512² paint is 0.018 ms slower on SwiftShader (paired median, IQR 0.005 to 0.035, 78 of 100 rounds; A/A 0.003 ms, 50 of 100): the price of a correct border. The reviewer and the coordinator say whether it blocks.
* The prediction held on SwiftShader (*measured*, Chromium's SwiftShader, 4 cores): at the parent, 16 of 40 edge cells a DPR wrong, every one a whole row (the top lost and one extra at the bottom, or one extra under the picture at zoom 85/80); columns never. The two GPUs of 2026-12-02 showed the same.
* The fix (2e076e675): pass 2's quad drawn a pixel past the box, the scissor keeps the reference's pixels; no tie left to the rasteriser. All edge cells pass at DPR 1 and 2; exact cells unchanged; fractional max |Δ| unchanged (share differing -0.05 to +0.19 points).
* The tie turned either way (quad nudged 1/8 px): the parent wrong one way and right the other, the fix right both. 1/64 px did nothing on SwiftShader (vertex snapping; ES 3.0 allows 1/16).
* Mutants: the scissor dropped, the quad not extended, the kept edges turned, each caught by edge cells; the 1/512 px quad mutant, never caught before, now caught.
* Edge cells in the gate's --zoom1 (about 0.15 s). compare.js now shared by check.html and native.mjs.
* The gate --quick green but check_links.py (two links in docs/cloud-queue.md, failing the same on the parent); skips listed in cloud/gate-quick.txt (native painter: no lavapipe; no Firefox; ingest builds; nginx).
* Fixtures and limits: one synthetic 8-bit 40 x 24 frame bright to its border; SwiftShader only after the fix; no GPU, phone, Firefox, Intel, or a DPR that is not whole; the native painter not run.
* Not merged: the brief merges only after its review and the coordinator's GPU run.

**For the owner, in plain words.** The picture goes on screen as a rectangle of two triangles. When its bottom edge runs exactly through the middle of a row of screen pixels, the graphics chip decides whether that row is in the picture, and the standard lets each chip decide its own way. The chips tried, the cloud's software one included, decided the opposite way from our definition: one extra row under the picture, or the top row lost, which the viewer's own fit and zoom produce. Now the rectangle is drawn a little larger and a whole-pixel cut trims it to exactly our pixels, so the chip's choice no longer matters. It costs about 18 millionths of a second a picture on the software renderer; a real GPU still has to run the new check once.
