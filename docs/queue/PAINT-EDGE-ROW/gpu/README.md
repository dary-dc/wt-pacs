# The painter's edge row on two GPUs, 2026-12-02

**The fault is there.** When the picture's top or bottom edge falls exactly on a pixel's centre, the painter draws a
whole row the CPU reference does not, or misses one it draws. Left and right edges never do it. Measured at `8233112a7`
(`claude/eval-release`), Chrome 158 headless, device pixel ratio 1, one run a renderer.

| geometry | NVIDIA RTX 3050 (ANGLE, Vulkan, NVK) | AMD Radeon 780M (ANGLE, OpenGL ES) |
| --- | --- | --- |
| 1:1, panned 0.5 px vertically: both edges on a centre | 16 of 16 wrong, the top row missing and one too many at the bottom | the same |
| zoom 0.5 of a 63 × 47 frame | 16 of 16 wrong, one row | the same |
| 1:1, panned 0.5 px sideways | 0 of 16 | 0 of 16 |
| panned 0.25 px either way; whole pixels | 0 of 48 | 0 of 48 |
| **the viewer's own fit**, 640 × 480 in a canvas 358, 362, 390, 394 and 414 wide (height x.5) | 4 of 5 wrong: one extra row below the picture (362 not) | the same |
| the same fit, 360 and 412 wide (whole height) | 0 of 2 | 0 of 2 |

The 16 are the four turns by both flips. Away from those rows the largest difference is 1 code. In the viewer's fit the
top edge is always a whole pixel, so a reader sees at most **one extra row under the picture**, repeating its last
line: nothing inside the picture moves. Why 362 is right was not traced (a corner's rounding off the tie would do it).

*Limits.* A synthetic bright 8-bit frame, no clinical fixture; no phone, no Intel GPU, no whole or fractional ratio but
1. Runs asked for on SwiftShader and with `--use-angle=vulkan` did not give those renderers (one reported the NVIDIA
card, the other had no WebGL2) and are not kept.

`probe.html` and `run.py` go in `client/paint/edge/` of a checkout: `python3 client/paint/edge/run.py OUT.json
[Chrome flags]`; `--use-angle=gl` picked the AMD card here. `run.py` starts a Flatpak Chrome with a throwaway profile.
