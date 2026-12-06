state: done
started: 2026-12-06 16:24 UTC
heartbeat: 2026-12-06 16:49 UTC
by: TwddnQME
outputs: findings here (no blocker); claude/us-element unchanged at 697fef318; not merged, no PR
## Resume
Done 2026-12-06 16:49 UTC. Nothing to resume. US-PROTOCOL-COPIES is due (no blocker open); it carries findings 1 and 5 onto the page it amends,
and the line `docs/lines/codecs.md`'s "Its review owed" (this review: no blocker, five findings).
## Result
1. **No blocker.** BROWSER-DRAWN's rows re-run identical (*measured*); its quotes verbatim at their sources; its ranking and "the DBT
   view stays on `copyTo`" stand. Five findings below, none blocking: a mislabelled cell (the element's 10-bit "measured" is the
   readback's limit), WebGPU's headless refusal is general (any frame), the mutant guards `exact` only, the CSS clamp, and how
   US-PROTOCOL-COPIES should time the `texImage2D` arm.
2. The branch's gate stops at a personal path from an earlier row (`lab/element/colour.sh:8`); with it patched locally the rest is
   green, 55 steps.

## Findings
**No blocker** (reviewed `claude/us-element` 77a1113a9 and 697fef318, BROWSER-DRAWN's two commits; nothing changed on the branch).
Confirmed (*measured*, this session): `drawn.mjs` re-run on freshly built clips, its summary identical line for line to the committed
one (Chromium 158.0.8127.88); the float16 canvas is float (`getContextAttributes().colorType` "float16", 0.50049 written and read back
between two 8-bit steps), so "a float16 canvas too" holds; the 15 quoted sentences found verbatim at the four sources (one apostrophe
straight for curly); WebGL 1.0's `TexImageSource` lists `VideoFrame` (its IDL); *w*/4 greys follows from 256 of 1 024 (*derived*).
Findings, none blocking, none changes the ranking or "the DBT view stays on `copyTo`":
1. **Should fix, a label.** The element's 10-bit cell, "256 of 1 024 (**measured**)", measures the readback, not the element: the only
   readback is the element's frame drawn to a canvas, the very step the `VideoFrame` rows show cutting any 10-bit frame to 256. Should
   read "not measured: the canvas readback is itself 8-bit (the `VideoFrame` rows)". The 8-bit cell is sound (the readback keeps 8 bits).
2. **WebGPU's refusal is the headless adapter's, not the 10-bit frame's** (*measured*): SwiftShader refuses `importExternalTexture`
   and `copyExternalImageToTexture` for an RGBA `VideoFrame` made from a canvas and for an 8-bit I420 buffer frame too, under four
   flag sets, while `copyExternalImageToTexture` from an OffscreenCanvas works. The page's "unknown" is the right word.
3. **Nit, the mutant.** `--mutate` (every `Math.round` + 1) kills `exact` only: `exactAt8` rounds both sides and survives (16 of 16
   frames still exact at 8 on every 8-bit path, re-run), and `distinct`, the count the 256-of-1 024 verdict rests on, uses no
   rounding. What guards that count is the planes path's 1 024 in the same run, a positive control; say so rather than "no path exact".
4. **Nit, derived.** CSS: "any slope with an intercept ≤ 0.5" ignores the clamp between the two functions ("The RGBA result from each
   filter primitive will be clamped into the allowable ranges for colors and opacity values", Filter Effects 1). With `brightness()`
   first, a narrow window (slope > 1) whose low edge is below black tops out at 0.5 + 0.5·c < 1. The set reachable is smaller; the
   conclusion (a linear filter, 8 bits, sRGB) stands.
5. **For US-PROTOCOL-COPIES** (*theory*, Chromium's upload source not read here): item 1's "removes the `copyTo`, the pack and the
   upload from the page's work" holds for a GPU-backed (hardware) frame; for a CPU-backed one the engine's conversion and upload run
   inside the `texImage2D` call, on the calling thread. So the arm times that call itself; and "one readback a frame" (`readPixels`)
   stalls the GPU each frame and would inflate the CPU time it sits beside: a sampled check (one frame in N) or a pass of its own.
Checks: comment budget ok on the three new files; links 0 unresolved; `check_personal_paths.sh` flags only `lab/element/colour.sh:8`,
which predates the row (as it said). Gate: `scripts/gate.sh --quick` on the branch's tip (697fef318) **stops at `check_personal_paths.sh`** on `lab/element/colour.sh:8` (95d3f2973, ELEMENT-COLOUR-MATCH, 10:16, before this row: owed by that line's next row, not this one); with that one line patched locally and not committed, the rest is **green**, 55 steps (skipped by the gate itself: the two ingests' comparison, the viewer's cross-codec arm and Firefox, the web host's check). Prerequisites built here first: the transport WASM (`wasm-pack` installed), the decoder vendor, the XXH3 reference, Python's `xxhash`.

## Fixtures and limits
The row's own: headless Chromium 158.0.8127.88 (Playwright's), `prefer-software` decode, WebGL and WebGPU on SwiftShader, one cloud
container; `drawn_clips.py`'s synthetic ramps (256 × 64 and 1024 × 64, 16 frames, lossless, full range, BT.709 described, 4:2:0 and
4:0:0). No phone, no hardware frame, no real clip, no timing claimed. My re-run's rows were not committed (identical summary); the
probes for findings 2 and the float16 canvas are a page of `getContextAttributes`, `putImageData` and imports, described above.

## For the owner, in plain words
I checked the previous session's experiment about letting the browser draw decoded frames instead of our own painter. I rebuilt
its test pictures and ran it again: same results to the last line. Its main points stand: for 8-bit ultrasound every browser drawing
path is exact; for the 10-bit DBT view every path I could test keeps only a quarter of the grey levels, so DBT keeps our painter. I
also confirmed that the cloud browser's WebGPU refuses every frame, not only 10-bit ones, so that path is truly untested, and the
phone is the place to test it. Four small corrections, none changing the advice: one table cell calls a number measured for the
video element when the measuring tool itself is the 8-bit bottleneck; the self-test of the probe is weaker than described; a CSS
detail is slightly over-stated; and the next row, which writes the phone protocol, should time the browser's upload itself and not
read back every frame, which would slow what it measures.
