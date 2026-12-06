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

## 3. Does every seek decode again from the key frame, and does any decoded frame survive it? (pre-registered 2026-12-06 21:55 UTC, before any run, by the queue row that runs it)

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
