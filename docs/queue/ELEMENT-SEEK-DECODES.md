state: done
started: 2026-12-06 21:42 UTC
heartbeat: 2026-12-06 22:04 UTC
by: xSKSdSMv
outputs: claude/us-element at 7239a0e08: docs/video-containers/evidence/element-step.md §3 (pre-registered 2f4dcac6e, results 56d6ea94d, b74cdf2cb); lab/element/decodes.html, decodes.mjs, decodes_summary.py; rows lab/element/rows/element-decodes-2026-12-06/; us-element.md §1's step line and docs/lines/codecs.md updated. Not merged.
## Result
1. Sources (Chromium 158.0.8127.88, Firefox FIREFOX_155_0_RELEASE, HTML's seeking steps), quoted with permalinks: a seek flushes the decoder and every decoded frame; the MSE demuxer restarts at the key frame at or before the target; Chromium never elides an MSE seek, even to the same time.
2. Counted headless (software, one synthetic 552 x 420 clip, G 1/8/16, 2 rounds a browser, 1 524 moves each): the decodes up to the target equal k - key + 1 on every move in both engines, forward, back, jump and the same time again alike (the same time twice: 384/384 equal). (G + 1) / 2 a forward step holds: Firefox 1.00, 4.56, 8.62.
3. Not as predicted: the read-ahead. Chromium decodes 5 frames past the target every move (predicted 3-4); Firefox paused decodes none (predicted 10). Why Firefox stops at the target, and where Chromium's pre-target frames leave webkitDecodedFrameCount, are open.
4. Counters: the trace's VideoDecoderStream::Decode events (media category) count with timestamps; webkitDecodedFrameCount rises 4 a move at every G and cannot count a seek; mozDecodedFrames counts exactly. Mutant (G 8 served as G 1): 31/254 pass in both, the check fails as it must.
5. Paper, against the window (0 decodes a step once filled): ultrasound size software 1-12 ms a step; S23 hardware times (256x256, borrowed) 6-112 ms; DBT view 57 ms-2.8 s a step (derived, serial decodes).
6. ELEMENT-STEP-PHONE's log cannot count decodes as built (logcat, decoder name only); the same trace over adb's DevTools socket could (theory, untried, one tool change).
Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites in this container (client/transport/wasm/pkg/transport_wasm_bg.wasm missing); the change is docs and lab only; comment budget ok on the three new files. Fixtures: one synthetic clip, software decode, one 4-core container; nothing speaks for a phone.
For the owner: the browser's player throws away everything on every step and decodes again from the last key frame up to the frame asked, plus (in Chromium) five more it then throws away; our window decodes each frame once and steps from memory. Cheap for small ultrasound frames in software, not on a phone's hardware at G 16 or at a DBT slice's size. Owner decision: none.
## Resume
Done 2026-12-06. Next row: ELEMENT-SEEK-DECODES-REVIEW (another session).
