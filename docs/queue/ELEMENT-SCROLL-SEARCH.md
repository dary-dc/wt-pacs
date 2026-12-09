state: done
started: 2026-12-09 15:38 UTC
heartbeat: 2026-12-09 15:40 UTC
by: NsTFJ6sr
outputs: this file (research only, no code, no branch)

## Question

Can a `<video>` follow a scroll through a clip's frames without a seek per step? Today's arm (`?play=element-seek`, and every
paused step of `?play=element`) seeks once a step; a seek decodes from the group's key frame: k − key + 1 decodes up to the
target, (G + 1)/2 on average a forward step, plus 5 read-ahead frames a move in Chromium (**measured**, ELEMENT-SEEK-DECODES,
headless, software, one synthetic 552 × 420 clip, G 1/8/16; `claude/us-element:docs/video-containers/evidence/element-step.md` §3).
A paused step costs about one rendering period, 15 ms median to the callback, both browsers (**measured**, ELEMENT-STEP cell S,
headless, software; `claude/us-element:docs/design/us-element-exact.md` §4 D).

## Sources (fetched 2026-12-09 by this session; quoted verbatim)

Specifications (living, as served on 2026-12-09):

* **S1** HTML, media.html `#dom-media-fastseek`: "Seeks to near the given time as fast as possible, trading precision for
  speed. (To seek to a precise time, use the currentTime attribute.)" — and the seek algorithm: "If the approximate-for-speed
  flag is set, adjust the new playback position to a value that will allow for playback to resume promptly. [...] For example,
  the user agent could snap to a nearby key frame, so that it doesn't have to spend time decoding then discarding intermediate
  frames before resuming playback." The spec's compatibility box beside it: "Firefox31+ Safari8+ ChromeNo".
* **S2** HTML, `#direction-of-playback`: "If the element's playbackRate is positive or zero, then the direction of playback is
  forwards. Otherwise, it is backwards." And: "Another quality-of-implementation issue would be playing a video backwards when the
  codec is designed only for forward playback [...] User agents could do a poor job, e.g. only showing key frames; however, better
  implementations would do more work and thus do a better job, e.g. actually decoding parts of the video forwards, storing the
  complete frames, and then playing the frames backwards."
* **S3** HTML, `#dom-media-preservespitch`: "The preservesPitch getter steps are to return true if a pitch-preserving algorithm
  is in effect during playback." (audio only.)
* **S4** HTML, the video element: "When the video element is paused [...] The video element represents the frame of video
  corresponding to the current playback position".
* **S5** Media Source Extensions, the coded frame processing: "If the need random access point flag on track buffer equals true,
  then run the following steps: If the coded frame is not a random access point, then drop the coded frame and jump to the top of
  the loop to start processing the next coded frame." The flag "is initially set to true to indicate that random access point
  coded frame is needed before anything can be added to the track buffer."
* **S6** Media Source Extensions, Seeking: "The media element resets all decoders and initializes each one with data from the
  appropriate initialization segment. The media element feeds coded frames from the active track buffers into the decoders
  starting with the closest random access point before the new playback position."
* **S7** WebCodecs, `VideoDecoder.decode()`: "If [[key chunk required]] is true: If chunk.[[type]] is not key, throw a DataError."
  (set true by `configure` and `flush`).
* **S8** video-rvfc: "a callback can occasionally be fired one v-sync late, relative to when the new video frame was presented";
  `mediaTime`: "The media presentation timestamp (PTS) in seconds of the frame presented".

Engines (Chromium tag 158.0.8127.88, Firefox tag FIREFOX_155_0_RELEASE):

* **C1** Chromium has no `fastSeek`: https://github.com/chromium/chromium/blob/158.0.8127.88/third_party/blink/renderer/core/html/media/html_media_element.idl#L65
  "// FIXME: void fastSeek(double time);". No `seekToNextFrame` in the IDL either (searched, absent).
* **C2** Chromium refuses a negative rate: html_media_element.cc#L340 `return rate == 0.0 || (rate >= HTMLMediaElement::kMinPlaybackRate
  && rate <= HTMLMediaElement::kMaxPlaybackRate);`, html_media_element.h#L128-L129 `kMinPlaybackRate = 0.0625`, `kMaxPlaybackRate =
  16.0`; out of range "throw a NotSupportedError DOMException and don't update the value."
* **C3** Chromium's pause does not seek: https://github.com/chromium/chromium/blob/158.0.8127.88/third_party/blink/renderer/platform/media/web_media_player_impl.cc#L1077-L1081
  `pipeline_controller_->SetPlaybackRate(0.0);` then `paused_time_ = pipeline_controller_->GetMediaTime();`.
* **C4** Chromium never elides an MSE seek: web_media_player_impl.cc#L1167-L1169 "3) For MSE. Because the buffers may have changed
  between seeks, MSE seeks are never elided."
* **F1** Firefox refuses a negative rate: https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/media/mediaelement/HTMLMediaElement.cpp#L7818-L7822 `if (aPlaybackRate < 0) {
  aRv.Throw(NS_ERROR_DOM_NOT_SUPPORTED_ERR);`; positive rates clamped to `1.0 / 16` … `16.0` (#L185-L187).
* **F2** Firefox's `fastSeek` snaps to the previous key frame: HTMLMediaElement.cpp#L3564 `Seek(aTime, SeekTarget::PrevSyncPoint,
  IgnoreErrors());`.
* **F3** Firefox's `seekToNextFrame` exists behind a pref that is off: https://github.com/mozilla-firefox/firefox/blob/FIREFOX_155_0_RELEASE/dom/webidl/HTMLMediaElement.webidl#L194-L195
  `[NewObject, Pref="media.seekToNextFrame.enabled"] Promise<undefined> seekToNextFrame();`, "a Mozilla experimental feature";
  modules/libpref/init/StaticPrefList.yaml: `- name: media.seekToNextFrame.enabled` `value: false`. It does not flush:
  dom/media/MediaDecoderStateMachine.cpp#L2596 "NextFrameSeekingState doesn't reset the decoder unlike AccurateSeekingState", and
  #L2253 `if (aVideo->mTime > mCurrentTime) {` (the next decoded frame after the current time ends the seek).

## Each candidate

| candidate | Chromium | Firefox | frame it lands on | re-decodes from the key frame? | cost against a seek per step |
| --- | --- | --- | --- | --- | --- |
| a. **Play a short run** at `playbackRate` = scroll speed / clip rate, `pause()` on the target | yes, 1/16 to 16 (C2) | yes, clamped 1/16 to 16 (F1) | whatever frame is current when `pause()` runs: the pause does not seek (C3, S4); pausing on time needs a callback that is up to one v-sync late (S8), so it can overshoot by about r × fps / 60 frames (**derived**); an off-target landing costs one settling seek | no, during the run: frames decode in order (**theory**, S6 applies only to seeks) | forward n frames: about n decodes + at most one settling seek's (G + 1)/2, against n × (G + 1)/2 (+ 5n read-ahead in Chromium) (**derived**: at G 16, ~8× fewer); faster than 16 × the clip's rate cannot be followed frame by frame (C2, F1); **forward only** |
| b. **Negative playbackRate** (play backwards) | refused, NotSupportedError (C2) | refused (F1) | — | — | dead: the spec allows it (S2), neither engine does |
| c. **`fastSeek`** | absent (C1, S1's table) | yes (F2) | the key frame at or before the time (F2), not the asked frame | no: lands on a key frame, 1 decode (**derived** from k − key + 1) | dead as a product path (one engine); its idea survives as (d) |
| d. **Key-frame stride while moving**: seek only to key frames during a fast scroll, one exact seek on settle | yes (ordinary seeks) | yes | a key frame during motion (1 in G frames shown); the asked frame on settle | no for the stride seeks (k = key: 1 decode, + 5 read-ahead in Chromium, **measured rule** applied) | a moving step costs 1 decode (+5) instead of (G + 1)/2 (+5); shows only every G-th frame while moving; the settle costs one (G + 1)/2 |
| e. **`seekToNextFrame`** | absent (C1) | behind a pref, off (F3) | the next frame after the current time (F3) | no: "doesn't reset the decoder" (F3) | dead for pages: off by default, one engine, forward only |
| f. **Append only the wanted frames** to a SourceBuffer | MSE yes | MSE yes | — | a lone inter frame is dropped until a random access point arrives (S5); a seek still restarts from the closest random access point (S6) | dead at G > 1. At G 1 every frame is a random access point, which is (g) |
| g. **A G 1 view clip** (every frame a key frame), seek per step unchanged | yes | yes | the asked frame (a seek is exact, ELEMENT-STEP) | trivially: 1 decode a step (Firefox 1.00 **measured** at G 1; Chromium + 5 read-ahead **measured**) | no new code: decodes per step from (G + 1)/2 to 1; costs the view's bytes at G 1 against G 8/16 (**not measured here**; the lossless decision G = 1 is `docs/av1/frame-groups.md`'s, the view's group size is the element's) |
| h. **A second MediaSource per direction**: a reversed copy of the clip (frames in reverse order, coded forward) in a second `<video>`, played forward for a backward scroll | yes (ordinary MSE) | yes | as (a) | no during a run; a direction change costs one seek in the other element, (G + 1)/2 (**derived**) | gives (a) both ways at twice the view's bytes (**derived**) and two decoders alive (a phone's hardware decoder instances, **theory**, unmeasured); E1–E7's rules would cover two elements |
| i. **`preservesPitch`**-like knobs | — | — | — | — | dead: audio only (S3); no engine offers a frame-accurate scrubbing knob for pages (C1, F3 searched) |
| j. **WebCodecs, today's window** (the incumbent, for the comparison) | yes | yes | the asked frame | no: frames decoded once and kept; random access needs a key chunk too (S7) | 0 decodes a step once filled (ELEMENT-SEEK-DECODES ¶5); none of (a)–(h) beats it on decodes; the element's case is hardware decode and power, a separate question (protocol B) |

## Result

1. **No engine lets a `<video>` scroll backwards without a seek per step**: negative rates throw in Chromium 158 and Firefox 155
   (C2, F1), `fastSeek` is Firefox-only and lands on key frames (C1, F2), `seekToNextFrame` is Firefox-only, pref off (F3).
   Sourced.
2. **Forward, a short run at a rate then `pause()` avoids the seek per step** (a): frames decode in order (theory) and the pause
   does not seek (C3); it lands on the frame current at the pause, overshooting by up to about r × fps / 60 frames (derived), so
   an exact landing still costs one settling seek. Rates are 1/16 to 16 in both (C2, F1).
3. **The cheapest change is not an API but the group size** (g): at G 1 the seek per step already costs one decode (measured on
   both engines' counters at G 1, headless); its price is the view's bytes, unmeasured here.
4. **Ranked short list and the measurement that decides each**:
   1. (g) G 1 view: protocol B's cell S on the phone already runs G 1, 8, 16 (`lab/element/phone.sh step`) and decides the step
      cost; the view's bytes at G 1 against G 8/16 on the target ultrasound series (Q 8) decide the price. No new tool.
   2. (a) forward run + pause, backward seek: a scroll-trace cell (forward speeds 8–256 frames/s, decodes counted by the trace's
      `VideoDecoderStream::Decode` events and `mozDecodedFrames` as element-step §3 does, landing frame against target, settling
      seeks), interleaved against seek per step, headless both engines, then the phone. One harness change.
   3. (d) key-frame stride while moving: the same cell; plus the owner's word on whether showing 1 frame in G while moving is
      acceptable.
   4. (h) reversed second element: only if (a) wins forward; decides on twice the bytes and two hardware decoders on the S23.
5. Against today's WebCodecs window (j), every candidate decodes more a step; nothing here moves the element's open question,
   which is hardware decode and power on the phone (protocol B).

Fixtures and limits: sources only, no run; engine behaviour read from source at one tag each (Chromium 158.0.8127.88, Firefox
FIREFOX_155_0_RELEASE), not Safari; costs are the decode counts of ELEMENT-SEEK-DECODES (one synthetic 552 × 420 clip, headless,
software) applied as rules; nothing speaks for a phone's hardware decoder. Raw: the quoted passages and permalinks above.

**For the owner, in plain words.** The browser's video player can't play backwards: both Chrome and Firefox refuse a negative
speed, so every step back is a jump, and a jump makes the player decode again from the last full picture in the clip. Going
forward there is a way around it: let the player actually play, faster or slower to match the scroll, and stop it when the
reader stops; it then decodes each picture once, but it stops on whichever picture happens to be showing, so landing exactly
needs one jump at the end. The two browser shortcuts for fast jumping exist only in Firefox, one of them switched off. The
simplest lever isn't in the player at all: make every picture of the view a full picture (group size 1). Then each jump decodes
just one picture, both ways, with no new code; the price is a larger view, which hasn't been measured. The phone test already
built (cell S) measures the jump's cost at group sizes 1, 8 and 16, so it answers most of this. Our own decoder path still does
the least work per step (none, once the window is full). Owner decision: none now; after cell S, whether the view's group size
drops to 1 for the element.

## Resume
Done 2026-12-09 15:40 UTC. No review row is queued for this research row in its file.
