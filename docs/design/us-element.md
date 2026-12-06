# Ultrasound: element playback beside WebCodecs

The direction for the ultrasound clip's view, and the two phone runs that measure it. Set 2026-12-05 by the product owner:
AV1 for ultrasound only, to reach the phone's hardware decoder, with **element playback** (the browser's `<video>`
decoding and drawing the view, [glossary](../glossary.md)) explored as a viable path, approved although the painted frame
cannot be checked. DBT keeps today's path. Nothing here is built; every line is labelled **source** (quoted, opened
2026-12-06), **measured** (with its fixture), **derived** or **theory**.

## 1. What it is

```text
today        WT envelope ─▶ VideoDecoder prefer-software ─▶ planes (Y exact) ─▶ our paint: full-depth window/level, digest
neighbour    WT envelope ─▶ VideoDecoder prefer-hardware ─▶ RGBA (8-bit 4:2:0 grey: R = G = B = Y) ─▶ our paint
element      WT envelope ─▶ fMP4 fragment ─▶ MSE SourceBuffer ─▶ <video>: demux, decode, colour conversion, compositor
                                                                  └─ the overlay and measurements on a canvas above it
```

Who owns what: on the element path the engine owns the decode, the conversion to RGB, the clock and the drawing; we own
the bytes, the fragmenting, the overlay, and the exact frame on request.
The fragmenting is the client's, from the envelope, with the init segment from the sequence header the metadata carries
(provisional; [`fmp4-wt.md`](../video-containers/evidence/fmp4-wt.md) §4: +86 bytes a frame if the server wrote them, a first
picture under 8 ms later on the LTE form, headless, one clip).

## 2. What each path gives and loses

| | today (`prefer-software`) | neighbour (`prefer-hardware`, 8-bit 4:2:0) | element playback |
| --- | --- | --- | --- |
| decoder | dav1d in the browser | the phone's, if the engine agrees: one Galaxy S23 named `c2.qti.av1.decoder` (**measured**, 256², `docs/decode/hardware.md` §19 on `claude/hardware-table`) | the engine's choice; only the device log proves hardware |
| samples back | planes, exact | `RGBA` after the engine's conversion; exact for full-range grey with neutral chroma at 256² (**measured**, 65 536 of 65 536) | none: "The video element never hands back samples" ([`hardware-decode.md`](../video-containers/hardware-decode.md) §1) |
| a check of what is painted | the digest, every frame | grey only, R = G = B = Y (**derived**); none for colour | none |
| window and level | full depth, ours | 8 bits, ours | an 8-bit filter on converted RGB; 483 grey levels arrived as 187 in Chrome (**measured**, [`guide.md`](../video-containers/guide.md) §8) |
| colour | no view (the ingest refuses colour) | the engine's conversion | the engine's conversion: right for grey only when the range is read right (limited range in both engines; full range in Chromium alone, with a colour description or a full-range `colr` box, which plays the 4:0:0 view form right with no re-encode; corrected 2026-12-06, was "only with a colour description"); 4:2:0 colour marks change visibly on the swap to the exact frame (**measured**, headless, software: [`element-colour-match.md`](../video-containers/evidence/element-colour-match.md)) |
| cine clock | the view worker's | the view worker's | the video element's own |
| a step | one decode from the group's key frame | the same | `currentTime` frame-exact, even on a frame's start; every step, forward too, decodes from the key frame (**derived**: forward and back cost alike); one refresh at G 1 and 8, a second for about 1 in 5 at G 16, where Firefox's typical step is also 0.7 ms slower by the protocol's rule (**measured**, headless Chromium and Firefox, software, a synthetic clip: [`element-step.md`](../video-containers/evidence/element-step.md)) |
| the exact frame on request | replaces the view's frame | the same | replaces the video only while paused, on a frame the page seeked to or settled after a pause or seek it did not start or after its own load (corrected 2026-12-06, the load added), the video kept in the page's box (**theory**; the paused frame named exactly is **measured**, headless: [`us-element-exact.md`](us-element-exact.md) §3) |
| browsers | every Chromium | Chrome on Android with an AV1 decoder | Chrome plays monochrome in software; Firefox's dav1d wrapper skips monochrome; Safari plays AV1 only with a hardware decoder ([`hardware-decode.md`](../video-containers/hardware-decode.md) §4) |

The neighbour reaches the same hardware and keeps our paint and the grey check; it is measured **beside** the video element, not
instead of it. Two risks it carries, both **theory**, both decided by protocol A: the clips are 552 × 421, an odd height
in 4:2:0; and a lossy 4:2:0 stream can predict chroma from luma, so its decoded chroma may leave neutral and R = G = B
fail. The view coded today is 4:0:0, which the S23's hardware refused at flush (**measured**): both other paths need a
4:2:0 form, which the ingest writes for lossless only (`--grey8 420`).

## 3. The standards, at their sources

* MSE byte streams: "audio/mp4 video/mp4 ISO BMFF Byte Stream Format" and "audio/webm video/webm WebM Byte Stream Format"
  (https://www.w3.org/TR/mse-byte-stream-format-registry/). AV1 in MP4 is `av01`/`av1C` ([`iso-bmff.md`](../video-containers/iso-bmff.md)).
* MSE in a worker: the `handle` attribute "Contains a handle useful for attachment of a dedicated worker MediaSource
  object to an HTMLMediaElement via srcObject" (https://w3c.github.io/media-source/), which also adds "ManagedMediaSource,
  ManagedSourceBuffer, and BufferedChangeEvent interfaces supporting power-efficient streaming and active buffered media
  cleanup by the user agent".
* iPhone: "Safari 17.1 now brings the new Managed Media Source API to iPhone" and "support for Managed Media Source is only
  available when an AirPlay source alternative is present, or remote playback is explicitly disabled"
  (https://webkit.org/blog/14735/webkit-features-in-safari-17-1/).
* Seeking: `fastSeek` "Seeks to near the given time as fast as possible, trading precision for speed. (To seek to a precise
  time, use the currentTime attribute.)" (https://html.spec.whatwg.org/multipage/media.html).
* Frame callbacks: drawing "will be synchronized as a best effort", and "we might not get a callback for every frame (as
  measured by a discontinuity in the presentedFrames)" (https://wicg.github.io/video-rvfc/).
* Dropped frames: "The droppedVideoFrames attribute MUST return the total number of frames dropped predecode or dropped
  because the frame missed its display deadline." (https://w3c.github.io/media-playback-quality/).
* Hardware is not reported: "The definition of optimal power draw for encoding or decoding is left to the user agent"
  (https://w3c.github.io/media-capabilities/); `prefer-hardware` "Indicates that the User Agent SHOULD prefer hardware
  acceleration. User Agents may ignore this value for any reason." (https://w3c.github.io/webcodecs/). So the device log is
  the proof, on both paths.
* DICOM: PS3.6 2026e lists no AV1 transfer syntax; its compressed video syntaxes end at "1.2.840.10008.1.2.4.108 HEVC/H.265
  Main 10 Profile / Level 5.1" (JPEG XL and HTJ2K follow, still images and their JPIP referenced forms; the uncompressed
  "1.2.840.10008.1.2.7.1 SMPTE ST 2110-20 Uncompressed Progressive Active Video" and `.7.2`, its interlaced form, after them;
  `.7.3` is PCM audio)
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part06/chapter_A.html). For HEVC PS3.5 §8.2.11 requires
  "Photometric Interpretation (0028,0004) shall be YBR_PARTIAL_420"
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part05/sect_8.2.11.html).
  HEVC and H.264 beside AV1 (**measured**, three sound liver clips, G 8, low delay): 1–6 % and 10–21 % more bytes at
  equal PSNR; their hardware reach, licences and DICOM terms in
  [`hevc-and-h264-beside-av1.md`](../video-containers/evidence/hevc-and-h264-beside-av1.md). The direction stays AV1.
* Decoders agree: "When film_grain_params_present is equal to 0, decoders shall produce output frames that are identical in
  all respects and have the same output order as those produced by the decoding process specified herein." (AV1 §7.2,
  https://aomediacodec.github.io/av1-spec/). The ingest's lossy settings pass `--denoise-noise-level=0`, so no grain
  (**derived** from `ingest.py`'s `lossy_args`): a hardware decoder's planes should equal dav1d's, and only the engine's
  conversion to `RGBA` is in question.
* Display: "PS3.14 does not specify functions for display of color images"
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part14/chapter_1.html); the FDA's display guidance "also does
  not apply to displays in handheld or mobile devices" (https://www.fda.gov/media/95527/download).
* Lossy pictures: the rules quoted in [`rules-for-showing-lossy-pictures.md`](../client/evidence/rules-for-showing-lossy-pictures.md)
  (ACR: only DICOM's algorithms; MQSA binds DBT, nothing found for breast ultrasound).

So no standard forbids the video element for a clip on a phone, and none blesses it: the view stays a labelled preview, the
exact frame the one quality claim.

## 4. Open

| question | what theory predicts | what decides it | evidence so far |
| --- | --- | --- | --- |
| does `prefer-hardware` decode a whole clip, exact, at its rate? | yes for lossless 8-bit 4:2:0 grey; the lossy form at risk (§2) | protocol A | 256² units only, one phone |
| does the video element play an AV1 fMP4 clip in hardware without dropped frames? | 4:2:0 Main in hardware where the phone has an AV1 decoder; monochrome in software (**theory**, Chrome's Android path not read) | protocol B | none |
| which shows the first picture sooner? | WebCodecs: the video element adds an init segment, MSE's buffering and the compositor (**theory**, unmeasured) | protocol B, cell F | none |
| what play shows of a frame asked exact, and which exact rules hold | while paused every rule that carries the exact claim, by seven rules (the fifth keeps the video in the page's box: no Picture-in-Picture, no full screen of its own; the sixth settles every pause, and every seek while paused, the page did not start; the seventh covers the page's own load, which moves the video to its first frame with no pause or seek event); during play the view, with the view's grey read at the right range (**theory**; corrected 2026-12-06 after its review, was "by four rules"; then after its fix's review, was "by five rules"; then after the second fix's review, was "by six rules") | the owner (it changes Amendment 13 for the element); a phone (protocol B) | the callback names the paused frame exactly, wrong while playing (**measured**, headless, software, [`element-step.md`](../video-containers/evidence/element-step.md)); options in [`us-element-exact.md`](us-element-exact.md) |

## 5. Protocol A: WebCodecs `prefer-hardware` on a clip (pre-registered 2026-12-06)

*Amended 2026-12-06, before any run, by its blind review: the paced run's feed and lead, the late count pooled, V judged on
neutral chroma only, the log read per run, the lossy form's command.*

**Fixtures.** `uscine_crc1`–`3` (sound, grey, 552 × 421, 21, 25 and 28 frames, 32 a second), each in two forms: **L**,
lossless 8-bit 4:2:0 with neutral chroma at full range; **V**, Q 8 G 8 in the same form. `usb_cine_long` (515 × 512², lossy-
sourced) as a function check only. One phone, its model and Chrome version in the rows; nothing claimed past it.

**Arms.** `prefer-hardware` and `prefer-software`, a fresh decoder each run, four runs a round in the order A B B A
(two per arm), 8 rounds a clip and form.

**Each frame records** its output `format`, exactness, and the time from `decode()` to its output. L: the R plane against
the source samples. V, which carries no frame digests: the software arm's `I420` U and V planes are read first; a frame
whose chroma is all 128 is *judged*, its hardware R plane against the luma of the same frame decoded by the round's
software arm (R = Y holds only there); any other frame is *chroma not neutral*, recorded with its largest |U − 128| or
|V − 128| and not judged. The software arm's output is the bitstream's (§3, AV1 §7.2), so the dry run counts these frames
before the phone. The first decode is reported apart (a start-up cost: 36–46 ms at 256², **measured**).

**The paced run**, in each run after its exactness pass, on a fresh decoder: the clip three times, frame *i* of the run
(counted across the loops) fed to `decode()` at t0 + *i*/32 s from a timer and **due** at t0 + (*i* + 2)/32 s, a lead of two
periods (62.5 ms); a frame whose output comes after its due time is **late**. The run's first frame is left out (start-up).
Each frame also records how late its feed fired against t0 + *i*/32; a frame fed more than one period late is counted late
and reported apart as *fed late*.

**The device log** (`adb logcat -v epoch`) is kept for each round and read per run: a run owns the lines between its
wall-clock start and end (the page runs on the phone, so `Date.now()` and logcat read one clock). Hardware names are
`c2.qti.*` or the phone's vendor equivalent; software names are `c2.android.*` and `OMX.google.*`; dav1d inside the
renderer logs nothing. A round is *hardware* only if each of its two `prefer-hardware` runs names a hardware decoder and
no software one; a run that names none is *not hardware*.

**Verdict.** *Yes* for a form: every judged frame exact in every hardware round, and at most 1 % late, pooled over the
form's paced frames in hardware rounds (n = 8 rounds × 2 runs × (62 + 74 + 83) = 3 504 if every round is hardware, so at
most 35; the n is reported as run), each clip's count beside it. *Exact but slow*: exact, more late. *Not exact*: any
judged frame off, with the count. V also reports how many frames were judged; with none, its exactness is *unresolved*.
Latency only, as medians with their range and n. Where it saturates: the warm phone (`claude/view-feel:docs/phone-rows/view-feel.md` §5); the battery's
temperature is logged each round and the rounds interleave so heat falls on both arms. `?mutate` must read every frame not
exact before the run counts.

**Commands.** The forms: L by `lab/av1/tools/ingest_coded.py BUILD DATA/uscine_crc1 OUT --grey8 420`; V by
`--lossy 8 8 --exact-series ID --grey8 420` (`--lossy` honours `--grey8 420` since 2026-12-06, `lossy_test.py` in the gate).
The run, from a fresh checkout ([`lab/devices/README.md`](../../lab/devices/README.md) §The clip probe; the coders built and the
clips fetched by the script if absent, the page served over `adb reverse`, the rows, the log and the verdict in `OUT/run`):

```text
lab/devices/hwclip.sh phone uscine_crc1 uscine_crc2 uscine_crc3   the phone over adb: ?mutate first, then 8 rounds a clip and form
lab/devices/hwclip.sh dry [CLIP...]                               headless Chromium, software only: the page, the rows, ?mutate and V's chroma checked
```

## 6. Protocol B: the video element on the phone (pre-registered 2026-12-06)

*Amended 2026-12-06, before any run, by its blind review: cell F's start and end the same for both arms, cell P's runs and
its verdict on the browser's drop counter.*

**Fixtures.** `uscine_crc1`, Q 8 G 8, as a fragmented MP4 (one `moof` + `mdat` a frame, each sample's duration 1/32 s: the
ingest's y4m header says 25 a second, and the video element's clock reads the container), in two forms: **E420**, 8-bit
4:2:0 neutral chroma; **E400**, the product's monochrome. `usb_cine_long` as a function check. The bytes come from the
page's memory, so the network is not measured here.

**Cells.** **P**, playback: 10 opens a form, the page reloaded each open, the whole clip appended, then played three loops
at rate 1. **F**, the first picture: E420 in the video element (E) against WebCodecs `prefer-hardware` (W) on the same
frames, both in the element probe's page. Start, for both: just before the page hands over its first byte, the
`MediaSource`'s creation, `sourceopen` and the init segment inside E's time, the decoder's creation and `configure()`
inside W's. W's paint: its output `VideoFrame` drawn with `drawImage` on a 2D canvas of the clip's size. End, for both: the
first `requestAnimationFrame` callback after the frame is attached (E: its first `requestVideoFrameCallback`, whose
`expectedDisplayTime` and `presentationTime` are kept beside) or drawn (W). The bias (**theory**): both ends fall on the page's
rendering steps, so each arm can read up to one display period late, and the video element's callback is best effort (§3), so E
may read a period later than its frame reached the screen; a difference inside one period is reported as such. Order E, W,
W, E for 10 rounds, the page reloaded each open; the two W opens give the A/A spread.

**Each run records** the device log's decoder lines (attributed by time, as in §5), `getVideoPlaybackQuality()`'s
`droppedVideoFrames` and `totalVideoFrames` when the third loop ends, the three loops' wall time, every `presentedFrames` gap
(its count and the largest), and the battery's temperature.

**Verdict.** *Hardware*: a hardware decoder named in the log while the clip plays. *Without dropped frames*: in at least
9 of 10 opens, `droppedVideoFrames` is 0, `totalVideoFrames` is at least the frames played (3 × 21 = 63), and the three loops
take at most 63/32 s + 0.25 s; an open over that time is a *stall*, counted apart and not as without drops (that the
counters run on across loops is **theory**, checked in the dry run). The
`presentedFrames` gaps are missed callbacks, not drops (§3): described, not judged. First picture: the median paired
difference with its range and n; inside the A/A spread it is a tie.

**Commands.** The fragmenting and the video element's page belong to the element probe, owed by its own work, with this entry
and the device log captured as protocol A does (the sequence from a fresh checkout is owed with the probe; §5 has its own):

```text
lab/element/phone.sh play CLIP        cell P on the phone over adb
lab/element/phone.sh first CLIP       cell F, E W W E for 10 rounds
lab/element/phone.sh dry              headless Chromium, software only
```
