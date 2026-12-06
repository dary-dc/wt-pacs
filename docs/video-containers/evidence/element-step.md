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

## 2. Results (measured 2026-12-06, the queue row that pre-registered §1)

**Host and fixtures.** One cloud container, 4 cores at 2.10 GHz, headless Chromium 158.0.8127.88 (Playwright's) and
headless Firefox 155.0 (Playwright's build), one browser at a time; software decode and software compositing. The clip of §1 at
G 1, 8 and 16 (663 KB, 153 KB and 98 KB). 6 rounds a browser, 18 opens, 382 moves an open (§1 said 2 × 190; the move to frame 0
that starts each rule makes it 191). Raw rows: [`lab/element/rows/element-step-2026-12-06/`](../../../lab/element/rows/element-step-2026-12-06/);
the tables below are `python3 lab/element/step_summary.py` over them, verbatim.

**Corrected 2026-12-06, after its review** (`ELEMENT-STEP-REVIEW`, no new run): the cost verdict was wrong by §1's own rule for
Firefox's G 16 steps; the script now prints the rule's outcome, the share of callbacks over 22 ms and the missed callbacks, and
every number below comes from it. Deviation (1) read 56 of 64; the rows say 59. Each change is marked *corrected* where it stands.

**Deviations from §1, before the verdict.** (1) The first campaign's random seeks were not random: the page's generator
multiplied past 2^53 and asked frame 0 in 59 of 64 seeks under each rule (*corrected*: it read 56). A mutant found it (below); the generator was fixed and the **whole
campaign re-run**; the first campaign's rows stay in commit `5d271fe8e`. The fixed generator keeps the low 6 bits of a linear congruential
generator modulo 2^31, whose period there is 64: the 64 seeks are a permutation of frames 0 to 63, each asked once, not a
random draw (*corrected*: it read pseudo-random). (2) Firefox's `mediaTime` runs on across loops and
does not name the frame painted (it disagrees with the pixels in about half the callbacks), so cell L names every frame by its
pixels, as §1 says, and splits the loops where that number goes back. (3) Chromium 158's MSE refused the same fragments when
ffmpeg wrote them at encode time (`frag_every_frame`) and took them after a copy remux (`frag_keyframe` with `-frag_duration 1`):
one fragment a frame both ways; not investigated.

**The check was mutated.** Asking every move 1 ms early read the frame before on 188 of 382 moves, in both browsers: every T0
move to a frame other than 0 (TM's half period absorbs the shift). 20 ms late: 190 and 189 of 382 wrong (TM crosses into the
next frame). So T0 tests the boundary itself, and a wrong frame shows.

### Chromium 158.0.8127.88: 18 opens
| G | rule | moves | unread | wrong |
| --- | --- | --- | --- | --- |
| 1 | T0 | 1146 | 0 | 0 |
| 1 | TM | 1146 | 0 | 0 |
| 8 | T0 | 1146 | 0 | 0 |
| 8 | TM | 1146 | 0 | 0 |
| 16 | T0 | 1146 | 0 | 0 |
| 16 | TM | 1146 | 0 | 0 |

| G | move | n | to `seeked`, median / p90 ms | to the callback, median / p90 ms | opens' medians, max − min ms | callbacks over 22 ms |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | forward | 756 | 4.9 / 6.5 | 15.1 / 15.4 | 0.2 | 0.0 % |
| 1 | back | 756 | 4.7 / 6.3 | 15.2 / 15.4 | 0.3 | 0.0 % |
| 1 | random | 768 | 4.8 / 6.6 | 15.1 / 15.5 | 0.3 | 0.3 % |
| 8 | forward | 756 | 7.1 / 10.9 | 15.2 / 15.5 | 0.2 | 0.0 % |
| 8 | back | 756 | 7.0 / 11.0 | 15.2 / 15.4 | 0.1 | 0.3 % |
| 8 | random | 768 | 7.3 / 10.8 | 15.2 / 15.4 | 0.1 | 0.1 % |
| 16 | forward | 756 | 11.4 / 18.5 | 15.2 / 31.5 | 0.2 | 19.6 % |
| 16 | back | 756 | 11.3 / 18.5 | 15.2 / 31.5 | 0.2 | 20.8 % |
| 16 | random | 768 | 11.8 / 18.6 | 15.2 / 31.6 | 0.2 | 18.2 % |

§1's cost rule, unrounded: the callback medians' difference from G 1 against the larger of the two spreads.

| G | move | median − G 1's, ms | larger spread, ms | outcome |
| --- | --- | --- | --- | --- |
| 8 | forward | +0.10 | 0.20 | same |
| 8 | back | -0.00 | 0.30 | same |
| 8 | random | +0.05 | 0.30 | same |
| 16 | forward | +0.10 | 0.20 | same |
| 16 | back | +0.00 | 0.30 | same |
| 16 | random | +0.05 | 0.30 | same |

| G | loops | frames unseen a loop, median (max) | wrap: frame before → after | gap in periods, wrap (median, max) | gap in periods, inside a loop (median, max) | missed callbacks (largest `presentedFrames` step) | pixels ≠ mediaTime's frame | dropped / total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 12 whole | 6.5 (7) | 63→0 ×13, 63→1 ×5 | 1.04, 2.14 | 1.07, 2.20 | 128 (2) | 41/1044 | 1/1654, 1/1658, 1/1661, 1/1670, 1/1684, 1/1690 |
| 8 | 12 whole | 6.0 (7) | 63→0 ×14, 63→1 ×4 | 1.05, 2.13 | 1.07, 2.16 | 125 (2) | 41/1047 | 0/1799, 0/1800, 1/1801, 1/1816, 1/1836, 2/1787 |
| 16 | 12 whole | 7.0 (7) | 63→0 ×11, 63→1 ×7 | 1.05, 2.13 | 1.07, 2.16 | 130 (2) | 38/1042 | 0/1721, 0/1729, 1/1708, 1/1710, 1/1728, 1/1739 |

### Firefox 155.0: 18 opens
| G | rule | moves | unread | wrong |
| --- | --- | --- | --- | --- |
| 1 | T0 | 1146 | 0 | 0 |
| 1 | TM | 1146 | 0 | 0 |
| 8 | T0 | 1146 | 0 | 0 |
| 8 | TM | 1146 | 0 | 0 |
| 16 | T0 | 1146 | 0 | 0 |
| 16 | TM | 1146 | 0 | 0 |

| G | move | n | to `seeked`, median / p90 ms | to the callback, median / p90 ms | opens' medians, max − min ms | callbacks over 22 ms |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | forward | 756 | 7.0 / 8.0 | 14.4 / 15.3 | 0.1 | 0.3 % |
| 1 | back | 756 | 7.0 / 8.0 | 14.4 / 15.4 | 0.4 | 0.3 % |
| 1 | random | 768 | 7.0 / 8.0 | 14.4 / 15.4 | 0.3 | 0.4 % |
| 8 | forward | 756 | 10.0 / 13.0 | 14.4 / 15.6 | 0.2 | 1.7 % |
| 8 | back | 756 | 10.0 / 13.0 | 14.4 / 15.5 | 0.4 | 1.7 % |
| 8 | random | 768 | 10.0 / 14.0 | 14.5 / 15.7 | 0.2 | 2.7 % |
| 16 | forward | 756 | 13.0 / 19.0 | 15.0 / 27.6 | 0.4 | 18.9 % |
| 16 | back | 756 | 13.0 / 20.0 | 15.1 / 27.6 | 0.5 | 20.9 % |
| 16 | random | 768 | 13.0 / 19.0 | 14.9 / 26.1 | 0.6 | 15.9 % |

§1's cost rule, unrounded: the callback medians' difference from G 1 against the larger of the two spreads.

| G | move | median − G 1's, ms | larger spread, ms | outcome |
| --- | --- | --- | --- | --- |
| 8 | forward | +0.08 | 0.22 | same |
| 8 | back | +0.00 | 0.40 | same |
| 8 | random | +0.08 | 0.29 | same |
| 16 | forward | +0.67 | 0.37 | differs |
| 16 | back | +0.70 | 0.51 | differs |
| 16 | random | +0.52 | 0.64 | same |

| G | loops | frames unseen a loop, median (max) | wrap: frame before → after | gap in periods, wrap (median, max) | gap in periods, inside a loop (median, max) | missed callbacks (largest `presentedFrames` step) | pixels ≠ mediaTime's frame | dropped / total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 12 whole | 15.0 (15) | 63→1 ×7, 63→0 ×6, 62→0 ×5 | 0.76, 1.83 | 1.29, 1.98 | 264 (2) | 466/906 | 0/195, 0/196 |
| 8 | 12 whole | 15.0 (15) | 62→0 ×7, 63→0 ×7, 63→1 ×4 | 0.77, 1.83 | 1.29, 1.96 | 264 (2) | 470/906 | 0/195, 0/196 |
| 16 | 12 whole | 15.0 (15) | 63→0 ×9, 62→0 ×7, 63→1 ×2 | 1.29, 1.83 | 1.29, 4.67 | 266 (5) | 466/902 | 0/195, 0/196, 3/195 |

**Verdict, by §1's rules (measured, this host, this clip, software decode).**

* **Frame-exact: yes, both rules, both browsers, every G.** 0 wrong and 0 unread of 6 876 moves a browser. T0 is exact at the
  frame's start time itself, and 1 ms before it is the previous frame (the mutant): the engines do not snap to a near frame.
* **Cost: G 8 never differs from G 1 by the verdict's measure; G 16 differs in Firefox for steps** (*corrected*: it read "no G
  differs from G 1"). The time to the callback is one rendering period (about 15 ms) at every G. By §1's rule, unrounded,
  Firefox's G 16 forward steps' median is 0.67 ms above G 1's against a larger spread of 0.37 ms, and back steps' 0.70 against
  0.51: both *differ*; its G 16 random seeks (+0.52 against 0.64) and every Chromium cell do not. The decode shows more plainly
  elsewhere: the time to `seeked` rises with G, Chromium 4.9 → 7.1 → 11.4 ms (forward steps' medians), Firefox 7 → 10 → 13 ms,
  and at G 16 the 90th percentile of the time to the callback moves to a second period (31.5 ms Chromium, 27.6 ms Firefox): at
  G 16, 18.2–20.8 % of a kind's callbacks come after 22 ms in Chromium and 15.9–20.9 % in Firefox, against at most 0.4 % at G 1
  and 0.3 % (Chromium) and 2.7 % (Firefox) at G 8. Forward steps cost what back steps cost at every G, so neither engine
  continues from the frame shown: every step decodes from the key frame (**derived**: Chromium's rise is about 0.9 ms a frame
  decoded, (11.4 − 4.9) / 7.5 extra decodes on average at G 16).
* **The wrap: not seamless by §1's rule, and not because of the wrap.** Frames go unseen inside every loop, at the same rate
  as at the wrap: Chromium's callbacks miss 6–7 frames a loop, Firefox's 15, and frame 0 is the one missed at 4–7 of 18 wraps
  in Chromium, as any frame can be. The gap across the wrap is no larger than the gaps inside a loop (Chromium: median 1.04–1.05
  periods, largest 2.13–2.14, against 1.07 and 2.16–2.20 inside; Firefox: largest 1.83 at the wrap, 1.96–4.67 inside). The missed
  callbacks §1 promised (*added*, from `presentedFrames`): 125–130 a G over 6 opens in Chromium, never more than one in a row,
  and 264–266 in Firefox, at most four in a row (G 16); they match the unseen frames, so the unseen frames are callbacks the
  page missed, not frames the player skipped. So on this host the loop's wrap costs nothing a callback can see. Dropped frames by the browser's counter: 0 to 3 an open.

**Scope.** Software decode, headless, one synthetic 552 × 420 clip of 64 frames with sharp-edged numbers; a phone's hardware
decoder, its display and a real ultrasound clip are outside it (protocol B on the phone). The unseen frames measure the
headless page's callback cadence (best effort by the spec, design §3), not what a phone's screen shows. Step costs rank G and
the two engines on this host only.

**For the owner, in plain words.** We asked whether the browser's own video player can show exactly the frame a reader steps
to, when the clip is AV1 and paused. It can: in Chromium and Firefox, across 13 752 steps and seeks on a numbered test clip, the
frame on screen was always the one asked, even when the time asked fell exactly on the frame's boundary. A step's cost is
mostly the browser waiting for its next screen refresh (about 15 ms here); the decoding behind it grows with the distance to
the last key frame, because both browsers restart from the key frame on every step, forward too (derived from forward and back costing alike):
with a key frame every 16 frames, about one step in five waits a second refresh, and in Firefox the typical step is measurably
slower too, by about 0.7 ms (*corrected*: it read that the spacing changed nothing typical); with one every 8, almost none. The loop's jump back to the start costs nothing extra that we could see: the
test page misses frames at the same rate everywhere, which is the headless page's sampling, not the player. This is software
decoding on a server, not a phone; the phone's own player is the next measurement.
