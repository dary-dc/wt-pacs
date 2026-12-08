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

## 3. Does every seek decode again from the key frame, and does any decoded frame survive it? (pre-registered 2026-12-06 21:46 UTC (corrected 2026-12-06, was 21:55: the commit is `2f4dcac6e`), before any run, by the queue row that runs it)

§2 derived it from step times: forward and back cost alike, rising with G. This section reads it at the source and counts it.

**The sources** (*source code*, read at the tags of the browsers run: Chromium `158.0.8127.88`, Firefox `FIREFOX_155_0_RELEASE`;
HTML fetched 2026-12-06). Quoted verbatim.

* HTML, [the seeking algorithm](https://html.spec.whatwg.org/multipage/media.html#dom-media-seek): *"Wait until the user agent has
  established whether or not the media data for the new playback position is available, and, if it is, until it has decoded
  enough data to play back that position."* Only the approximate-for-speed flag (`fastSeek()`, not `currentTime`) allows
  otherwise: *"For example, the user agent could snap to a nearby key frame, so that it doesn't have to spend time decoding then
  discarding intermediate frames before resuming playback."* Nothing in the standard asks an engine to keep decoded frames.
* Chromium, a seek of a MediaSource is never skipped, even to the time shown
  ([`web_media_player_impl.cc` L1158-L1172](https://github.com/chromium/chromium/blob/158.0.8127.88/third_party/blink/renderer/platform/media/web_media_player_impl.cc#L1158-L1172)):
  *"When paused or ended, we know exactly what the current time is and can elide seeks to it. However, there are three cases
  that are not elided: […] 3) For MSE. Because the buffers may have changed between seeks, MSE seeks are never elided."*
* Chromium, the flush drops the decoder's state and every decoded frame
  ([`video_renderer_impl.cc` L130-L138](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.cc#L130-L138)):
  *"`video_decoder_stream_->Reset(`"* … *"To avoid unnecessary work by VDAs, only delete queued frames after resetting
  |video_decoder_stream_|."* … *"`algorithm_->Reset();`"*
* Chromium, the demuxer restarts at the key frame at or before the target
  ([`source_buffer_range.cc` L180-L188](https://github.com/chromium/chromium/blob/158.0.8127.88/media/filters/source_buffer_range.cc#L180-L188)):
  *"`auto result = GetFirstKeyframeAtOrBefore(timestamp);`"* *"`next_buffer_index_ = result->second - keyframe_map_index_base_;`"*
* Chromium, after the target the renderer reads ahead until it holds `min_buffered_frames_`, which a flush resets to
  `initial_buffering_size_`
  ([`video_renderer_impl.h` L350-L351](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.h#L350-L351)):
  *"`"MediaInitialBufferingSizeForHaveEnough", 3, limits::kMaxVideoFrames, 10};`"*, and
  ([`limits.h` L27](https://github.com/chromium/chromium/blob/158.0.8127.88/media/base/limits.h#L27)) *"`inline constexpr int kMaxVideoFrames = 4;`"*.
* Chromium, the counters: every decode is a trace event in the `media` category
  ([`decoder_stream.cc` L57-L59](https://github.com/chromium/chromium/blob/158.0.8127.88/media/filters/decoder_stream.cc#L57-L59),
  *"`return "VideoDecoderStream::Decode";`"*, opened per buffer with the buffer's timestamp,
  [`decoder_status.cc` L70-L80](https://github.com/chromium/chromium/blob/158.0.8127.88/media/base/decoder_status.cc#L70-L80)); the page's
  `webkitDecodedFrameCount` is `video_frames_decoded`
  ([`web_media_player_impl.cc` L1645-L1648](https://github.com/chromium/chromium/blob/158.0.8127.88/third_party/blink/renderer/platform/media/web_media_player_impl.cc#L1645-L1648)),
  counted only when a frame enters the renderer's queue
  ([`video_renderer_impl.cc` L803-L808](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.cc#L803-L808),
  *"`++stats_.video_frames_decoded;`"*), which a frame before the target skips when *"`(min_buffered_frames_ == 1 || cant_read) &&
  is_before_start_time`"* (L648). CDP's `Media` domain carries the player's log events and properties (`kSeek`, the decoder's
  name), none a frame ([`media_log_events.h`](https://github.com/chromium/chromium/blob/158.0.8127.88/media/base/media_log_events.h)).
* Firefox, a seek empties the decoded queue and resets the decoder, then seeks the demuxer
  ([`MediaDecoderStateMachine.cpp` L1914-L1930](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaDecoderStateMachine.cpp#L1914-L1930)):
  *"`mMaster->ResetDecode();`"* *"`DemuxerSeek();`"*, where `ResetDecode` runs *"`VideoQueue().Reset();`"* and
  *"`mReader->ResetDecode(aTracks);`"* (L4302-L4326).
* Firefox, MediaSource's demuxer restarts at the last key frame at or before the target
  ([`TrackBuffersManager.cpp` L2952-L2975](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/mediasource/TrackBuffersManager.cpp#L2952-L2975)):
  *"`if (sample->mKeyframe) {`"* … *"`trackBuffer.mNextGetSampleIndex = Some(lastKeyFrameIndex);`"*; frames ending before the target
  are decoded and discarded ([`MediaDecoderStateMachine.cpp` L2116-L2129](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaDecoderStateMachine.cpp#L2116-L2129)):
  *"If the frame end time is less than the seek target, we won't want to display this frame after the seek, so discard it."*
* Firefox, after the seek a software decoder fills the queue to *"`GetAmpleVideoFrames() * mPlaybackRate + 1`"*
  ([L3576-L3581](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaDecoderStateMachine.cpp#L3576-L3581)),
  `media.video-queue.default-size` *"`value: 10`"* ([`StaticPrefList.yaml` L13291-L13293](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/modules/libpref/init/StaticPrefList.yaml#L13291-L13293)).
* Firefox, the counter: `mozDecodedFrames` adds one for each decoder output
  ([`MediaFormatReader.cpp` L2423-L2434](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaFormatReader.cpp#L2423-L2434)),
  before the state machine discards the frames before the target.

**What the sources predict (theory, written before the run).** Every `currentTime` set, the same time again included, flushes
the decoder and every decoded frame, restarts at the key frame at or before the target and decodes up to the target, then reads
ahead a fixed number A of frames, also discarded by the next seek. For a move to frame k with its key frame at G·⌊k/G⌋:

    decodes(k) = min(k + A, 63) − G·⌊k/G⌋ + 1

The part up to the target is the brief's: (G + 1) / 2 on average for a forward step over a group (k − key + 1 runs 1 to G).
Chromium's A is 3 (four frames held from the target on; one more may wait decoded in the stream, so 3 or 4); Firefox's is 10
(eleven frames queued). So, per move, predicted: G 1, Chromium 4, Firefox 11; G 8 and 16 add (k mod G). No frame survives a seek
in either engine: a back step, a forward step and the same time again cost the same at the same k. A count is **as predicted**
when the median of a kind's (counted − predicted) is 0 and 90 % of its moves are within ±1.

**The count (protocol).** The clips of §1 (G 1, 8 and 16), the page `lab/element/decodes.html`, each move at its frame's middle
((k + 0.5)/32, rule TM of §1), paused. An open: frame 0, 63 forward steps, 63 back steps, then 64 jumps (the permutation of
§2's deviation 1), each followed by the same time set again. After each move the page waits for `seeked`, the frame callback (1 s
at most), then until the counter has not moved for 150 ms. Counted per move: Chromium, the `VideoDecoderStream::Decode` trace
events between two `performance.mark`s (the trace's `media` and `blink.user_timing` categories), each with its buffer's
timestamp, so the frames before, at and after the target are told apart, and `webkitDecodedFrameCount`'s rise; Firefox,
`mozDecodedFrames`' and `mozParsedFrames`' rise. Two rounds a browser, G in a Williams square (`lab/order.mjs`), a fresh page an
open. **Mutant**: the G 8 clip served as G 1; the check "G 1 decodes exactly one frame up to the target on every move" must fail
on it (Chromium, where the trace carries timestamps; Firefox's count must leave G 1's prediction).

**Scope, before the run.** Software decode (dav1d in both), headless, one 4-core container, one synthetic 552 × 420 clip of 64
frames; the counts are the engines' logic, not a phone's: a hardware decoder can change A (Firefox's queue for a hardware decoder
is `media.video-queue.hw-accel-size`, Chromium's platform decoders keep their own output pictures).

### 3.1 Results (measured 2026-12-06, the queue row that pre-registered §3)

**Host and fixtures.** One cloud container, 4 cores at 2.10 GHz, headless Chromium 158.0.8127.88 and Firefox 155.0 (Playwright's
builds), one browser at a time, software decode. The clips of §1 at G 1, 8 and 16 (64 frames, 552 × 420, 8-bit, synthetic).
Two rounds a browser (6 opens, 254 counted moves an open: 63 forward, 63 back, 64 jumps, 64 the same time again), then one
mutant round. Raw rows: [`lab/element/rows/element-decodes-2026-12-06/`](../../../lab/element/rows/element-decodes-2026-12-06/);
the tables are `python3 lab/element/decodes_summary.py` over them, verbatim.

**Chromium 158.0.8127.88: 6 opens** (counted: the trace's decode events; up to the target: the decoded frames at or before it;
read ahead: those after it, over the moves with six frames left after the target)

| G | move | n | counted, mean | predicted, mean | counted − predicted, median | within ±1 | up to the target = k − key + 1 | read ahead, median (min–max) | page counter, median |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | forward | 126 | 5.76 | 3.90 | +2 | 8 % | 126/126 | 5 (5–5) | 4 |
| 1 | back | 126 | 5.84 | 3.95 | +2 | 6 % | 126/126 | 5 (5–5) | 4 |
| 1 | jump | 128 | 5.77 | 3.91 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |
| 1 | again | 128 | 5.77 | 3.91 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |
| 8 | forward | 126 | 9.32 | 7.46 | +2 | 8 % | 126/126 | 5 (5–5) | 4 |
| 8 | back | 126 | 9.29 | 7.40 | +2 | 6 % | 126/126 | 5 (5–5) | 4 |
| 8 | jump | 128 | 9.27 | 7.41 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |
| 8 | again | 128 | 9.27 | 7.41 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |
| 16 | forward | 126 | 13.38 | 11.52 | +2 | 8 % | 126/126 | 5 (5–5) | 4 |
| 16 | back | 126 | 13.22 | 11.33 | +2 | 6 % | 126/126 | 5 (5–5) | 4 |
| 16 | jump | 128 | 13.27 | 11.41 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |
| 16 | again | 128 | 13.27 | 11.41 | +2 | 8 % | 128/128 | 5 (5–5) | 4 |

The same time again against the jump before it: equal on 384 of 384. Mutant (G 8's clip served as G 1): one frame up to the
target on 31 of 254 moves, the check fails as it must (the 31 are the moves to a key frame of G 8).

**Firefox 155.0: 6 opens** (counted: `mozDecodedFrames`' rise; no timestamps, so no split)

| G | move | n | counted, mean | predicted, mean | counted − predicted, median | within ±1 | counted = k − key + 1 | parsed, mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | forward | 126 | 1.00 | 10.13 | -10 | 3 % | 126/126 | 2.95 |
| 1 | back | 126 | 1.00 | 10.29 | -10 | 2 % | 126/126 | 2.98 |
| 1 | jump | 128 | 1.00 | 10.14 | -10 | 3 % | 128/128 | 2.95 |
| 1 | again | 128 | 1.00 | 10.14 | -10 | 3 % | 128/128 | 2.95 |
| 8 | forward | 126 | 4.56 | 13.68 | -10 | 3 % | 126/126 | 6.51 |
| 8 | back | 126 | 4.44 | 13.73 | -10 | 2 % | 126/126 | 6.43 |
| 8 | jump | 128 | 4.50 | 13.64 | -10 | 3 % | 128/128 | 6.45 |
| 8 | again | 128 | 4.50 | 13.64 | -10 | 3 % | 128/128 | 6.45 |
| 16 | forward | 126 | 8.62 | 17.75 | -10 | 3 % | 126/126 | 10.57 |
| 16 | back | 126 | 8.38 | 17.67 | -10 | 2 % | 126/126 | 10.37 |
| 16 | jump | 128 | 8.50 | 17.64 | -10 | 3 % | 128/128 | 10.45 |
| 16 | again | 128 | 8.50 | 17.64 | -10 | 3 % | 128/128 | 10.45 |

The same time again against the jump before it: equal on 384 of 384. Mutant: one frame decoded on 31 of 254 moves at "G 1".

**Verdict, by §3's rule (measured, this host, this clip, software decode).**

* **Every move decodes again from the key frame at or before the target, in both engines, and no decoded frame survives a
  seek**: the decodes up to the target equal k − key + 1 on 1 524 of 1 524 moves in each browser (Chromium by the frames'
  timestamps, Firefox by the count), forward, back, a jump and the same time again alike; the same time set twice decodes as
  much the second time (384 of 384 in each). The brief's (G + 1) / 2 a forward step holds for that part: 1, 4.5 and 8.5
  predicted, 1.00, 4.56 and 8.62 counted in Firefox (forward; 63 steps are not a whole number of groups).
* **The read-ahead is not as predicted, in both engines.** Chromium decodes **5** frames past the target on every move with room
  for them (predicted 3 or 4): median +2 over the prediction, 6–8 % of moves within ±1, so *not as predicted* by §3's rule. Its
  page counter rose by 4 a move at every G: the frames before the target and one past the four never reach
  `video_frames_decoded`, so `webkitDecodedFrameCount` cannot count a seek's decodes (where the earlier frames leave the count is
  not traced to its line: open). Firefox, paused, decodes **none** past the target (predicted 10): the source line quoted in §3
  bounds the queue, it does not start the filling; why a paused seek stops at the target is not traced in the source (open).
* **Scope.** Software decode (dav1d in both), headless, one synthetic clip; the counts are the engines' logic on this path. A
  hardware decoder sits behind the same `DecoderStream` in Chromium (*source code*, so the key-frame restart holds, *theory*),
  but its own pipeline can hold more frames in flight; a phone is not measured here.

**Can ELEMENT-STEP-PHONE's log count decodes on the phone?** Not as built: `phone_step.py` reads `adb logcat` only for the decoder's
name between an open's start and end (`lab/devices/hwclip.py` `decoders()`), and logcat prints no line per decoded frame at its
default levels (*not checked on the phone*). The page counter cannot (above). The trace this section used can, *theory*: it is
Chrome's own `media` category, and Chrome on Android exposes its DevTools endpoint over adb (`chrome_devtools_remote`), so the
same `VideoDecoderStream::Decode` events, with their timestamps, can be read from the phone once the open is driven over the
DevTools protocol instead of an intent. Untried; one tool change.

### 3.2 Against the window, on paper (derived from decode times already measured; labelled)

The window (`docs/lines/client.md`) decodes each frame once, ahead of the reader, and paints a step from memory: **0 decodes a
step** once the frame is in. The element keeps coded bytes only and pays, a move, the decodes up to the target, (G + 1) / 2 on
average, plus the engine's read-ahead (Chromium 5, Firefox 0, both *measured* above). Each decode's time:

| size | decode a frame, source | G 1 a step: Chromium / Firefox | G 16 a step, mean: Chromium / Firefox |
| --- | --- | --- | --- |
| 552 × 420, the ultrasound clip's | ~0.9 ms, headless Chromium software (§2, *derived*) | 6 × 0.9 ≈ 5 ms / 0.9 ms | 13.5 × 0.9 ≈ 12 ms / 8.5 × 0.9 ≈ 8 ms |
| the same, a phone's hardware | 5.5–8.3 ms at 256 × 256, S23 (`docs/design/us-element.md` §6, *measured* there) | 33–50 ms / 6–8 ms | 74–112 ms / 47–71 ms |
| 2560 × 3328, a DBT view's | 36.5 ms (`dbts_c1`) and 111.7 ms (`dbts_b1`) a frame on one decoder, software, without our copy out of the decoder (*derived*, an upper bound: the faster pack is still inside both; corrected 2026-12-06, see below) | 0.22–0.67 s / 37–112 ms | 0.49–1.51 s / 0.31–0.95 s |

Every cell after the first column is *derived*, serial decodes assumed (an upper bound where a decoder pipelines); the phone's
row borrows a smaller size's decode time, so it understates 552 × 420. At the ultrasound clip's size the element's step fits a
display period in software; on the phone's hardware only G 1 in Firefox's pattern does (6–8 ms), and Chromium's read-ahead
costs five decodes a step even at G 1. At a DBT view's size only Firefox at G 1 on the lighter volume stays under a tenth of a
second (37 ms, every frame a key frame); Firefox at G 1 on `dbts_b1` takes 112 ms, and every other cell 0.22 s to 1.51 s a
step: the element ruled out for DBT on cost alone, on top of `us-element.md`'s reasons.

**The DBT row's decode time** (*corrected 2026-12-06*: the row read 57.4 ms and 207 ms a frame, K2's WebCodecs decodes, which
include our copy of each frame out of the decoder, the pack, that the element never makes; its cells read 0.34–1.24 s / 57–207 ms
and 0.78–2.8 s / 0.49–1.76 s, high by 1.6–1.9×). `dbts_b1`: 111.7 ms, its decode with the faster copy out of the
decoder (`preview-vs-preview.md` §13.1 on `claude/preview-vs-preview`: "1 − 111.7 ÷ 207.1 = 0.461 on `dbts_b1`"; *derived* there), an
upper bound because the faster pack is still in it; a software `output` alone at 2560 × 3328 takes 114.8 ms, in agreement
(`docs/decode/hardware.md` §22.4 on `claude/hardware-table`, *measured*, synthetic frames, one container, SwiftShader).
`dbts_c1`: 57.4 × (1 − 0.364) = 36.5 ms, the share §13.1 interpolates for `dbts_a1` and `dbts_c1` (*derived*, not measured on
`dbts_c1`), the same upper bound. The cells: 6 decodes a step at G 1 in Chromium (the target and five read ahead), 1 in Firefox;
8.5 + 5 = 13.5 and 8.5 at G 16 (*derived*, serial).

**For the owner, in plain words.** When a reader steps a paused clip in the browser's own video player, the player throws away
everything it had decoded and starts again from the last key frame, decoding every frame up to the one asked for. We read this in
both browsers' source and then counted it: in 3 048 moves across Chromium and Firefox, the count up to the frame asked was exactly
"distance from the key frame plus one", every time, whether the step went forward, back, jumped, or asked for the very same frame
again. Chromium also decodes five frames beyond the one shown and throws them away at the next step; Firefox, paused, decodes none
beyond it. So with a key frame every 16 frames a step costs about 8 decodes in Firefox and 13 in Chromium. Our own window
decodes each frame once and then shows any step from memory, with no decoding at all. For an ultrasound clip's small frames the
element's extra decodes are cheap in software (a few milliseconds); on a phone's hardware decoder or at a DBT slice's size they
are not: a DBT step costs about a fifth of a second to a second and a half in Chromium (corrected 2026-12-06: this table first
charged the player for our own copy out of the decoder, which it never makes, and read up to 2.8 s). This was software
decoding on a server with a synthetic clip; the phone can be counted the same way with one change to its tool.

## 4. Why five frames past the target, why none in Firefox, and a counter for the phone (2026-12-08, the queue row ELEMENT-READAHEAD)

§3.1 left two things open: Chromium decoded **5** frames past the target on every move (3 or 4 predicted), and Firefox, paused,
decoded **none** (10 predicted). The owner's reading, to verify: this is the player's decode-ahead for playback, and setting
`currentTime` for each step flushes it each time, so stepping by seeks throws away work that playback would have used.

### 4.1 Chromium: the renderer's four frames and the decoder stream's two (*source code*, Chromium `158.0.8127.88`)

* The renderer holds **four** frames from the seek's target on. Its cap's default is `limits::kMaxVideoFrames`
  ([`video_renderer_impl.h` L350-L351](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.h#L350-L351): *"`"MediaInitialBufferingSizeForHaveEnough", 3, limits::kMaxVideoFrames, 10};`"*,
  the arguments being *"`Tuneable(const char* name, T minimum_value, T default_value, T maximum_value);`"*,
  [`tuneable.h` L28](https://github.com/chromium/chromium/blob/158.0.8127.88/media/base/tuneable.h#L28); *"`inline constexpr int kMaxVideoFrames = 4;`"*,
  [`limits.h` L27](https://github.com/chromium/chromium/blob/158.0.8127.88/media/base/limits.h#L27)). §3 read the 3 as the value; it is the minimum. A flush puts the cap back to
  that default (*"Reset preroll capacity so seek time is not penalized."*, [`video_renderer_impl.cc` L141-L146](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.cc#L141-L146)),
  and the renderer stops asking for frames once it holds them (*"`if (HaveReachedBufferingCap(max_buffered_frames_))`"* *"`return;`"*, L823-L824).
* The decoder stream behind it keeps decoding until it holds as many outputs as the decoder takes requests
  ([`decoder_stream.cc` L348-L350](https://github.com/chromium/chromium/blob/158.0.8127.88/media/filters/decoder_stream.cc#L348-L350): *"`int num_decodes = ready_outputs_.size() + unprepared_outputs_.size() +`"*
  *"`pending_decode_requests_;`"* *"`return buffers_left && num_decodes < GetMaxDecodeRequests();`"*), and each read the renderer
  makes starts another (L232-L233: *"`if (state_ == State::kStateNormal && CanDecodeMore()) {`"* *"`ReadFromDemuxerStream();`"*).
* Chromium's software AV1 decoder is dav1d behind the offloading wrapper at every width
  ([`dav1d_video_decoder.h` L113-L117](https://github.com/chromium/chromium/blob/158.0.8127.88/media/filters/dav1d_video_decoder.h#L113-L117): *"`class OffloadingDav1dVideoDecoder : public OffloadingVideoDecoder {`"* …
  *"`: OffloadingVideoDecoder(`"* *"`0,`"*, the minimum width offloaded), which takes **two** requests
  ([`offloading_video_decoder.cc` L191-L198](https://github.com/chromium/chromium/blob/158.0.8127.88/media/filters/offloading_video_decoder.cc#L191-L198): *"The current value of 2 was determined via
  experimental adjustment until a 4K60 VP9 playback dropped zero frames."* *"`return offload_task_runner_ ? 2 : 1;`"*).
* **So, derived after the count**: the target and 3 more in the renderer, 2 more in the stream: **5 past the target**, as
  counted on every move with room (§3.1). §3's prediction of 3 or 4 misread the tuneable and left the stream out.
* **On the phone** (*source code*, *theory* until counted): Android's hardware path is the same stream over
  `MediaCodecVideoDecoder`, which also takes two ([`media_codec_video_decoder.cc` L1486-L1491](https://github.com/chromium/chromium/blob/158.0.8127.88/media/gpu/android/media_codec_video_decoder.cc#L1486-L1491):
  *"We indicate that we're done decoding a frame as soon as we submit it to MediaCodec so the number of parallel decode requests
  just sets the upper limit of the size of our pending decode queue."* *"`return 2;`"*). So the stream's count is again target
  + 5 submitted, but there a decode event is a submission to MediaCodec, which may hold more frames of its own: the trace counts
  what Chromium hands the codec, not what the codec decodes.
* **Where the frames before the target leave the page's counter** (§3.1: `webkitDecodedFrameCount` rose 4 a move at every G): still
  open, and now a contradiction stated. The renderer counts a frame as it queues it
  ([`video_renderer_impl.cc` L808](https://github.com/chromium/chromium/blob/158.0.8127.88/media/renderers/video_renderer_impl.cc#L808), *"`++stats_.video_frames_decoded;`"*) and skips
  a frame before the target uncounted only when *"`(min_buffered_frames_ == 1 || cant_read) && is_before_start_time`"* (L648);
  at the default cap of 4, with the stream able to read, the code as read here would count them and then drop them
  (*"`if (!sink_started_ && frame->timestamp() <= start_timestamp_) {`"* *"`algorithm_->Reset();`"*, L660-L661). The count says
  they are not counted. What decides it: a trace of the renderer's `FrameReady` per frame, not done here.

### 4.2 Firefox: a paused MediaSource element that never played minimizes its preroll (*source code*, `FIREFOX_155_0_RELEASE`)

* A MediaSource element's default preload is metadata ([`HTMLMediaElement.cpp` L3342-L3345](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/mediaelement/HTMLMediaElement.cpp#L3342-L3345):
  *"`if (mMediaSource) {`"* *"`return HTMLMediaElement::PRELOAD_METADATA;`"*), unless it is playing or autoplays
  (L3374: *"`if ((AllowedToPlay() && HasAttr(nsGkAtoms::autoplay)) || !mPaused) {`"* *"`nextAction = HTMLMediaElement::PRELOAD_ENOUGH;`"*).
* That preload becomes the decoder's minimize-preroll (L3477-L3480: *"`MediaDecoderInit decoderInit(`"* …
  *"`mPreloadAction == HTMLMediaElement::PRELOAD_METADATA, mHasSuspendTaint,`"*), which the state machine copies
  ([`MediaDecoderStateMachineBase.cpp` L51](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaDecoderStateMachineBase.cpp#L51): *"`mMinimizePreroll(aDecoder->GetMinimizePreroll()),`"*).
* With it set, the decoding state asks for no frames beyond what the seek decoded
  ([`MediaDecoderStateMachine.cpp` L3151-L3154](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/MediaDecoderStateMachine.cpp#L3151-L3154): *"`if (mMaster->IsVideoDecoding() && !mMaster->mMinimizePreroll &&`"*
  *"`!mMaster->HaveEnoughDecodedVideo()) {`"* *"`EnsureVideoDecodeTaskQueued();`"*), and the first play clears it for good
  (L3824-L3828: *"Once we start playing, we don't want to minimize our prerolling, as we assume the user is likely to want to keep
  playing in future."* *"`mMinimizePreroll = false;`"*).
* Without it, the queue is filled after a seek to *"`GetAmpleVideoFrames() * mPlaybackRate + 1`"* (L3576-L3579), 10 + 1 for a
  software decoder (`media.video-queue.default-size` *"`value: 10`"*, [`StaticPrefList.yaml` L13291-L13294](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/modules/libpref/init/StaticPrefList.yaml#L13291-L13294))
  and 3 + 1 for a hardware one (`media.video-queue.hw-accel-size` *"`value: 3`"*, L13282-L13285).
* **So, derived**: §3's page (`decodes.html`) never plays, so Firefox decoded none past the target. A page that played once, as a
  viewer does, should read ahead **10** past the target on every paused seek with room (software). Checked in §4.4.

### 4.3 The owner's reading, against the sources

**Holds, with one correction.** Every `currentTime` set flushes the decoder and every decoded frame (§3) and then refills the
read-ahead playback wants: in Chromium always (5 past the target: 3 held by the renderer beside the target, 2 in the decoder stream), in Firefox once the element has played (10, §4.2). The next step's flush throws
all of it away, even when the frame asked next is among them. The correction: a paused element that has never played does no
read-ahead in Firefox, so the work thrown away there is the decode from the key frame alone.

**Is there a step that is not a seek?** In no engine run here, at the standard's and the engines' sources:

* HTML: *"On setting, if the media element's readyState is HAVE_NOTHING, then it must set the media element's default playback
  start position to the new value; otherwise, it must set the official playback position to the new value and then seek to the
  new value."* (`currentTime`), and *"The fastSeek(time) method must seek to the time given by time, with the
  approximate-for-speed flag set."* ([the media elements' section](https://html.spec.whatwg.org/multipage/media.html), fetched
  2026-12-08). Both are the seeking algorithm; the standard defines no frame step.
* Chromium: the element's interface moves the position only by `currentTime` and play; `fastSeek` is not built
  ([`html_media_element.idl` L64-L65](https://github.com/chromium/chromium/blob/158.0.8127.88/third_party/blink/renderer/core/html/media/html_media_element.idl#L64-L65): *"`attribute double currentTime;`"*
  *"`// FIXME: void fastSeek(double time);`"*).
* Firefox: `seekToNextFrame()`, off by default ([`StaticPrefList.yaml` L13749-L13752](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/modules/libpref/init/StaticPrefList.yaml#L13749-L13752):
  *"`- name: media.seekToNextFrame.enabled`"* … *"`value: false`"*), and a seek all the same
  ([`HTMLMediaElement.webidl` L171](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/webidl/HTMLMediaElement.webidl#L171): *"The SeekToNextFrame() is a kind of seek
  operation"*); the state machine runs it as an accurate seek (`MediaDecoderStateMachine.cpp` L2435-L2444).
* What is left is play: frames come from the read-ahead without a flush, but a pause lands on whatever the clock reached, not on
  an asked frame (*theory*: no source promises a frame boundary). It is not a step; protocol C (`docs/design/us-element.md` §7.4)
  measures playback as playback.

### 4.4 The check and the phone's counter (pre-registered 2026-12-08 23:00 UTC, before any of these rows, by ELEMENT-READAHEAD)

* **Firefox played once** (`decodes.html?played`: before the moves, play for 0.2 s, then pause, then wait for quiet): **predicted**
  (*source code*, §4.2) up to the target as §3 (k − key + 1, every move) and then 10 more on every move with ten frames left after
  the target, `mozDecodedFrames` counting them (it counts each decoder output, §3). Chromium played once: unchanged, 5 past the
  target (the renderer and stream do not depend on having played). One round each, G 1, 8 and 16, headless, this container.
  **As predicted** when the median read-ahead is 10 (Firefox) and 5 (Chromium) over the moves with room. Firefox carries no
  timestamps, so its read-ahead is counted − (k − key + 1).
* **The phone's counter**: `decodes.mjs --cdp URL` drives a running Chromium over the DevTools protocol instead of launching one:
  on the phone, Chrome's own socket forwarded by adb (`adb forward tcp:9222 localabstract:chrome_devtools_remote`), the page
  served on `PORT` and reversed (`adb reverse tcp:PORT tcp:PORT`). The same page, the same trace categories, the same per-move
  split by timestamps; it opens and closes only its own tab. **Dry run**: a local headless Chromium started with
  `--remote-debugging-port=9222`, 2 rounds, then the mutant (G 8 served as G 1), one round. **Passes** when the count's check
  (up to the target = k − key + 1 on every move) holds on every open, the read-ahead reads as §3.1's on this host, and the
  mutant is caught.

### 4.5 Results (measured 2026-12-08, ELEMENT-READAHEAD)

**Host and fixtures**: one cloud container (4 cores), headless Chromium 158.0.8127.88 and Firefox 155.0 (Playwright's builds),
software decode; the clips of §1 remade by `clip.py` (G 1, 8, 16; 64 frames, 552 × 420, 8-bit, synthetic). Raw rows:
[`lab/element/rows/element-decodes-cdp-dry-2026-12-08/`](../../../lab/element/rows/element-decodes-cdp-dry-2026-12-08/) and
[`lab/element/rows/element-decodes-played-2026-12-08/`](../../../lab/element/rows/element-decodes-played-2026-12-08/), each with
`decodes_summary.py`'s output as `summary.txt`.

* **Played once, as predicted in both engines.** Over the moves with ten frames left after the target (215 a G, one open a G):
  Firefox read ahead **10** on every move at G 1, 8 and 16 (min = max = 10; counted − (k − key + 1)); Chromium **5** on every
  move (min = max = 5, by the frames' timestamps), as unplayed. The same time again decoded as much as the jump before it, 192 of
  192 in each. Firefox's `summary.txt` reads its check as FAIL because that check assumes no read-ahead (§3.1's case); with
  the 10 it is counted = k − key + 1 + 10 on every move with room, which is §4.2's prediction.
* **The phone's counter, dry**: `decodes.mjs --cdp` against a local headless Chromium over its DevTools port, 2 rounds (6
  opens, 1 524 counted moves): the count's check PASS, read ahead 5 (5–5) at every G and kind, the page counter 4, the same
  time again equal on 384 of 384, every number as §3.1's launched run; the mutant (G 8 served as G 1) caught, one frame up to
  the target on 31 of 254 moves. It opened and closed its own tab only; the browser and its blank tab stayed.
* **Two faults found and fixed in the dry run**: node did not exit after a `--cdp` run (the page server waited on the running
  browser's open sockets; now closed at the end), and a run killed mid-way leaves the browser's tracing on, so the next run's
  `Tracing.start` is refused: **after a killed run, restart Chrome on the phone** before counting again.

**Verdict (this host, software decode, a synthetic clip)**: the owner's reading holds. A step by `currentTime` throws away the
read-ahead playback builds: 5 frames in Chromium always (renderer 3 + decoder stream 2, §4.1), 10 in Firefox once the element
has played (its software queue, §4.2), none in a Firefox element that never played. No engine offers a step that is not a seek
(§4.3). Not measured: a phone (the counter is ready, `--cdp`; the hardware path's own frames held by MediaCodec are not counted
by it), a hardware decoder's queue in Firefox (3 + 1 by its pref, *source code*), and where Chromium's frames before the target
leave its page counter (§4.1, open).

**On the phone, the commands** (a cell for a card, not yet on one; ~5 min for 1 round, *derived* from the dry run's ~40 s an open
on 4 cloud cores; the phone's decode not known):

```bash
cd lab/element && python3 clip.py $CLIPS
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8796 tcp:8796
PORT=8796 NODE_PATH=$(npm root -g) node decodes.mjs $CLIPS $ROWS/element-decodes-phone 2 chromium --cdp http://127.0.0.1:9222
PORT=8796 NODE_PATH=$(npm root -g) node decodes.mjs $CLIPS $ROWS/element-decodes-phone 1 chromium --cdp http://127.0.0.1:9222 --mutate
python3 decodes_summary.py $ROWS/element-decodes-phone
adb reverse --remove tcp:8796; adb forward --remove tcp:9222
```
