state: started
started: 2026-12-06 19:21 UTC
heartbeat: 2026-12-06 19:23 UTC
by: RMSQyP9y
outputs: (pending) docs/queue/PAINT-EDGE-ROW.md; a branch from claude/eval-release and a draft PR into it if a renderer is wrong
## Resume
Branch claude/paint-edge-row from claude/eval-release c5b811b9b (client/paint is byte-identical on claude/release-2026-12-07 972b5fe3b, so the change carries).
Done: the prediction below (written 2026-12-06 19:23 UTC, before any new cell ran). Next: the edge cells in client/paint/cells.mjs, check.html, check.mjs; run on SwiftShader (and llvmpipe Firefox if present); then (3) if wrong.

## Prediction (2026-12-06 19:23 UTC, before the cells; *theory*)
* The reference draws device row Y when its centre's display coordinate b = Y + 0.5 - y0 satisfies 0 <= b < dh: the top edge in, the bottom out (reference.js). Columns the same: the left in, the right out.
* The painter leaves the edge to the rasteriser. A fragment whose centre lies on an edge is covered by one of the two triangles that could share it, and which is not fixed by OpenGL ES (to be quoted from the spec at its source).
* Window space in GL runs upward; the canvas's rows run downward. A rule that takes the top and left edges in, applied to rows running up, takes our bottom edge in and leaves our top edge out: one whole row wrong at each horizontal edge on a centre, both edges at once, the full width; columns unaffected (x is not flipped). This is what the two GPUs showed (gpu/README.md).
* SwiftShader (ANGLE over Vulkan, the cloud's renderer): predicted to show the same fault as the NVIDIA card, which ran the same ANGLE Vulkan backend (*theory*, moderate: the flip is ANGLE's, the rule the Vulkan driver's).
* Off centre (0.25 px) and whole pixels: no wrong row on any renderer. Away from the edge rows: the fractional bounds already reported (|d| <= 5).
* The viewer can produce an edge on a centre by itself: fit (s x dh with a .5 fraction, the measured 362-wide case), zoom (+/- keys 1.25/0.8, ctrl-wheel 1.1), and a pan whose CSS px times a non-whole devicePixelRatio is a half (client/viewer/viewer.js pointermove, size()).
## Result
