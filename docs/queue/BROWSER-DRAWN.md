state: done
started: 2026-12-06 15:49 UTC
heartbeat: 2026-12-06 16:04 UTC
by: KWoohuYA
outputs: claude/us-element 77a1113a9 (lab/element/drawn_clips.py, drawn.html, drawn.mjs, rows/drawn-2026-12-06/), 697fef318 (docs/design/us-element.md §2, §3, §4; docs/lines/codecs.md); not merged, no PR
## Resume
Done 2026-12-06 16:04 UTC. Nothing to resume. BROWSER-DRAWN-REVIEW is due.
## Result
1. **8-bit grey survives every browser-drawn path** (*measured*): 2D canvas `drawImage`, WebGL2 `texImage2D` into RGBA8, RGBA16F and
   RGBA32F, and the paused video drawn to a canvas: R = Y on every pixel, 256 of 256 levels, 16 frames, 4:2:0 and 4:0:0.
2. **10-bit grey does not** (*measured*): every one of those paths gives 256 of 1 024 levels, float16 canvas and float textures
   included: the engine converts to 8 bits before the upload. So the DBT view loses two bits under window and level on any of
   them; a window w levels wide shows about w/4 greys (*derived*). Our painter keeps 1 024.
3. **WebGPU's external texture: not measured**; SwiftShader refused the import. The standard leaves its planes and conversion to the
   engine (quoted), so it is the one drawn path that might keep 10 bits: a phone probe, not assumed.
4. **Frames held open** (*measured*, software): 512 decoded frames kept unclosed, no stall. The stall the WebCodecs note warns of is a
   hardware pool's (*theory*); WebGPU's external texture needs the frame open while sampled, the canvas and WebGL2 paths do not.
5. **CSS filters** give a linear window only, in sRGB, on 8 bits (*derived* from the quoted definitions).
6. **Ranked for a phone arm**: (1) WebGL2 `texImage2D` of the VideoFrame for the clip, beside protocol A's `copyTo` form (CPU a
   frame, late frames, PSS, R = Y on hardware frames); (2) the element, protocol B with CPU and memory columns; (3) a WebGPU probe on
   the 10-bit ramp; (4) the 2D canvas, no arm. The DBT view stays on `copyTo`. Feeds US-PROTOCOL-COPIES.
7. Removes nothing; adds a lab probe and §2's second table. Not here: a phone, hardware frames, timings (SwiftShader's are not a
   GPU's), Firefox and Safari. `scripts/check_personal_paths.sh` flags `lab/element/colour.sh` line 8, which predates this row.

## Fixtures and limits

Headless Chromium 158.0.8127.88 (Playwright's), software decode (`prefer-software`), WebGL and WebGPU on SwiftShader, one 4-core
cloud container. Clips by `lab/element/drawn_clips.py`: horizontal grey ramps, 256 × 64 (8-bit) and 1024 × 64 (10-bit), frame k shifted
by k levels, 16 frames, G 8, lossless libaom, full range with a BT.709 colour description, 4:2:0 neutral chroma and 4:0:0; the video
element fed the same as fragmented MP4 through MSE, 3 seeks a clip. Synthetic and tiny: no noise, no real clip, no DBT frame size.
Rows: `claude/us-element:lab/element/rows/drawn-2026-12-06/` (`drawn.jsonl.gz`, `summary.txt`). The scorer's mutant
(`drawn.mjs --mutate`, every read level shifted by one) leaves no path exact.

## For the owner, in plain words

Today our viewer copies each decoded frame out of the browser's decoder and paints it itself, with its own window and level.
I checked what happens if instead we hand the decoded frame to the browser to draw, which saves that copy. I made test
pictures that contain every grey level, decoded them in a cloud browser, let the browser draw them each possible way, and read
the result back. For 8-bit pictures, like the ultrasound clips, every way is exact: nothing is lost. For 10-bit pictures, like the
DBT view, every way I could test keeps only a quarter of the grey levels (256 of 1 024), even when I asked for a high-precision
target. So with a narrow window, a DBT view drawn by the browser would show steps where ours shows smooth shades. One way,
WebGPU, I could not test in the cloud; it might keep the 10 bits, and one short phone test would tell. My recommendation: for
ultrasound, test on the phone a version that keeps our painter but hands it the frame directly (no copy), beside today's; keep the
video element test as planned; keep DBT as it is. Limits: a cloud browser decoding in software, made-up pictures, no phone.
