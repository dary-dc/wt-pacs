state: done
started: 2026-12-23 08:37 UTC
heartbeat: 2026-12-23 09:21 UTC
by: 9iuLfLVD
outputs: claude/safari-paint-hold, dd9067f6f, PR 731

## Resume

2026-12-23 09:17 UTC: fb4fb5493: run 51293963914 (hand-off stand-in) in flight; next: read handoff.txt per image into rows/handoff-1, verdict §10, line doc, PR, done
2026-12-23 09:07 UTC: fb4fb5493: §10 stand-in pre-registered and pushed (run 3 on this commit); next: read handoff.txt per image into rows/handoff-1, then verdict, line doc, PR, done
2026-12-23 09:05 UTC: 8dd05a6ab: preserve refuted, restore holds (rows preserve-1); next: lab stand-in for the transferToImageBitmap hand-off (handoff page + driver), §10 pre-registered, run 3
2026-12-23 08:53 UTC: 3b839fea0: restore handler + check (4 mutants caught), §8 result, §9 pre-registered; next: read run 2 (safari-paint-hold on 3b839fea0) with beat_summary.py/held_summary.py into rows/preserve-1, then ship or refute preserveDrawingBuffer
2026-12-23 08:50 UTC: rows beats-1 pushed: view worker silent ~0-15 s, no slow call -> task-end hand-off; next: restore handler + run 2 (preserveDrawingBuffer variant vs base, interleaved)
2026-12-23 08:40 UTC: 6ba0d23ad: §8 pre-registered, beats rig (beat.js, beats.sh, safari-paint-hold.yml) pushed; next: read the run's artifacts with beat_summary.py, then the fix per §8
2026-12-23 08:37 UTC: claimed. Next: the brief.

## Result

Done: `claude/safari-paint-hold` dd9067f6f, draft PR 731 into `claude/safari-stepping-stall` (merged up to its 8914c043f); `where-safari-holds-the-asks.md` §8–§12, pre-registered before each run (6ba0d23ad, 3b839fea0, fb4fb5493).
Fixtures: CI macos-26 (26.7.3) and macos-15 (15.8.3), arm64 VMs with virtual GPUs, Safari 27.2, Chrome 159; the rig of redial-after-a-drop §3; behaviour only, no time quoted as a reader's; no real Mac or phone.
Measured, run 51288884642: each worker's beats (lab only, beat.js on the CI checkout): Safari's view worker silent ~15 s from a paint, 8 of 8; downloader and decoders beat throughout; no WebGL/canvas/postMessage call of 20 ms: held between tasks, at the frame's hand-off.
Measured, run 51291379017: preserveDrawingBuffer does not free it (refuted, 4 of 4, interleaved against the product).
Built: the painter remakes its state on webglcontextrestored and the view worker repaints; on the runners the reader's frame now paints ~15.5 s after the step instead of never, and the restored context never holds again (8 of 8). Test in check.mjs (restore probe), 4 of 4 mutants caught.
Measured, run 51293963914 (stand-in, the product's painter alone): transferred canvas holds 6 of 6; an ImageBitmap hand-off to a bitmaprenderer canvas never holds, 6 of 6; Chrome fine in both.
Not done: Safari's 500ms arm 7 of 7 — the hand-off that frees it changes the page's canvas (structural), so proposed (§11), not built; SAFARI-BITMAP-HANDOFF appended, held. Gate not run here (the WASM client prerequisite needs tools this container lacks); check.mjs --zoom1, view-worker and controller tests, comment budget and line-doc size pass here; CI's gate does not run on this branch.
Owner: on a real Mac or iPhone, open the demo with ?preset=on-demand and press the right arrow a few times. Every press shows a new frame: real hardware is fine, the recovery is enough, and the held row closes. A freeze: the hand-off is worth building (the held row).
