# Are `currentTime` steps on an AV1 clip in a video element frame-exact, and what do a step, a seek and the loop's wrap cost?

The question element playback (`../../design/us-element.md`) puts first for a reader who steps a paused ultrasound clip frame by
frame. Headless Chromium and Firefox on one cloud container, **software decode only**: nothing here speaks for a phone's
hardware decoder or for a phone's display.

## 1. Protocol (pre-registered 2026-12-06, before any run, by the queue row that runs it)

**Fixture: a synthetic numbered clip**, made by `lab/element/clip.py`: 64 frames of 552 × 420 (the ultrasound clips' width; their
height 421 rounded to even for 4:2:0), 8-bit 4:2:0 with neutral chroma, 32 frames a second (the rate §6 of the design uses). Each
frame carries its number twice across its top, as 8 bits in blocks of 64 × 48 and then their complement; a read counts only when
both rows agree, so a misread is a failed read, never a wrong number. Below them a diagonal pattern moves one step a frame, so
inter prediction has motion to code. Coded by ffmpeg's libaom-av1 with the ingest's lossy settings where the wrapper has them (cpu-used 6, one pass, constant
quality 8, no lag, no alt-ref, no denoise, aq-mode 0), at **G 1, 8 and 16** (one key frame every G frames), muxed as fragmented MP4
(one `moof` + `mdat` a frame, `av01`). Limits: one synthetic clip, not a scan; its bytes and decode times are not an ultrasound
clip's.

**The page** (`lab/element/step.html`) appends the whole clip to a `MediaSource` `SourceBuffer`, as the product's element path
would, then runs:

* **Cell S, steps**, paused, under two targeting rules each open: **T0** sets `currentTime = k/32` (the frame's start, the
  boundary case) and **TM** sets `(k + 0.5)/32` (its middle). For each rule from frame 0: 63 steps forward, 63 back, then 64
  seeks to a fixed pseudo-random sequence (seed 1). Each move records the frame asked, the frame read from the pixels
  (`drawImage` of the video onto a canvas), the time from the assignment to `seeked`, and to the first
  `requestVideoFrameCallback` after it (with its `presentedFrames`); with no callback within 1 s, the read happens after
  `seeked` and one animation frame, and the row says so.
* **Cell L, the loop**: `loop = true`, played from 0 at rate 1 for three loops; each `requestVideoFrameCallback` records the
  frame read from the pixels, `presentedFrames`, `mediaTime` and `expectedDisplayTime`; at the end
  `getVideoPlaybackQuality()`. Derived per loop: the frames never seen, the `presentedFrames` gaps (missed callbacks, not drops:
  the spec says so, design §3), and the **wrap**: the display-time gap from the last frame seen before a wrap to frame 0 after it,
  against one frame period (31.25 ms).

**Order and runs.** Per browser, 6 rounds; each round opens G 1, 8 and 16 in the rows of a Williams square (`lab/order.mjs`), a
fresh page every open; T0 first in even rounds, TM first in odd. So 6 opens a browser and G, 2 × 190 moves an open.

**Verdict, written before the runs.**

* A rule is **frame-exact** in a browser at a G when every move of every open read the frame asked. One wrong frame is a miss,
  reported with its move; a failed read is counted apart and, over 1 % of moves, voids the cell.
* **Cost**: per browser, G and kind of move (forward, back, random), the median and the 90th percentile of the time to the
  callback, with n. A G's cost differs from G 1's only when the medians differ by more than the larger of the two opens-to-opens
  spreads (each open's median, max − min).
* **The wrap** is *seamless* when, in every loop of every open, frame 0 follows frame 63 within 2 periods and no frame of the
  clip goes unseen; else the gap's median and largest are the result.
* **Where the host saturates**: one 4-core container runs one browser at a time; the step times include headless compositing in
  software. They rank G and the browsers on this host only; a phone's times are protocol B's.

**What theory predicts (theory, unmeasured here).** An engine seeks by decoding from the key frame at or before the target, so a
step forward or back costs up to G − 1 extra decodes: the cost should rise with G, most for back steps and random seeks; at
552 × 420 a software AV1 decode is about a millisecond (not measured here), so the rise may hide inside the pipeline's fixed cost.
T0 lands exactly on a frame's start time and should be exact if the container's timestamps are exact multiples of 1/32 s; TM
leaves half a period on either side and should be exact in both engines. The loop's wrap is an internal seek to 0, so a gap
longer than a period at each wrap is expected.

## 2. Results

Owed.
