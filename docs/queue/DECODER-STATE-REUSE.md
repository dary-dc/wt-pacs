state: done
started: 2026-12-07 01:41 UTC
heartbeat: 2026-12-07 01:53 UTC
by: j8E1nhSo
outputs: claude/revisit-cost at e05840827: docs/client/evidence/revisit-cost.md §4 (e1721f4e9); lab/revisit-cost/decodes.mjs and refs.py, rows decodes-2026-12-07.jsonl, decodes-summary-2026-12-07.txt, decodes-budget12-summary-2026-12-07.txt, refs-g8/g16-2026-12-07.txt (dd1e8ec5a); docs/lines/client.md. No PR (none asked); not merged.
## Resume
Done 2026-12-07. Next row: DECODER-STATE-REUSE-REVIEW (another session).
## Result
1. Sources quoted (revisit-cost.md 4.1): AV1 7.20 saves per reference slot samples, motion vectors, CDFs, segmentation and loop-filter state; WebCodecs' VideoDecoder takes only coded chunks and needs a key chunk after configure or flush; dav1d 1.5.4's 13 API functions take only coded data. Neither API accepts a decoded frame as a reference.
2. Measured on a synthetic stream with the product's aomenc flags through libaom 3.8.2 (not 3.15.1): frame k references every earlier frame of its group (up to 7), its CDFs from k-1, use_ref_frame_mvs 1. Pixels alone could not stand in.
3. Counted headless with the product's FrameStore, wantFrom and downloader.js, stand-in decoders of equal cost (50 frames, W 15, G 1/8/16, 1 323 moves): no held frame was ever decoded before a miss of its group, so reuse saves 0; mutant check: a 12-frame budget at G 8 makes 473 such decodes. Step back mid-group costs its position (M at G 8: 5 decodes), a jump (G+1)/2 on average.
4. A decoder kept alive at an edge: forward needs nothing (a key frame), backward it costs about the memory of holding the G-1 frames, which serve G-1 steps instead of one: dominated (derived). The element cannot match: every step a seek, k-key+1 decodes (ELEMENT-SEEK-DECODES).
5. Found on the way, theory, not built: a group is decoded to its end even when its later frames are held; stopping at the last miss would spare 26 (G 8) and 70 (G 16) decodes in these cells, none before the slice asked, but they share the cores during a refill.
Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites here (transport_wasm_bg.wasm missing); docs and lab only; comment budget ok on both new files. Fixtures: one synthetic stream for the references, a headless model for the count; nothing timed, nothing for a phone.
For the owner: an AV1 frame is not rebuilt from the picture before it alone; the decoder keeps, beside each earlier picture, its motion vectors and statistics, and the browser offers no way to hand any of that back. Even if it did, our window keeps whole groups, so the frames a step past it would need are never the ones it holds. The cheap lever left is to stop decoding a group once the frames asked are out.
Owner decision: none.
