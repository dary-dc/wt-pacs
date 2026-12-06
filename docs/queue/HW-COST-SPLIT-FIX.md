state: done
started: 2026-12-06 21:06 UTC
heartbeat: 2026-12-06 21:18 UTC
by: DHDGtiYx
outputs: claude/hardware-table 108d2b9f0 (tool), 3d2ddaf66 (rows), 471c46efa (words); no PR, nothing merged, nothing in the product
## Resume
Done 2026-12-06 21:18 UTC. Nothing to resume. Next: HW-COST-SPLIT-FIX-REVIEW (git diff 8fa108424 471c46efa on claude/hardware-table).
## Result
Fixed on `claude/hardware-table` from `8fa108424` (`git diff 8fa108424 471c46efa`): the tool, §22, its dry run rerun.

**B1 closed.** `lab/devices/hwcost.js` keeps one WebGL2 context for the page and one `RGBA16F` texture a size made by `texStorage2D`, with its framebuffer, all before the runs; `warm` decodes each size's frame once from each arm and draws it, untimed; the timed `draw` is `texSubImage2D` from the frame plus a 1-pixel read. Each frame is still used once.
**F6.** Mutant `~use` holds 10 ms inside every `native` copy: `native` a +10.0 ms, `output` a -0.1 ms (M). Killed.
**F5.** `interval` in `hwcost.mjs`: each a and b also as the lowest-highest of the rounds' own lines; §22.3 pre-registers the reading (held inside the band, refuted only wholly past the bound, else undecided; 99.2 % for 8 rounds, D). Unit-tested.
**F4.** `formats` counts each arm's decodes by pixel format; §22.3 names it the per-run check, logcat the session's.
**F2, F7, F8, F3** in §22.1-22.2: new step 8a (a decoder's first frame rendered and waited for before `output`, `frame_info_helper.cc` :217, :418-424, :121), step 9 "unless rendered earlier" (`maybe_render_early_manager`, the order T), the Tuneable 0-20 ms, the block-model feature and the Android version on step 3, one byte figure (455 345 B), the crossover 0.05-1.3 MP (0.34 at midpoints, D). Every quote re-fetched at tag 157.0.8103.79, sha256 prefixes equal to the review's.
**Dry run** (M; one container, 4 cores, headless Chromium 158 + SwiftShader, software only, 3 rounds, units rebuilt byte-identical): 16 of 16 PASS; software `draw` a 0.32 ms, b 16.74 ms/MP (rounds 15.88-17.86); old table kept as superseded, not comparable (another container). New tests mutated: both failed when broken.
**One finding beyond the brief**: the product's painter does not allocate once; `client/paint/paint-worker.js` `upload` makes a new `texStorage2D` texture for each new frame, so the probe's `draw` is the copy alone, without the product's allocation (stated in §22.3; D).

For the owner: the phone test of what a hardware-decoded frame costs had one flaw: its "draw with WebGL" timing also paid for building a fresh graphics context and texture every time. It now builds them once per picture size before timing starts, as the viewer does, so the time measured is the copy of the picture itself. The test also now shows where a time added inside a copy lands (in that copy, not in the decode), gives every fitted number a range across rounds so a prediction is only called right or wrong when the range clears it, and records which decoder really ran on each frame. From Chrome's code: a decoder's very first frame is drawn and waited on before it is handed over, so the first-frame time includes that. Nothing ran on a phone yet. One thing to know: our viewer itself makes a new texture for each new picture, a cost this test now leaves out.
