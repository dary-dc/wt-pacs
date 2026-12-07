state: done
started: 2026-12-07 02:30 UTC
heartbeat: 2026-12-07 02:32 UTC
by: R4dLchwT
outputs: claude/us-element 9d88c0083 (from d6244315a): docs/design/us-element-exact.md §5 (b0ca2f850, 9d88c0083); us-element.md §4's row and docs/lines/codecs.md point at it. Nothing built or run; not merged, no PR.
## Resume
Done 2026-12-07 02:32 UTC. Nothing to resume. Next: EXACT-SWAP-COMPARE-REVIEW (another session).
## Result
1. A decision page for the owner, us-element-exact.md §5: A, C, D (§4) and W, WebCodecs prefer-hardware with our painter for every movement, each in plain words (play, scroll, jump, paused), the rules each needs (E1-E7 and the colour condition, a sentence each), decode work a movement, memory, the code, the phones' hardware route (the iPhone's included), what the phone protocols owe.
2. Decodes a movement (measured, ELEMENT-SEEK-DECODES' counts, headless, software): the player's paused step costs 5.8/1.0 (G 1), 9.3/4.6 (G 8), 13.4/8.6 (G 16) decodes in Chromium/Firefox; W 0 once a frame is in the store. D pays that on every frame of play: on the S23's borrowed hardware decode time, 33-50 ms a frame in Chromium at G 1 against a 31.25 ms period (derived, upper bound, a smaller size's time).
3. Memory (derived): W holds 4.9-6.5 MB for uscine_crc1-3, about 135 MB for usb_cine_long; the player's memory unmeasured (cell M).
4. Code: W is one word (prefer-software to prefer-hardware, av1-webcodecs.js line 85) plus the 4:2:0 form and the R = Y check; A adds the fMP4 path and §3's canvas, handler and seven listeners; C both paths and a switch; D A's player plus our clock.
5. Hardware reach (source): Android Chrome both; iPhone both from the A17 Pro (WebCodecs AV1 with a hardware decoder, Safari 17.5's notes), neither before it.
6. Recommendation (theory and derived, provisional until protocols A and B run): W, keeping Amendment 13 whole with no new rule; A if the phone shows W not exact, over 1 % late, or clearly costlier than the player in CPU or memory.
Nit for the next writer: hardware.md line 633 (claude/hardware-table) still reads that hardware AV1 reaches Safari's video only, against its own §4.3 correction of 12-04.
Fixtures and limits: no run; every count is headless Chromium 158 and Firefox 155, software, one synthetic 552 x 420 clip; phone times borrowed at 256 x 256 from one S23; no phone, no Apple device, no hardware decoder in any count.
For the owner: there are two ways to use the phone's video chip for an ultrasound clip: let the browser's player do everything, or take the chip's decoded frames and paint them ourselves as today. The player cannot be told to skip a frame, so keeping an exact frame on screen with it needs seven extra rules and a cover, and even then a frame you asked exact flashes by as the compressed view during play (A), or we keep two players (C), or we drive the player one frame at a time, which makes it decode up to 13 frames for each one shown and is likely too slow on a phone (D). Painting the chip's frames ourselves (W) keeps everything as today, including the check that the painted picture is right, changes one word of code and reaches the chip on the same phones; it costs one copy of each frame, which the phone test already written measures. Owner decision: W or A for the ultrasound view (recommended W, provisional).
