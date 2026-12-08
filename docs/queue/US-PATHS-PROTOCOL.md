# US-PATHS-PROTOCOL

state: done
started: 2026-12-08 16:55 UTC
heartbeat: 2026-12-08 17:08 UTC
by: 4224cb021e
outputs: claude/us-element 927772462 (docs/design/us-element.md §7 *Protocol C*, §4's open row; docs/lines/codecs.md). Nothing built, nothing run, no PR (the row names none).

## Result

1. **Theory (a), at the source** (Chromium 158.0.8127.135, quoted with permalinks in §7.2): E keeps 4 decoded frames ready
   (`kMaxVideoFrames = 4`, grown only after an underflow, to 8), picks one per vsync by cadence, and counts a skipped frame as
   dropped; a seek flushes everything decoded and may wait on a 250 ms first-paint timer when the decoder reports a stall. O
   (`client/view/clock.js`) ticks on a worker timer, skips a late frame, and after the first pass paints from the window, decoding nothing.
2. **rVFC is not the screen**: `expectedDisplayTime` is the compositor's choice time plus one vsync (`video_frame_compositor.cc`), the
   same kind of reading as O's paint end on the next vsync; so a cell T reads both arms against `adb shell screenrecord`.
3. **Theory (b)** (§7.3): MSE skips Chrome's 360-line decoder rule and `prefer-hardware` builds only the hardware factory, so E and
   O-hw both reach the S23's decoder if it takes 4:2:0; a seek releases MediaCodec's buffers and flushes it; the pool is 3 images
   under SurfaceControl and the decoder stalls at 2 unreleased; the SourceBuffer holds 150 MiB; `drawImage` of the video costs a
   GPU copy a frame, so no timed cell reads E's pixels.
4. **The window, derived**: at 256 MiB every fixture fits (uscine 4.7–6.2 MiB, ustrus_1 54.6, usb_cine_long 128.8); a long breast
   clip (no fixture; assumed sizes) fits 17.5 s at 800 × 600, 10.7 s at 1024 × 768.
5. **Protocol C** (§7.4): arms E (G 8), O-hw (G 8), O-sw8, O-sw16, one ingest form (Q 8, 8-bit 4:2:0 neutral, full range); one
   definition each for first picture, on time (by loop), steps and jumps, CPU a frame shown and PSS, energy (§24's cell, if the
   probe's spread is 3 % or less); cells P2, S2, T, N; Williams order, each arm twice a round, a fresh browser a run; mutants first;
   predictions and what refutes each written before any row; about 2.5 h of phone. It runs after the element's build.

Fixtures and limits: uscine_crc1–3 (liver, 21–28 frames), ustrus_1 (prostate sweep), usb_cine_long (lossy-sourced, timing only),
the numbered synthetic clip for T; no breast cine, so every verdict is provisional for breast; one phone (S23) and its Chrome.
Not read: viz's SurfaceControl overlay rules; the wiring of `droppedVideoFrames` (one hop assumed); MediaCodec's own buffer count.
Gate: docs only; comment budget and check_links green (0 unresolved).

**For the owner, in plain words.** We want to know which of two ways plays an ultrasound clip better on your phone: the
browser's own video player, or our path, which decodes each frame once, keeps it in memory, and paints it on its own clock.
Reading Chrome's source says why each might win: the player keeps only about four frames ready and throws them all away on every
step, so it decodes again each time you step or replay, while ours, once the clip is in memory, steps and replays without decoding
at all; the player, though, has a cadence logic that may keep motion steadier. Every one of your test clips fits in our memory
budget many times over. The plan measures each thing the same way for both paths (first picture, frames on time, step speed,
CPU, memory, battery if it can be resolved), and adds a screen recording to check both paths' own clocks against what the screen
really showed. Nothing was run; the predictions are written first so the results cannot be bent to them. No decision for you yet.

## Resume
Done. Next: US-PATHS-PROTOCOL-REVIEW (a session other than 4224cb021e).
