# A picture edge on a pixel's centre

**The question.** When the picture's edge falls exactly on a device pixel's centre, does the painter draw the pixels
its contract (`client/paint/reference.js`) draws? **Verdict (2026-12-06, SwiftShader measured, two GPUs measured
before the fix):** it did not, one whole row at a horizontal edge on every renderer tried; with the scissor it does on
SwiftShader in every cell, by construction on any renderer (*theory*), **not yet rerun on a GPU**. **2026-12-07**: the
quad drawn with its corners on the kept whole pixels, no scissor, is as exact, no slower, and nearer the reference in
the fractional cells, on SwiftShader (§The quad on whole pixels).

## Sources

[OpenGL ES 3.0.6](https://raw.githubusercontent.com/KhronosGroup/OpenGL-Registry/main/specs/es/3.0/es_spec_3.0.pdf)
(November 1, 2019), read 2026-12-06:

* §3.6.1, p. 105: "Fragment centers that lie inside of this polygon are produced by rasterization. Special treatment
  is given to a fragment whose center lies on a polygon edge. In such a case we require that if two polygons lie on
  either side of a common edge (with identical endpoints) on which a fragment center lies, then exactly one of the
  polygons results in the production of the fragment during rasterization."
  Which of the two is not stated: the tie is the implementation's.
* §4.1.2, p. 174: "If left ≤ xw < left + width and bottom ≤ yw < bottom + height, then the scissor test passes.
  Otherwise, the test fails and the fragment is discarded." Whole pixels, no tie.
* Table 6.28: `SUBPIXEL_BITS`, minimum 4. A vertex may be snapped to 1/16 px, so a quad nudged by less than that may
  not move at all (seen below: 1/64 px did nothing on SwiftShader).

## Prediction (*theory*, written before the cells ran)

The reference keeps device row Y when 0 ≤ Y + 0.5 − y0 < s·dh: the top and left edges in, the bottom and right out.
Window space in GL runs upward while the canvas's rows run downward, so a rule that takes the top-left edges in,
applied to rows running up, takes our bottom edge in and leaves our top edge out: one row wrong at each horizontal edge
on a centre, columns never. Predicted on SwiftShader (ANGLE over Vulkan, as the NVIDIA card ran).

Where the viewer meets it (`client/viewer/viewer.js`): the default fit (s·dh with a .5 fraction: a 640 × 480 clip in
a canvas 362 wide is 271.5 px high), the zoom keys and ctrl-wheel (× 1.25, × 0.8, × 1.1), and a pan whose CSS pixels
times a devicePixelRatio that is not whole land on a half. Since the fit rounds the box's corner down to a whole
pixel, the top and left edges are whole and only the bottom and right can sit on a centre, unless panned.

## Results

**Before the fix, two GPUs** (2026-12-02, a local machine; Chrome 158 headless, DPR 1, one run a renderer;
[`picture-edge-rows/probe.html`](picture-edge-rows/probe.html), `run.py`, rows `nvidia.jsonl`, `amd.jsonl`):

| geometry | NVIDIA RTX 3050 (ANGLE, Vulkan, NVK) | AMD Radeon 780M (ANGLE, OpenGL ES) |
| --- | --- | --- |
| 1:1, panned 0.5 px vertically: both edges on a centre | 16 of 16 wrong, the top row missing, one too many at the bottom | the same |
| zoom 0.5 of a 63 × 47 frame | 16 of 16 wrong, one row | the same |
| 1:1, panned 0.5 px sideways | 0 of 16 | 0 of 16 |
| panned 0.25 px either way; whole pixels | 0 of 48 | 0 of 48 |
| the viewer's fit, 640 × 480 in a canvas 358, 362, 390, 394, 414 wide | 4 of 5 wrong: one extra row under the picture (362 not; not traced) | the same |
| the same fit, 360 and 412 wide (whole height) | 0 of 2 | 0 of 2 |

**The cells now in the check** (`client/paint/cells.mjs`, `edgeCells`): a 40 × 24 8-bit frame bright to its border
(120–239, so black means outside), the identity window, each of the eight turns and flips, at DPR 1 and 2: whole
pixels; zoom 85/80 (42.5 × 25.5: the bottom and right edges on centres, as the fit); panned 0.5 device px down; 0.5
sideways; 0.25 both ways. An edge cell passes when the painter covers exactly the reference's pixels; |Δ| elsewhere is
reported as for a fractional cell. SwiftShader is Chromium's (Playwright's build), ANGLE over Vulkan, this container's
4 cores, 2026-12-06:

| | the parent (`c5b811b9b`) | the scissor |
| --- | --- | --- |
| zoom 85/80 | 16 of 16 wrong: one row under the picture (42 or 25 px) | 0 of 16 |
| panned 0.5 down | 16 of 16 wrong: the top row missing, one extra at the bottom (2 × 40 or 2 × 24 px) | 0 of 16 |
| panned 0.5 sideways, 0.25 both ways, whole | 0 of 48 | 0 of 48 |
| elsewhere, max \|Δ\| | 1 | 1 |
| the 1:1 exact cells | equal | equal (unchanged) |
| the fractional cells' max \|Δ\| | as the README | unchanged; the share of samples differing moved by −0.05 to +0.19 points |

So SwiftShader has the GPUs' rule (`swiftshader-parent.txt`, `swiftshader-fix.txt`). **The fix** (*superseded
2026-12-07* by the quad on whole pixels, below; kept as measured): the quad is drawn
one pixel past the box on every side and the scissor keeps the reference's pixels, [ceil(x0 − 0.5), ceil(x0 + s·dw −
0.5)) and the same in y; the clear runs before the scissor is on. No tie is left to the rasteriser: every kept pixel's
centre is at least half a pixel inside the quad, every other pixel is cut by a whole-pixel test.

**The tie turned either way** (`swiftshader-parent-nudge.txt`, `swiftshader-mutants.txt`): the quad nudged 1/8 px
down makes the parent wrong in all 16 tie cells, nudged up it makes it right; with the scissor, every edge cell holds
both ways. **Mutants** (DPR 1), each caught: the scissor dropped (61 exact cells, 40 edge cells); the quad not drawn
past the box (8 edge cells, on a renderer whose tie leaves the top out); the kept pixels' bottom and right in, top and
left out (24 edge cells); the quad moved by 1/512 px, which no cell caught before, now moves the kept pixels (16 edge
cells).

**What it costs** (`cost.mjs`, `cost.txt`, `cost-aa.txt`, rows `cost*-rows.json`; SwiftShader, settled by the read,
interleaved by `lab/order.mjs`, 100 rounds, each arm in its own page, *measured*): a place-only paint (a 1 px pan of a
512² frame on a 512² canvas) takes 0.018 ms longer with the scissor (paired median; IQR 0.005 to 0.035; slower in
78 of 100), against an A/A of 0.003 ms (IQR −0.015 to 0.025; 50 of 100): three GL calls and a ring of one pixel more
per paint, on a 0.08–0.10 ms paint. A new 4096 × 3072 frame: not resolved, the A/A's own paired median is −32 ms (IQR
±120 ms), larger than any change the scissor can make. These milliseconds are SwiftShader's, not a phone's.

## The quad on whole pixels (2026-12-07)

**The candidate**: the quad's corners are the kept pixels' own edges, [ceil(x0 − 0.5), ceil(x0 + s·dw − 0.5)) and the
same in y, whole numbers; the texture coordinate at each corner comes from the same map; no scissor. **Theory**: the
tie of §3.6.1 needs a centre on an edge, and a whole-pixel edge is half a pixel from every centre; §Table 6.28's
snapping moves a vertex by at most 1/16 px, and a whole number is already on any sub-pixel grid, so nothing moves.

**The rule, written before any row** (pre-registered on the work ledger, 2026-12-07 13:21 UTC): it replaces the scissor only if
every exact and edge cell passes at DPR 1 and 2 in two runs; the quad's corners put back on the box, the kept pixels'
rounding turned, and the 1/512 px move are each caught, and a 1/8 px nudge either way leaves every edge cell right;
and a place-only paint is not slower than the scissor beyond the A/A. The fractional cells are reported.

**Results** (SwiftShader, Chromium's, ANGLE over Vulkan, this container's 4 cores, the same frames and cells as above,
*measured*):

* Every exact cell equals the reference and every edge cell covers its pixels, at DPR 1 and 2, two identical runs
  (`swiftshader-snap.txt`; the scissor's run the same day, `swiftshader-scissor-0712.txt`).
* Mutants (`swiftshader-snap-mutants.txt`, DPR 1): the corners on the box, 16 edge cells; the rounding turned, 24; the
  1/512 px move, 16. Nudged 1/8 px down or up: every edge cell holds.
* The fractional cells, max |Δ| against the reference: none worse than the scissor's, 16 of 50 better; the largest 5
  with the scissor (the fractional pan), 1 with the quad on whole pixels; every fractional pan at DPR 2 and zoom 1.37 on three frames of five to 0 (the share
  of samples differing, e.g. ct12s pan 0.3,0.6 at DPR 1, 13.8 % to 0.4 %). *Theory*: the scissor's quad has its
  corners a pixel out at fractional positions, which the rasteriser snaps, shifting the whole interpolated map; whole
  corners are not moved. Not traced inside SwiftShader.
* The cost (`cost.mjs` with the scissor's worker routed, 100 interleaved rounds; `cost-snap.txt`, rows
  `cost-snap-rows.json`): a place-only paint of a 512² frame, paired median 0.000 ms (IQR −0.020 to 0.020), the quad on
  whole pixels slower in 45, faster in 48, tied in 7 (one-sided sign test p 0.66); the A/A the same way 0.000 ms (IQR
  −0.015 to 0.020; 47, 48, 5; `cost-snap-aa.txt`). The 4096 × 3072 new frame is unresolved as before (its A/A −42 ms).

**Verdict** (SwiftShader only): adopted on `claude/snapped-quad`, over PR 506's head. Three GL calls and the `kept`
rectangle go; the GPU run below is owed for it as it was for the scissor.

## Scope and what is open

* Measured: SwiftShader, Chromium, DPR 1 and 2, one synthetic 8-bit frame. The two GPUs: before the fix only, DPR 1,
  one run each. Not run: llvmpipe in Firefox (this container has no Firefox), any phone, Intel, a DPR that is not whole.
* **Owed on a machine with a GPU**, on `claude/snapped-quad`'s head (and PR 506's, if both are to be compared): `NODE_PATH=$(npm root -g) node client/paint/check.mjs
  --renderer gl` (every exact and edge cell; the edge cells must report 0 pixels covered unlike the reference), and
  `mutants --renderer gl`.
* The native painter (`client/native`, wgpu) runs the same cells (`node client/paint/native.mjs`); not run here (no
  lavapipe in this container). WebGPU's framebuffer rows run down, so its tie rule may already agree (*theory*).
* Why the 362-wide fit was right on both GPUs was not traced.
