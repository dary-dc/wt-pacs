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
| colour | no view (the ingest refuses colour) | the engine's conversion | the engine's conversion: right for grey only when the range is read right (limited range in both engines; full range in Chromium alone, with a colour description or a full-range `colr` box, which plays the 4:0:0 view form right with no re-encode; corrected 2026-12-06, was "only with a colour description"); 4:2:0 colour marks change visibly on the swap to the exact frame (**measured**, headless, software: [`element-colour-match.md`](../video-containers/evidence/element-colour-match.md)); 10-bit limited range plays right in both engines for 3.3 % more bytes, twice the memory a decoded frame and a copy and upload about 4 % of a frame's path slower (decode time not shown; corrected 2026-12-07, was "~13 % more decode time"), but keeps every 8-bit level only through our own read of the planes: Chromium's own drawing shows 232 levels, Firefox 155's 220 (corrected 2026-12-07, element-colour-match.md §6); Firefox 155 loses full range on screen too, fixed for 157 (**source**, not run); phones take the range from their codec (§5) |
| cine clock | the view worker's | the view worker's | the video element's own |
| a step | one decode from the group's key frame | the same | `currentTime` frame-exact, even on a frame's start; every move, forward, back and the same time again, decodes again from the key frame and keeps no decoded frame, plus a read-ahead of 5 in Chromium and none in Firefox paused (**measured**, counted: [`element-step.md`](../video-containers/evidence/element-step.md) §3); one refresh at G 1 and 8, a second for about 1 in 5 at G 16, where Firefox's typical step is also 0.7 ms slower by the protocol's rule (**measured**, headless Chromium and Firefox, software, a synthetic clip: [`element-step.md`](../video-containers/evidence/element-step.md)) |
| the exact frame on request | replaces the view's frame | the same | replaces the video only while paused, on a frame the page seeked to or settled after a pause or seek it did not start or after its own load (corrected 2026-12-06, the load added), the video kept in the page's box (**theory**; the paused frame named exactly is **measured**, headless: [`us-element-exact.md`](us-element-exact.md) §3) |
| browsers | every Chromium | Chrome on Android with an AV1 decoder | Chrome plays monochrome in software; Firefox's dav1d wrapper skips monochrome; Safari plays AV1 only with a hardware decoder ([`hardware-decode.md`](../video-containers/hardware-decode.md) §4) |

The neighbour reaches the same hardware and keeps our paint and the grey check; it is measured **beside** the video element, not
instead of it. Two risks it carries, both **theory**, both decided by protocol A: the clips are 552 × 421, an odd height
in 4:2:0; and a lossy 4:2:0 stream can predict chroma from luma, so its decoded chroma may leave neutral and R = G = B
fail. The view coded today is 4:0:0, which the S23's hardware refused at flush (**measured**): both other paths need a
4:2:0 form, which the ingest writes for lossless and lossy alike when asked (`--grey8 420`; lossy since `087709f04`, corrected 2026-12-07, *was* "for lossless only"); its default is 4:0:0.

**When the browser draws the frame** (added 2026-12-06): a decoded `VideoFrame` handed to the engine to draw, against our
painter (`copyTo` → the planes → `R16UI` or `R8UI` texture → the VOI table, `client/paint/paint-worker.js`). Two uses: the
ultrasound clip (8-bit, element playback approved) and the DBT view (10-bit grey, a preview under window and level; never the
exact form). **Measured** rows are from `lab/element/drawn.mjs` (headless Chromium 158, software decode, SwiftShader; grey ramps
holding every 8- and 10-bit level, full range signalled, lossless AV1, 4:2:0 neutral chroma and 4:0:0, 16 frames each;
[rows](../../lab/element/rows/drawn-2026-12-06/)); nothing here is a phone's, and no hardware frame was drawn.

| | our painter (today) | 2D canvas `drawImage` | WebGL2 `texImage2D` into our shader | WebGPU `importExternalTexture` | the video element |
| --- | --- | --- | --- | --- | --- |
| grey levels kept, 8-bit | 256 of 256, exact | 256 of 256, R = Y on every pixel of 16 frames, 4:2:0 and 4:0:0 (**measured**) | the same into `RGBA8`, `RGBA16F` and `RGBA32F` (**measured**) | 256 of 256, exact, by `textureLoad` and by sampling into `rgba32float` (**measured**, `gpu_depth.html`, 4 frames; SwiftShader imports once ANGLE runs on Vulkan, corrected 2026-12-07, *was* "not measured: SwiftShader refused the import") | the same, read by `drawImage` of the paused video (**measured**, 3 frames a form; what the compositor paints is not read) |
| grey levels kept, 10-bit (the DBT view) | 1 024 of 1 024, exact | **256 of 1 024**, a float16 canvas too; each read within 1 of the 8-bit rounding (1 022 of 1 024 equal to it) (**measured**) | **256 of 1 024** for these software frames, float textures too (**measured**); a *hardware* frame into `RGBA16F` kept all 1 024, none exact, on one phone (**measured**, `hardware.md` §21.1: Chromium's GPU copy; corrected 2026-12-06, was "the engine converts to 8 bits before the upload") | unknown: the planes and the conversion are the implementation's (§3); the only drawn path that could keep more | not measured: the canvas readback is itself 8-bit (the `VideoFrame` rows); corrected 2026-12-06 after its review, was "256 of 1 024 (**measured**)" |
| window and level | full depth, a table lookup | 8 bits on the CPU (`getImageData`) or `ctx.filter` | 8 bits, our shader over the converted RGB | our shader, a second painter (WebGPU, not WebGL2) | a linear filter only (`brightness()` then `contrast()`: any slope with an intercept ≤ 0.5, **derived** from §3's definitions), in sRGB |
| for the DBT view, a narrow window | every source level its own grey | a window *w* source levels wide shows about *w*/4 greys (**derived** from the 256 levels) | the same | unknown | the same |
| a check of what is painted | the digest, every frame | grey: R = Y read back, one readback a check (`getImageData`, which waits for the draw: **theory**) | the same with `readPixels` | grey, through a copy to a buffer | none on screen; `drawImage` of the paused video only |
| overlay, zoom and pan | ours | ours, `drawImage`'s rectangle | ours, unchanged | ours, rewritten in WGSL | a canvas above the video, following the element's box and its CSS transform (**theory**) |
| the swap to the exact frame | replaces the view's frame | ours, in the same canvas | ours, unchanged | ours, a second texture path | §2's rules (`us-element-exact.md`) |
| cine clock, step back | the view worker's; one decode from the key frame | the same | the same | the same | the element's; `currentTime` (above) |
| copies a frame | `copyTo` to JS memory, the pack, the upload (`texSubImage2D`) | none in JS; the engine converts and draws (on the GPU for a GPU frame: **theory**) | none in JS; the engine's upload or GPU copy (**theory**) | none required: "can be implemented without creating a copy" (§3) | none in JS; the compositor |
| what a `VideoFrame` holds | nothing: closed after `copyTo` | nothing, if closed after the draw | the same | the frame stays open while sampled: the texture expires only when it is closed (§3) | the engine's |

Frames held open: 512 outputs of the software decoder held unclosed, no stall, every clip (**measured**, frames of 1024 × 64,
far smaller than a clip's); the stall the standard warns of (§3) is a pool's, so a hardware decoder's limit, **theory** until a
phone holds frames. So any design that keeps a cine as open `VideoFrame`s (WebGPU's external textures need them open) must be
checked on the phone; the 2D canvas and WebGL2 paths close each frame after its draw, as `copyTo` does today.

**Worth a phone arm, ranked** (**theory** for the order; each with what decides it):

1. **WebGL2 `texImage2D` of the `VideoFrame`, ultrasound 8-bit 4:2:0**: keeps our paint, overlay, clock and swap; removes the
   `copyTo`, the pack and the upload from the page's work for a GPU-backed (hardware) frame; for a CPU-backed one the engine's
   conversion and upload run inside the `texImage2D` call, on the calling thread (**theory**, Chromium's upload not read; added
   2026-12-06 after its review), so the call itself is timed. The grey check stays possible. Decided by protocol A's cell C (§5):
   the neighbour drawn this way beside its `copyTo` form, the draw's time and the CPU a frame, late frames, PSS, and R = Y on the
   phone's hardware frames read back in a pass of its own (a readback a frame would stall the GPU inside the timed cine).
2. **The video element**, ultrasound: the fewest copies, no check. Protocol B as written, with CPU and memory columns.
3. **WebGPU's external texture**, first as a probe, not an arm: `drawn.mjs`'s 10-bit ramp on the phone. On the Galaxy S23 a
   hardware 10-bit frame kept 261 levels by WebGPU and 1 024, inexact, by WebGL2 into `RGBA16F` (**measured**, 256²,
   `hardware.md` §19.1, §21.1 on `claude/hardware-table`), so WebGL2's half-float texture, not WebGPU, is the drawn path that
   kept depth there (corrected 2026-12-06, was "more than 256 levels kept would make it the only drawn path fit for the DBT
   view"). The probe is `lab/element/gpu_depth.sh phone` (2026-12-07): a 1 024 × 128 ramp, 10-bit 4:2:0 and 4:0:0 and 8-bit 4:2:0,
   `prefer-hardware` and `prefer-software` each in a fresh browser, read by `textureLoad` and by `textureSampleBaseClampToEdge`
   into `rgba32float`, the frame closed after the read-back, the device log naming the decoder. Headless, software frames:
   **256 of 1 024** levels on both reads, at most 2.01 codes off, monotonic, R = G = B; 8-bit exact (**measured**, Chromium 158,
   SwiftShader, [rows](../../lab/element/rows/gpu-depth-2026-12-07/)). Not run on the phone: it is the S23's hardware frame at
   the ramp's full width that this settles.
4. **The 2D canvas**: nothing over WebGL2 and window and level on the CPU; no arm.

For the DBT view no drawn path measured here keeps its 10 bits exactly, so it stays on `copyTo`; the hardware view for DBT is
recommended discarded for V0 (`hardware.md` §21.4 on `claude/hardware-table`; corrected 2026-12-06, was "unless item 3 shows
otherwise").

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
* Drawing a `VideoFrame`: "NOTE: VideoFrame is a CanvasImageSource. A VideoFrame can be passed to any method accepting a
  CanvasImageSource, including CanvasDrawImage's drawImage()", and "When rendered, for example by CanvasDrawImage drawImage(), a
  VideoFrame MUST be converted to a color space compatible with the rendering target, unless color conversion is explicitly
  disabled." (https://w3c.github.io/webcodecs/ §9.4.8). Frames held: "The underlying media resources are owned by the
  VideoDecoder and failing to release them (or waiting for garbage collection) can cause decoding to stall."; "retaining
  VideoFrame instances until decoding stalls can reveal hardware or driver buffer pool sizes" (the same, the decode note and
  the privacy section).
* WebGL: "When the data source is a DOM element (HTMLImageElement, HTMLCanvasElement, or HTMLVideoElement), or is an ImageBitmap,
  ImageData, or OffscreenCanvas object, commonly each channel's representation is an unsigned integer type of at least 8 bits.
  [...] Therefore, only converting to unsigned integer of at most 8 bits, half float, or float is allowed."
  (https://registry.khronos.org/webgl/specs/latest/2.0/, read from its source in the KhronosGroup/WebGL repository); WebGL 1.0
  adds `VideoFrame` to `TexImageSource`. A float texture is allowed; what precision the engine fills it with is not said.
* WebGPU: "GPUExternalTexture can be implemented without creating a copy of the imported source, but this depends
  implementation-defined factors."; "The underlying representation of an external texture is unobservable (except for precise
  sampling behavior)"; "An external texture created from a VideoFrame expires (is destroyed) when, and only when, the source
  VideoFrame is closed"; "Garbage collection is unpredictable, so this may still stall the video decoder."
  (https://gpuweb.github.io/gpuweb/ §6.4). What it leaves to the engine (read 2026-12-07 from `gpuweb/gpuweb` `main`, `spec/index.bs`
  sha256 `7462a5c93d24`, `wgsl/index.bs` `565dc770f1b0`): the representation "typically may include: Up to three 2D planes of data
  (e.g. RGBA, Y+UV, Y+U+V). [...] Metadata for converting values into the specified output color space (matrices, gammas, 3D LUT)."
  and "The configuration used internally by an implementation may be inconsistent across time, systems, user agents, media
  sources, or even frames within a single video source."; `colorSpace = "srgb"` is "The color space the image contents of source
  will be converted into when reading."; WGSL's `textureLoad(t: texture_external, coords: vec2<C>) -> vec4<f32>`. No precision
  is named for the planes or the conversion, so a float result says nothing of the depth behind it.
* CSS filters: `brightness()` "Applies a linear multiplier to input image"; `contrast()` "Adjusts the contrast of the input. A
  value of 0% will create an image that is completely gray."; "Filter Functions must operate in the sRGB color space."
  (https://www.w3.org/TR/filter-effects-1/).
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
| does the video element play an AV1 fMP4 clip in hardware without dropped frames? | 4:2:0 Main in hardware where the phone has an AV1 decoder; monochrome in software (**theory**, Chrome's Android path not read) | protocol B | headless dry run only, software: 0 dropped in 8 opens, 1 in 4 of a first trial (§6, cells P and M as built) |
| which shows the first picture sooner? | WebCodecs: the video element adds an init segment, MSE's buffering and the compositor (**theory**, unmeasured) | protocol B, cell F | headless dry run only, software: a tie inside one display period, 2 rounds (§6) |
| does drawing the neighbour's `VideoFrame` without `copyTo` save the page's work and memory? | for a hardware frame yes, the conversion moved to the GPU; for a software frame the same work inside `texImage2D` (**theory**) | §5.1's cell C on the phone | headless dry run only, software decode (§5.1) |
| does WebGPU's external texture keep a 10-bit frame's depth on the phone? | unknown: the representation is the engine's (§3) | `lab/element/gpu_depth.sh phone` (§2's item 3) | headless, software frames: WebGPU 256 of 1 024 by `textureLoad` and by sampling, as every other drawn path (**measured**, 2026-12-07; *was* "the import refused on SwiftShader"); on the S23, a hardware frame: WebGPU 261, WebGL2 `RGBA16F` 1 024 inexact (**measured**, 256², `hardware.md` §19.1) |
| which path plays a clip better on the phone, measure by measure: the element (E) or ours (O, software or hardware, G 8 and G 16) | O steps and loops from memory once a clip is held, E decodes every loop and every step; E's cadence steadier, O's first picture sooner in software (**theory**, §7.2, §7.3) | protocol C (§7), after the element's build | none: nothing run |
| what play shows of a frame asked exact, and which exact rules hold | while paused every rule that carries the exact claim, by seven rules (the fifth keeps the video in the page's box: no Picture-in-Picture, no full screen of its own; the sixth settles every pause, and every seek while paused, the page did not start; the seventh covers the page's own load, which moves the video to its first frame with no pause or seek event); during play the view, with the view's grey read at the right range (**theory**; corrected 2026-12-06 after its review, was "by four rules"; then after its fix's review, was "by five rules"; then after the second fix's review, was "by six rules") | the owner (it changes Amendment 13 for the element); a phone (protocol B) | the callback names the paused frame exactly, wrong while playing (**measured**, headless, software, [`element-step.md`](../video-containers/evidence/element-step.md)); options in [`us-element-exact.md`](us-element-exact.md), compared with WebCodecs for every movement in its §5 (2026-12-07: W recommended, A if W fails on the phone; **theory**, provisional); on a phone, §6's cell S, not run |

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

### 5.1 Cell C: the copies, the CPU and the memory a frame (added 2026-12-06, before any run)

*An amendment made before any run of protocol A: what the neighbour costs the page, the CPU and the memory when its frame is drawn,
and whether drawing the `VideoFrame` without `copyTo` saves it.*

**Arms.** The decoder is the neighbour (`prefer-hardware`) in both; the draw differs. **copy**, our painter's path: `copyTo` into a
fresh buffer in the frame's own format (`RGBA` where the engine gives RGB), the luma packed a row at a time (R, every fourth byte, from
RGB), `texSubImage2D` into an `R8` texture. **frame**: the `VideoFrame` handed to `texImage2D` into an `RGBA8` texture, nothing copied
in JavaScript. Both in a worker's `OffscreenCanvas` (WebGL2), the same shader showing the texture's R texel for pixel, each frame
closed after its draw. Order copy, frame, frame, copy; **3 rounds** a clip. **Each run a page in a fresh browser** (amended
2026-12-06, before any phone run, on the review's B1): the host closes every tab and stops Chrome between runs (`am force-stop` on
the phone; a new process and profile headless), so no run starts on memory a run before it left. In one page the renderer's PSS at a
run's start went 118, 160, 452, 575 MiB across the dry run's round (copy, frame, frame, copy: *measured*), so each run's growth
depended on what ran before it and the A B B A order did not balance that. Every row carries `seq`, its place in the cell's order.

**The check pass**, on L, once a clip and draw before the cines: every frame drawn, then read back with `readPixels`, R judged against
the source as §5 judges L. A pass of its own: a readback a frame stalls the GPU, which the cine must not carry.

**The cine**, on V, **90 s**: frame *k* fed at t0 + *k*/32 s from a timer, due two periods later as in §5's paced run, drawn at its
output; no readback. Each frame records: late or not (§5's rule, the first frame left out); the draw's ms on the worker's thread, the
call itself (`copyTo`, the pack and the upload; or `texImage2D`), wall time on that thread, so any wait inside the call is counted
(`copyTo` is asynchronous); the bytes copied in JavaScript (`copyTo`'s buffer and the packed plane; none for frame).

**What the host reads**, per run. **CPU**: each Chrome process's threads, user and system ticks (`/proc/<pid>/task/*/stat`, over `adb
shell` on the phone), from the run's start to its end with its worker still alive, differenced per thread (pid, thread id, start time; amended
2026-12-06 on the review's B2: differencing sums by name lost a live thread's ticks whenever a sibling of its name exited), then
summed by process kind (renderer, GPU, browser; the phone's zygote apart) and thread name, quoted as ms a frame drawn. A thread that
exits inside a run is not counted. No other tab is open: the host closes them all before each run. The decoder's own process (the phone's codec service) is outside Chrome and the same in both
arms, so it is not read. **Memory**, as the frame pack's memory cell read it (`claude/frame-copy:docs/client/evidence/copying-a-frame-out-of-the-decoder.md`
§3.5): the total PSS of Chrome's processes (`dumpsys meminfo <pid>` on the phone, `smaps_rollup` headless), sampled each second, by process kind and in total; its
peak growth over the run's start; and its growth after the worker is gone and a collection is forced in the page (the DevTools
protocol's `HeapProfiler.collectGarbage`, over `adb forward` on the phone). The GPU process is included: frame may move work there.

**Verdict** (by draw, over hardware rounds as §5 names them; the log read per run). *frame is fit*: every judged check frame exact
(R = Y on the phone's hardware frames), at most 1 % of the cine's frames late pooled, and its median PSS peak growth within 64 MiB of
copy's (the frame pack's line). *frame saves the page's work* if the renderer's CPU ms a frame, paired within a round, is lower than
copy's by more than the A/A spread (each round's two runs of one draw); the GPU process's CPU is reported beside it and not netted.
Latency is quoted as the late count and the draw's ms (medians, range, n); CPU and memory are columns of their own.

**Fixtures and time.** `uscine_crc1`–`3`, L and V as §5. 3 rounds × 4 runs × 90 s: about 18 min a clip, 54 min for the three, with
the battery's temperature each round. One phone; nothing claimed past it. Not an arm here: today's software decode drawn (§5's other
runs time it). Not read: the GPU's own time a frame.

**Commands** (`lab/devices/README.md` §The clip probe):

```text
lab/devices/hwclip.sh copies uscine_crc1 uscine_crc2 uscine_crc3   the phone over adb: ?mutate=draw first, then 3 rounds a clip
lab/devices/hwclip.sh dry                                          includes cell C on headless Chromium, software, a 10 s cine
```

**The software arm** (amended 2026-12-07, before any run of cell C or cell M on a phone). Cells C and M put only the neighbour's
frames on the hardware decoder, so hardware against software was compared on time alone (§5). Today's path is a third arm of both:
**software**, `prefer-software` with our painter's `copy` draw, every other step as `copy`'s (the same worker, canvas, shader,
pacing and close). So `copy` against `software` differs by the decoder alone, and `frame` against `software` by the decoder and the
draw.

* **Order.** Each arm twice a round, mirrored, its first arm rotated a round (a Williams row for three): round 1 copy, frame,
  software, software, frame, copy; round 2 frame, software, copy, copy, software, frame; round 3 software, copy, frame, frame,
  copy, software. Each arm's two runs of a round are its A/A spread. The check pass runs each of the three arms once on L.
* **What the host reads, added.** The codec service's processes (the phone's `media.swcodec`, `media.codec` and the vendor's Codec2
  service, matched by name) become a process kind, **codec**, read like Chrome's: CPU per thread and PSS. Between `copy` and
  `frame` it is the same decoder and cancels, as §5.1 said; against `software` it is where the hardware arm's decoding runs, so it
  is counted. Headless there is none. PSS stays Chrome's total, the codec service beside it.
* **The comparisons.** Paired within a round, each arm's two runs averaged, as `frame` against `copy` already was: `copy` against
  `software` and `frame` against `software`, on the renderer's CPU ms a frame drawn and on the **total**, every process kind read
  (renderer, GPU, browser, codec) summed. A difference inside the larger of the two arms' A/A spreads is a tie. The GPU process
  and the codec service are reported apart beside the total.

**What theory predicts** (*theory*, before any run; one frame of 552 × 421, 0.23 MP, at 32 a second; ms of CPU a frame drawn):

| quantity | hardware (`copy`) | software | prediction | refuted if |
| --- | --- | --- | --- | --- |
| renderer | the hops' renderer side and the copy's `RGBA` read-back conversion (`docs/decode/hardware.md` §22.1 steps 0, 2, 10b): 0.3–2 ms, **assumed** | dav1d (§22.2: a under 2 ms, b 10–21 ms/MP, so 2.3–6.9 ms) and a plane copy of 1.5 bytes a pixel, 0.1–0.5 ms: 2.4–7.4 ms | software above copy by 0.4–7 ms | software not above copy by more than the A/A spread |
| GPU process | the decoder's host and the shared image (§22.1 steps 1–3, 8): 0.3–1.5 ms (**assumed**, as §24.2 of that page) | the upload of a CPU plane only: under 0.3 ms | hardware above software | hardware not above software |
| codec service | the codec's driver calls, not traced: 0.1–1 ms (**assumed**) | idle: dav1d runs in the renderer | hardware above software | software above 0.1 ms a frame (then the codec service decodes for it too) |
| total | 0.7–4.5 ms | 2.5–7.7 ms | software above hardware by 0 to 7 ms, about 2.5 at the bands' midpoints; theory gives the sign only weakly | the total's paired difference inside the A/A spread is a tie, not a refutation; hardware above software by more than the spread refutes the prediction |
| renderer, `frame` | the GPU copy (§22.1 10c), no copy in JS | as above | frame below software, by more than copy is | frame not below software |
| PSS peak growth (Chrome's) | the decoder's buffers live in the codec service and in graphics memory, which `dumpsys meminfo`'s PSS may not show (**assumed**) | dav1d's picture pool and threads in the renderer: 5–30 MiB at this size (**assumed**: 15–40 pictures of 0.35 MB and up to 15 threads' stacks) | software above copy by 5–30 MiB, inside §5.1's 64 MiB line | the difference past 64 MiB either way |
| late | the chip's time a frame under a period | dav1d's under a period | at most 1 % late in each arm | either arm over 1 % late |

At 32 a second a ms a frame is 32 ms of CPU a second, so the predicted total difference is 0–224 ms a second. A tie on the total and
software above on the renderer means the hardware decoder moves the work, not removes it, at this size.

**Time** (*derived*): 3 L checks and 18 cines of 90 s a clip, about 30 min a clip with the browser's restarts, 90 min for the three
clips (was 54); cell M 18 opens of 90 s, about 30 min (was 21). The phone card may run cell C on `uscine_crc1` first and the other two
clips in a later sitting; each clip's verdict stands alone.

**Commands**: unchanged (`hwclip.sh copies`, `phone.sh costs`); `software` is in every round.

**Dry runs** 2026-12-07 at the arm's commit (headless Chromium 158, one 4-core container, software decode only: `no-preference`
stands in for the hardware arm, so `copy` and `software` run the **same** decoder there; WebGL on SwiftShader; `uscine_crc1`, 1 round,
10 s cines; *measured*, not the cells' verdicts). `hwclip.sh dry` green on its second attempt, 3 min 54 s; the first stopped before
cell C on one paced frame fed late in protocol A's own software run (1 of 248), the container's timer
([`lab/devices/rows/hwclip-dry-2026-12-07-software/`](../../lab/devices/rows/hwclip-dry-2026-12-07-software/), both logs). Cell C: the
check read 21 of 21 L frames exact on every arm; `?mutate=plane` and `?mutate=draw` 0 of 21 on every arm; no cine frame late (638 an
arm); `copy` and `software` 581 256 bytes a frame in JS, `frame` none; `software` asked `prefer-software`, the others the stand-in.
**The null**: `copy` against `software`, one decoder twice, paired to +0.03 ms a frame on the total against a 0.31 ms A/A spread, a
tie, as it must; on the GPU process alone −0.05 ms read past that one round's 0.03 ms spread, so one round's spread is too narrow to
call a GPU difference under 0.1 ms (the phone runs 3). `frame` against `software`: +2.3 ms a frame on the total (renderer +1.9),
`frame`'s PSS peak 346 MiB against `software`'s 96 and `copy`'s 72, as the fresh-browser dry run of 12-06 found for `frame`.
`lab/element/phone.sh costs-dry` green, 1 min 46 s ([`lab/element/rows/element-costs-dry-2026-12-07-software/`](../../lab/element/rows/element-costs-dry-2026-12-07-software/)):
the idle mutant read lower; every arm showed 320 frames in 10 s, none late; S − W −2.3 ms a frame on the renderer (W's `frame` draw
on a software frame, not a hardware one), S − E +0.9 on the total, E lowest; PSS peak E 20 MiB, S 77, W 344. The readers' claims:
`hwclip_test.py` and `phone_play_test.py` in the gate; 16 mutants of the pairing, the order, the codec service's reading and the
arms' claims killed (`mutants.txt` in the first folder). Not resolved headless: the codec service (none in the container), hardware
frames, and every prediction above; those are the phone's.

**Dry run, a fresh browser a run** 2026-12-06 after the fix (headless Chromium, 4 cores, software decode with `no-preference`
standing in for the hardware arm, WebGL on SwiftShader, `uscine_crc1`, 1 round, 10 s cines; rows in
[`lab/devices/rows/hwclip-dry-2026-12-06-fresh/`](../../lab/devices/rows/hwclip-dry-2026-12-06-fresh/)): `hwclip.sh dry` green. The
check read 21 of 21 L frames exact on both draws; `?mutate=plane` and `?mutate=draw` read 0 of 21 on both; no cine frame late (638
a draw); copy 581 256 bytes a frame in JS, frame none. Each run started on 305–330 MiB of Chrome's PSS, the renderer 79–107 MiB
(*measured*, `copies/rows.jsonl`'s start marks). The reading's claims: `hwclip_test.py`, its mutants in `mutants.txt` there.
**Measured there, not the protocol's verdict** (2 runs a draw, a software frame, no phone; medians, the two runs as the range):
frame cost the worker more, not less (4.3 against 1.1 CPU ms a frame; its call 3.4 ms against copy's whole draw 0.6), as §2
predicts for a CPU-backed frame, and its PSS peak grew 362 MiB (355–370) against copy's 81 (71–92), the renderer 331 of it, 325
still held after the collection. Whether a hardware frame behaves so is the phone's question.

*The first dry run* (the same fixtures, the four cines of a round in one page; rows in
[`lab/devices/rows/hwclip-dry-2026-12-06-copies/`](../../lab/devices/rows/hwclip-dry-2026-12-06-copies/)) read frame's PSS peak growth
as 224 MiB against copy's 26 (the cell's rerun, `copies/`; 149–299 against 26–29 over the whole dry run, `dry.log`). **Corrected**:
in one page a run started on memory the runs before it left (the renderer at 118, 160, 452, 575 MiB across the round), so those
numbers understate both draws' growth; the fresh-browser numbers above replace them. Its CPU split (2.9 against 1.0 ms a frame)
summed ticks by thread name, which drops a live thread's ticks when a sibling of its name exits; it is not quoted.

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

**Cell M, the CPU and the memory** (added 2026-12-06, before any run, beside §5.1): E420 looped in the video element for 90 s
against W drawn as §5.1's frame (the same clip and form, `prefer-hardware`), order E, W, W, E, 3 rounds, a fresh page each open. *Amended 2026-12-07, before any run*: a third arm, **S**, today's path (`prefer-software`, §5.1's copy draw into the same visible canvas), in the order of §5.1's software arm (E, W, S, S, W, E, the first arm rotated a round); the codec service read and the comparisons E − W, S − W and S − E as §5.1 amends them; S's predictions against W are §5.1's software against hardware, and E's against W stand.
Columns and their reading as §5.1's: the CPU ms a frame shown by process kind and thread, the PSS peak growth and after a forced
collection; frames shown are `totalVideoFrames` less `droppedVideoFrames` for E, frames drawn for W. Cell P records the same two
columns per open, without a verdict. The host's readers are `lab/devices/hwclip.py`'s (`Sampler`, built and dry-run with §5.1) and
`lab/devices/collect.mjs`; the page's arm comes with the element probe below.

**Cell S, steps and seeks on the phone** (added 2026-12-06, before any run: ELEMENT-STEP replicated on the phone;
[`element-step.md`](../video-containers/evidence/element-step.md) §1 is the protocol it repeats, and its rules hold unless
said here).

* **Fixture**: `lab/element/clip.py`'s numbered clip, 64 frames of 552 × 420 at 32 a second, each frame's number twice in its
  pixels; 8-bit 4:2:0 with neutral chroma, AV1 Main (`av01.0.04M.08`), the form the S23's hardware decoder took at 256 × 256
  (`docs/decode/hardware.md` §19.1 on `claude/hardware-table`, *measured*; 4:0:0 failed there at flush); fragmented MP4 at
  G 1, 8 and 16. A synthetic clip: its bytes and decode times are not a scan's.
* **The page**: element-step's `step.html`, the same cells S (T0 and TM, each 63 steps forward, 63 back, 64 seeks of the
  seeded sequence) and L (three loops), the frame read from the pixels by `drawImage` onto a canvas. Added for the phone, not
  changing what is measured: the open's wall-clock start and end (`Date.now()`, the phone's clock, which `logcat -v epoch`
  also reads) and the display period, the median `requestAnimationFrame` interval over the second before the first move.
* **Order**: 6 rounds; each opens G 1, 8 and 16 in a Williams row (`lab/scripts/order.py`), T0 first in even rounds. **Each open a
  fresh browser** (tabs closed, Chrome stopped, as §5.1): a deviation from element-step's new page in one browser, so each open's
  log names its own decoder and no open starts on another's state. 18 opens, about 2 × 190 moves each.
* **The planted frame first**: one round on a clip whose frame 37 carries 38's number (`clip.py OUT --plant 37`). Every move asked
  37 must read 38 and every other move its own frame, at each G; otherwise the phone's reading is broken and the cell does not
  count.
* **Each open records** every move (asked, read, time to `seeked`, time to the first frame callback, `presentedFrames`), the
  loop's callbacks and `getVideoPlaybackQuality()`, the decoder names the device log printed between its start and end (§5's
  names and rule), the battery's temperature, the display period and the user agent.

**Verdict, cell S.** *Hardware*: an open whose log names a hardware AV1 decoder and no software one; the verdicts below are read
over hardware opens, and the count of opens of each kind is reported. With none, the cell reports the phone's software path and
says so (Chrome's AV1 in software is dav1d in the renderer, which logs nothing: §5). *Frame-exact* a G and rule: every move of
every hardware open read the frame asked; a failed read is counted apart and, over 1 % of moves, voids the cell. *Cost*: per G
and kind of move, the median and 90th percentile time to the callback with n; G differs from G 1 only beyond the larger
opens-to-opens spread (§1's rule); the share of callbacks over 1.3 display periods (element-step's 22 ms at 60 Hz) beside it.
Latency only. The loop as §1 describes it, not judged.

**What theory predicts** (*theory*, unmeasured on a phone). A hardware decoder seeks as software does, from the key frame at or
before the target, so a step costs up to G − 1 extra decodes and the cost rises with G, forward steps as much as back ones
(element-step's *derived* item 3). At 256 × 256 the S23's hardware took 5.5–8.3 ms a decode after the first (§19.1,
*measured*); if those decodes are serial at this size, a back step at G 16 pays up to 15 of them, about 80–125 ms, several
display periods (*derived*, an upper bound: a pipelined decoder pays less). The frame shown is exact if the engine drops the
decoded frames before the target by their timestamps, as in software.

**Where it saturates**: one phone, warm or not (`claude/view-feel:docs/phone-rows/view-feel.md` §5),
the temperature each round; the step times include the phone's compositor and display. Nothing claimed past that phone, that
Chrome and this clip.

**Cell S's dry run** 2026-12-06 (headless Chromium 158, software decode, one 4-core container, display period 16.7 ms; one
planted round and one round; rows in [`lab/element/rows/element-step-phone-dry-2026-12-06/`](../../lab/element/rows/element-step-phone-dry-2026-12-06/)):
`phone.sh step-dry` green. The planted round read 37 as 38 on every move asked 37 (3 a G and rule, 18 in all) and nothing else
wrong; the round read 0 wrong and 0 unread of 1 146 moves; the log names no decoder, so every open counts as *none named*
(*measured*). The reading's claims: `phone_step_test.py`, its 9 mutants killed (`reader-mutants.txt` there). Not the cell's
verdict: one open a G leaves no opens-to-opens spread, so §1's cost rule is degenerate here; to the callback about 15 ms at every
G, with about 1 in 6 callbacks a second period at G 16 (20–23 of 126–128), as element-step found.

**Cells P, F and M as built** (amended 2026-12-07, before any phone row, by the element probe's build; the rules above hold but
where said here). The page is `lab/element/play.html`, its host and reader `lab/element/phone_play.py`, each open a fresh browser
as §5.1, the device log read per open by §5's names and rule.

* **Fixture.** Both forms made by `lab/element/play_forms.mjs`: ffmpeg's libaom at crf 8, G 8, full range, the settings of
  [`fmp4-wt.md`](../video-containers/evidence/fmp4-wt.md)'s forms, **not the ingest's coder**, so the bytes are not the product's
  (21 frames: E420 512 598 bytes, E400 511 708). Fragmented by `lab/element/fmp4/fmp4.js`; W decodes the same temporal units.
* **P.** The clip appended whole in one `appendBuffer`, played with the `loop` attribute; the three loops end at the frame
  callback after the third wrap (its `mediaTime` falls), timed from `play()`, so the start is inside the 63/32 s + 0.25 s; the
  counters read there. The forms alternate in a round (E420 E400, then E400 E420), 10 rounds. CPU a frame shown is over
  `totalVideoFrames` less `droppedVideoFrames`.
* **F.** Each arm is handed the clip whole (E: one `appendBuffer` of the init segment and every fragment; W: every unit queued to
  `decode()`). E's `requestAnimationFrame`, asked inside its first frame callback, runs in that same rendering step (0.4 ms after the
  callback, *measured* headless); W's runs in the step after its draw; so each end is the first rendering step once its frame can
  be shown, as above intends (*theory* on the phone). The difference a round is E's two opens' mean less W's; the A/A spread the
  largest |W − W| of a round. The display period is each open's median `requestAnimationFrame` interval over the second before it.
* **M.** W draws into the page's visible canvas, handed to its worker (`transferControlToOffscreen`), not into an `OffscreenCanvas`
  of its own as cell C does, so both arms' frames reach the screen. Frames shown: E's total less dropped; W's frames drawn, its late
  count by §5's rule. Paired: the renderer's CPU ms a frame, E − W a round, against the larger of the two arms' A/A spreads.
* **Mutants, each before the cell counts** (F's after, against its run): P, E420 without the fragment of frame 7, the first
  group's last, which no frame references, must read *not without dropped frames*; F, E delayed 100 ms must move E − W by at least
  100 ms less both A/A spreads; M, the clip attached and never played must read less of the renderer's CPU than played, 10 s each.
  The reading's claims: `lab/element/phone_play_test.py` (in the gate), its 12 mutants killed.

**The dry run** 2026-12-07 (`phone.sh dry`, 2 min 13 s; headless Chromium 158, software decode, `no-preference` standing in for W's
hardware, WebGL on SwiftShader, one 4-core container; P 2 rounds, F 2, M 1 of 10 s; rows in
[`lab/element/rows/element-play-dry-2026-12-07/`](../../lab/element/rows/element-play-dry-2026-12-07/)): every claim green. The
counters run on across loops (*measured*: `totalVideoFrames` 64–67 at the third wrap, three loops in 1 987–1 998 ms against the
2 219 ms bound), as the verdict assumed. The drop mutant read 4 dropped of 64; F's delay moved E − W by 100.0 ms. **Not the
cells' verdicts** (software frames, no phone, 2 rounds): a first trial dropped 1 frame in one of 4 headless opens (its rows not
kept), so the container itself drops; F tied inside one period (E 16.8 ms, W 16.5, the A/A 0.1); M's E grew Chrome's PSS by 21 MiB at its peak,
W 344, near what cell C's frame draw grew on software frames (§5.1), the renderer's CPU 4.8 against 5.1 ms a frame.

**Time on the phone** (*derived*, at an assumed 5–8 s a fresh Chrome start): P 21 opens, about 4 min; F 48 opens, about 6 min;
M 2 opens of 10 s and 12 of 90 s, about 21 min.

**Commands** (the clip fetched and its forms made by the script if absent; the device log captured as protocol A does; the lab's
venv first on `PATH`, as the run card says for `fetch_data.py`):

```text
lab/element/phone.sh play             cell P on the phone over adb: the drop mutant, then 10 opens a form
lab/element/phone.sh first            cell F, E W W E for 10 rounds, then 2 rounds with E delayed 100 ms
lab/element/phone.sh costs            cell M: the idle mutant, then E W W E for 3 rounds of 90 s
lab/element/phone.sh dry              play-dry, first-dry and costs-dry: headless Chromium, software only
lab/element/phone.sh step             cell S on the phone over adb: the planted round, then 6 rounds
lab/element/phone.sh step-dry         cell S headless (Chromium, software): the planted round and 1 round
```

## 7. Protocol C: the element against our path, one harness (pre-registered 2026-12-08, nothing run)

*Theory first, then the protocol; written before any row, by a session that built none of the arms. Our path is the incumbent,
the element a candidate (the owner, 2026-12-07). Every line is labelled
**source**, **measured** (with its fixture), **derived** or **theory**. Both arms run in the product behind the switch the
element's build adds, so this section is the harness's specification too; nothing here runs before that build and its review.*

### 7.1 What each path does with a clip

```text
E      fMP4 in a SourceBuffer ─▶ the engine's decoder, a few frames ahead ─▶ the video renderer picks a frame each display interval ─▶ compositor
O      frame i decoded once ─▶ the window (decoded luma, in memory) ─▶ the view worker's tick at t0 + i/32 s paints it ─▶ OffscreenCanvas ─▶ compositor
```

| | E, the element | O, our path |
| --- | --- | --- |
| what is held | the coded clip in the `SourceBuffer`; at most a few decoded frames ahead of the play head (§7.2) | every decoded frame the window holds, for as long as it holds it |
| a loop after the first | decodes every frame again | paints from memory, decodes nothing, while the clip fits the window |
| a paused step, back or forth | a seek: flush, decode from the key frame at or before the target, read ahead (**measured** headless, §2) | a paint of a held frame; a frame not held is decoded from its group's key frame, as the element does |
| the clock | the engine's, from its media time | the view worker's timer (`client/view/clock.js`: each tick paints the frame due at its time, so a late tick skips frames rather than falling behind) |
| what proves a frame was shown | `requestVideoFrameCallback`, best effort (§3) | the paint's own log (`Cine.log`: the tick, the paint's start and end), before the compositor |

**What our window holds** (*derived* from `client/view/controller.js`'s `memoryWindow`, 256 MiB by default, a sample one byte
at 8 bits; whether the store holds exactly those bytes for a 4:2:0 view is cell M's column, not assumed):

| clip | a frame | frames held at 256 MiB | the clip decoded | fits |
| --- | --- | --- | --- | --- |
| `uscine_crc1`–`3` (21, 25, 28 frames, 552 × 421) | 232 392 B | 1 155 (36 s at 32 a second) | 4.7–6.2 MiB | yes, 2–3 % of the window |
| `usb_cine_long` (515 × 512²) | 262 144 B | 1 024 (32 s) | 128.8 MiB | yes, half the window |
| `ustrus_1`, the prostate sweep (280 × 452²) | 204 304 B | 1 313 (41 s) | 54.6 MiB | yes |
| a long breast clip, 800 × 600 (*assumed*: no breast cine exists among the fixtures) | 480 000 B | 559 (17.5 s) | — | only up to 17.5 s |
| the same at 1 024 × 768 (*assumed*) | 786 432 B | 341 (10.7 s) | — | only up to 10.7 s |

So for every fixture O steps and loops from memory once the clip is in, and decodes only on the first pass (*derived*). A clip
longer than the window loops by decoding again: the window keeps the frames nearest the current one, so in a forward loop the
frames behind leave and are wanted again on the next pass, and O then decodes every frame of every loop as E does, plus the
whole groups `wantFrom` asks (*theory*, from `controller.js`'s `wantFrom`; not measured). The window's proposed rule, 128 MiB a
reported GB of `deviceMemory`, 256 MiB to 1 GiB, is not built (`docs/client/evidence/window-size.md` on `claude/window-size-trade` at `fce672693`); at 1 GiB the two assumed clips hold 70 s and
43 s.

### 7.2 Theory before the protocol (a): playback smoothness at its sources

*Sources read 2026-12-08 at Chromium `158.0.8127.135` (the phone's Chrome is 158; permalinks
`https://chromium.googlesource.com/chromium/src/+/refs/tags/158.0.8127.135/<path>#<line>`, written `CR/<path>#<line>`),
WICG/video-rvfc at `f2fc3e60` and whatwg/html at `ef7f351c`. **Source** is what the quoted lines say; what they imply for a
clip is **theory**.*

**E keeps a few frames ahead and picks one each display interval.** The ready queue starts at four frames: *"`inline constexpr
int kMaxVideoFrames = 4;`"* (`CR/media/base/limits.h#26`) and *"`"MediaInitialBufferingSizeForHaveEnough", 3,
limits::kMaxVideoFrames, 10};`"* (`CR/media/renderers/video_renderer_impl.h#349`). It grows only after an underflow: *"`If
we've underflowed, increase the number of frames required to reach BUFFERING_HAVE_ENOUGH upon resume`"*, to *"`2 *
initial_buffering_size_.value()`"* (`CR/media/renderers/video_renderer_impl.cc#465`). Each BeginFrame the compositor asks for
the frame of a window one vsync ahead: *"`base::TimeTicks deadline_min = args.frame_time + vsync_interval;`"*
(`CR/third_party/blink/renderer/platform/graphics/video_frame_submitter.cc#497`), and the algorithm *"`Attempt[s] to find the
best frame by cadence`"*, then *"`by coverage of the deadline`"*, then *"`based on the drift from the deadline`"*
(`CR/media/filters/video_renderer_algorithm.cc#63`). A frame is dropped when *"`any frame unexpectedly has a zero render
count`"*; *"`When using cadence some frames may be expected to be skipped and should not be counted as dropped.`"*
(the same file, `#166`). *Theory*: a 32-a-second clip on a 60 Hz panel is shown 2 vsyncs or 1 (1.875 a frame, *derived*),
on 120 Hz 3 or 4 (3.75); no frame is meant to be skipped, so every skip counts as dropped. E's playback is smooth as long as
the decoder stays four frames, 125 ms, ahead.

**What E reports as shown is the compositor's choice, not the screen.** *"`last_presentation_time_ = tick_clock_->NowTicks();
last_expected_display_time_ = expected_display_time;`"* (`CR/third_party/blink/renderer/platform/media/video_frame_compositor.cc#184`),
the expected time being `deadline_min` (the same file, `#469`); the standard: *"presentationTime :: The time at which the user
agent submitted the frame for composition."*, *"expectedDisplayTime :: The time at which the user agent expects the frame to be
visible."*, and *"a callback can occasionally be fired one v-sync late"* (video-rvfc `index.bs` L50–L59, L93–L97). *Theory*:
E's report is a selection time plus one vsync, the same kind of reading as O's paint end placed on the next vsync; neither sees
a frame the display shows a period later. So both biases are measured in one cell (T) against the screen's own record.

**E's seek throws away everything decoded.** The renderer resets its stream and *"`Reset preroll capacity so seek time is not
penalized`"* (`CR/media/renderers/video_renderer_impl.cc#141`); frames that end before the target are not kept
(`#648`); and when the decoder says it would stall, *"`only paint after 250ms if we haven't gotten anything better`"* (`#690`).
HTML only asks the engine to *"Wait until the user agent has established whether or not the media data for the new playback
position is available, and, if it is, until it has decoded enough data to play back that position."* (whatwg/html `source`
L42000–L42002): `seeked` is not the frame on screen. *Theory*: every E step pays the decode from the key frame (measured
headless, §2) and, on MediaCodec, may meet the 250 ms timer; O pays a paint once the frame is held.

**O's clock and its smoothness** (`client/view/clock.js` on `claude/release-v0`, read 2026-12-08): the product's source is
`timeout`, a `setTimeout` to the next frame's due time in the view worker; each tick paints the frame due at its time, so a late
tick skips a frame and never queues. The paint lands in an `OffscreenCanvas` the compositor shows at its next frame. *Theory*: O
has no cadence estimator; a timer firing near a vsync's edge puts a frame on the vsync before or after, so its frames are held
off the 2-and-1 pattern more often than E's, by at most a vsync; a late frame on O is one skipped, never one shown late in a
queue. Before the clip is held, O's first pass decodes each frame on the tick's path (2.3–6.9 ms software at this size, §5.1,
*theory*); after, it paints from memory and decodes nothing, while E decodes every loop.

### 7.3 Theory before the protocol (b): what a phone changes against the headless cells

* **Which decoder each arm gets.** Chrome tries the GPU process's decoder before dav1d: *"`Prefer an external decoder since
  one will only exist if it is hardware accelerated.`"* (`CR/media/renderers/default_decoder_factory.cc#134`). A height rule
  ranks decoders, *"`constexpr auto kSoftwareDecoderHeightCutoff = 360;`"* (`CR/media/filters/decoder_selector.cc#59`), but
  MSE skips it (*"`bool ChunkDemuxerStream::SupportsConfigChanges() { return true; }`"*, `CR/media/filters/chunk_demuxer.cc#308`),
  and WebCodecs' `prefer-hardware` builds only the hardware factory (`CR/third_party/blink/renderer/modules/webcodecs/decoder_selector.cc#51`).
  Clear AV1 never uses Android's own software codec: *"`Don't allow OS software decoding for bundled software decoders unless
  the content is encrypted.`"* (`CR/media/gpu/android/media_codec_video_decoder.cc#83`). *Theory*: at 552 × 421 and 512 × 512
  E and O-hw both reach `c2.qti.av1.decoder` if it takes the 4:2:0 form, else E falls to dav1d silently; the device log per run
  decides (§5's rule), and no size threshold stands in the way (none found at this tag but the device's own `coded_size_min`).
* **The hardware decoder's start and its flush on a seek.** A seek *"`ReleaseOutputBuffer(kv.second, false)`"* for every
  dequeued buffer, then *"`codec_->Flush()`"* (`CR/media/gpu/android/codec_wrapper.cc#269`). A note in the decoder records,
  from Chromium's author on an unnamed device, *"flush only: 0.04 s"* (`CR/media/gpu/android/media_codec_video_decoder.cc#903`):
  not ours, but a flush is a cost the headless cells never paid. The S23's first decode at 256² was 36–46 ms (*measured*, §5),
  so E's and O-hw's first picture carry it alike; O-sw's does not.
* **The output buffer pool.** MediaCodec decodes into an AImageReader of *"`3`"* images under SurfaceControl, 5 with a
  high-frame-rate feature, else 2 (`CR/gpu/command_buffer/service/image_reader_gl_owner.cc#52`), and the decoder reports a
  stall *"`buffer_count < 2`"* (`CR/media/gpu/android/media_codec_video_decoder.cc#1476`). *Theory*: on the phone E may run
  fewer than four frames ahead, and a step may meet the 250 ms timer (§7.2). O copies each frame out and closes it (cell C's
  `copy`), so it holds none of the pool; an O that kept hardware `VideoFrame`s open would stall it (§2, *theory*).
* **The display period.** The S23's panel runs up to 120 Hz and Chrome follows the system's rate; the open's median
  `requestAnimationFrame` interval is recorded (cell S's rule), not assumed. At 120 Hz a 32-a-second frame is held 3 or 4
  vsyncs, so a vsync's error is a smaller share of the frame's time than at 60 Hz (*derived*).
* **Heat.** A warm S23 slowed every cell of the view-feel round (`claude/view-feel:docs/phone-rows/view-feel.md` §5); the
  temperature is read each run and the arms interleave, so heat falls on each.
* **Android's media buffer limits.** A non-low-end phone's `SourceBuffer` holds *"`150MB`"* of video
  (`CR/media/base/demuxer_memory_limit.h#45`; 80 MiB in partial low-end mode, `CR/media/base/demuxer_memory_limit_android.cc#15`):
  every fixture fits (*derived*: the largest, `usb_cine_long`, is 129 MiB even decoded, and its coded bytes are fewer).
* **Does reading E's pixels move it off its path?** `drawImage` of a `<video>` takes the compositor's current frame and, for a
  GPU-backed frame, *"`Copy into the shared image backing of the cached copy.`"* (`CR/media/gfx/paint_canvas_video_renderer.cc#1727`);
  pixels come back to the CPU only for a software canvas or `getImageData`. No code was found that changes overlay promotion
  because of a read (the overlay rules of viz's SurfaceControl path were not read). *Theory*: a read costs a GPU copy a frame
  and a sync point, so a cell that reads E's pixels times a different E. Hence: no timed cell here reads E's pixels; E's frames
  are identified by `mediaTime` in P2 and S2, and by the screen's record in T. Cell S (§6) does read them, and its times carry
  that cost.

### 7.4 The protocol

**Arms** (the element's build switch picks the path; one page, one harness, one reader):

| arm | path | form (the ingest's coder, `lab/av1/tools/ingest_coded.py`) |
| --- | --- | --- |
| **E** | the element, MSE, the client's fragmenting | Q 8 G 8, 8-bit 4:2:0 neutral chroma, full range with its `colr` box (`--lossy 8 8 --grey8 420`) |
| **O-hw** | our path, `prefer-hardware`, the window, our painter | the same bytes as E |
| **O-sw8** | our path, `prefer-software` (today's) | the same bytes as E |
| **O-sw16** | our path, `prefer-software` | Q 8 G 16, the same form (`--lossy 8 16 --grey8 420`) |

One form for every arm, so the path and the decoder differ alone; the S23's hardware refused 4:0:0 at flush (§2), so 4:2:0 it
is. Today's product codes the view 4:0:0 for O-sw; that form is not an arm here (cell C's `software` arm already timed its
decoder against the neighbour's). E at G 16 is not an arm: the quantizer-and-group study (`lab/av1/qg-modality/` on `claude/qg-modality` at `8c6821be6`) put 34–57 % of its
steps a period late.

**Fixtures.** `uscine_crc1`–`3` (21, 25, 28 frames of 552 × 421, sound), `ustrus_1` (the prostate sweep, 280 × 452², sound),
`usb_cine_long` (515 × 512², lossy-sourced: timing only, no quality claim); for cell T alone, `lab/element/clip.py`'s numbered
clip (64 × 552 × 420, its number in its pixels; synthetic). No breast cine exists here, so every verdict is provisional for
breast (as the quantizer-and-group study's). The bytes come from the page's memory: no network is measured.

**One definition of each measure, every arm.** The display period *P* is each open's median `requestAnimationFrame` interval
over the second before its first measure (cell S's rule).

1. **First picture.** Start: just before the page hands the switch its first byte (E's `MediaSource`, `sourceopen` and init
   segment inside; O's decoder creation and `configure()` inside). End: the page's first `requestAnimationFrame` callback once
   frame 0 is attached (E: asked inside its first video frame callback) or painted (O: asked when the page hears the view's
   `shown` for frame 0). Cell F's definition, with O's paint in place of W's `drawImage`. *Bias (theory)*: each end falls on a
   rendering step, so either reads up to one *P* late; O's `shown` crosses one `postMessage` from the view worker, so O can
   read one *P* later than it painted. A difference inside one *P* is reported as such.
2. **Playback on time.** Frame *i*'s **presentation** is the display time the arm reports for it: E, the `expectedDisplayTime` of
   the video frame callback whose `mediaTime` is frame *i*'s; O, the first vsync at or after its paint's end (`Cine.log`'s `end`,
   placed on the page's `requestAnimationFrame` grid recorded through the run). Due: *d<sub>i</sub>* = *t*<sub>0</sub> + *i* / 32 s,
   *t*<sub>0</sub> the arm's own presentation of the loop's frame 0, which is left out. **On time**: presented by *d<sub>i</sub>* + *P*.
   **Not shown**: O, a frame its clock skipped (absent from `Cine.log`); E, a frame counted in `droppedVideoFrames` over the loop.
   **Unreported**: E, a frame neither dropped nor called back (a `presentedFrames` gap, §3's best effort), counted apart and not
   late. *Biases (theory, §7.2)*: E's time is the compositor's choice plus one vsync, not the screen; O's assumes the commit
   reaches the next vsync, so a GPU that holds it a period longer is not seen. Cell T measures both biases against the screen.
   Each loop is reported apart: **loop 1** (O decodes each frame as it first paints it) and **loops 2–3** (O paints from the
   window; E decodes again).
3. **A paused step and a jump.** With the clip in (E: every fragment appended, `buffered` covering it; O: `progress` reports
   every frame held), paused: 1 forward, 1 back, and the seeded jumps of cell S's sequence (`lab/element/step.html`), counts
   capped by the clip (`uscine_crc3`: 27 forward, 27 back, 32 jumps; `usb_cine_long`: 63, 63, 64). Start: the page's call
   (E: `currentTime` set to the frame's start; O: the view's show of that frame). End: as measure 1. Per kind of move: median,
   90th percentile, n, and the share over 1.3 *P* (element-step's rule).
4. **CPU and memory.** §5.1's readers, unchanged: each thread's ticks by process kind (renderer, GPU, browser, codec service)
   over each fixture's span, as ms a frame **shown** (E: `totalVideoFrames` − `droppedVideoFrames`; O: `Cine.log`'s paints);
   Chrome's total PSS each second, its peak growth over the run's start and after a forced collection. The codec service beside.
   *Spans (added 2026-12-08 by the protocol's review, before any row):* each fixture's ticks and frames shown are read over two
   spans, its loop 1 and its loops 2–3 (for `usb_cine_long`, loop 2), so the table's per-loop predictions are each read on their
   own span; each fixture's PSS growth is taken over that fixture's own baseline, the PSS at its fresh view's open after a forced
   collection, not over the run's start.
5. **Energy**, by §24.4's cell (`docs/decode/hardware.md` on `claude/hardware-table`), only if its probe finds the phone's
   block-to-block spread at or under 3 %: three-minute blocks of one arm looping `ustrus_1`, cable out, adb over Wi-Fi, the
   screen's brightness fixed and stated; pairs E against O-hw and E against O-sw8. Under about 100 mW it reads *undecided* or
   *tie* (§24.3), which bounds the difference without measuring it.

**Cells and order.** Each arm twice a round, mirrored (a Williams row for four, `lab/scripts/order.py`, rotated each round),
each run a fresh browser (§5.1), the device log streamed and read per run (§5's names and rule), the battery's temperature each run.
An arm's two runs in a round are its A/A spread.

* **P2, playback, CPU and memory** (measures 1, 2, 4): one run plays `uscine_crc1`, `-2`, `-3` and `ustrus_1` for three loops
  each and `usb_cine_long` for two, one fixture after another, each from a fresh view; 3 rounds (24 runs).
  *One start and one loop for every arm (added 2026-12-08 by the protocol's review, before any row):* every byte of the fixture
  is handed to the arm at measure 1's start; play is called at measure 1's end, so loop 1 begins with each arm's own decode-ahead
  (E's few frames, O's fill of the window) at that moment and with nothing else; E loops by its `loop` attribute (a seek to 0 at
  each end, its cost in that boundary), O by its clock's wrap; each loop's frame 0 is left out as measure 2 says.
* **S2, steps** (measure 3): `uscine_crc3` and `usb_cine_long`, held, paused; 3 rounds (24 runs).
* **T, the screen's own record** (the biases of measure 2 and 3): the numbered clip on every arm, 2 loops and 20 seeded jumps,
  while `adb shell screenrecord` records the screen; each recorded frame's number read from its pixels, its time from the
  recording's timestamps. One round, 8 runs; the recorder's own load is on every arm alike and T times nothing else. Each arm's
  reported presentation against the screen's: the median and range of the difference. Frame-exact on screen: every move shows
  the frame asked (E's exactness, read without `drawImage`, §7.3).
* **N, energy** (measure 5): 6 interleaved rounds a pair as §24.4 registers.

**Mutants, each before its cell counts.** P2: O with a 40 ms busy wait in every fourth paint must read late frames on O; E
without the fragment of frame 7 (cell P's) must read a frame not shown. S2: O with the window set to 2 frames must read its
steps slower than held (the reading of "from memory" proved). T: one arm's frame 37 carrying 38's number must read 38 on screen.

**What theory predicts** (*theory*, before any row; the sources in §7.2 and §7.3). One phone at the display period it runs:

| measure | prediction | refuted if |
| --- | --- | --- |
| first picture | O-sw8 first; E and O-hw within one *P* of each other (both start the hardware decoder, 36–46 ms at 256², §5); E after O-sw by MSE's set-up and its selection one vsync ahead, up to two *P* | E ahead of O-sw8 beyond the A/A spread, or E and O-hw apart by more than two *P* |
| on time, loops 2–3 | O-hw, O-sw8 and O-sw16 at least 99 % on time on every fixture (paints from memory, about a ms a frame); E at least 99 % in hardware (four frames ready, 125 ms, against a decode of a few ms; §7.2) | any arm under 99 % pooled over the cell |
| on time, loop 1 | O-sw8, O-sw16 and O-hw at least 99 % (a decode of 2.3–6.9 ms software, §5.1, under the 31.25 ms period); E as loops 2–3 | any O arm under 99 % in loop 1 while at least 99 % in loops 2–3 |
| cadence | at 60 Hz a 32-a-second clip shows frames for 2 vsyncs or 1 (60 / 32 = 1.875, *derived*), on every path; at 120 Hz 3 or 4 (3.75) | cell T shows a share of frames held off that pattern by a vsync or more beyond 5 % on an arm, which then reads less smooth |
| a step, held | O: a paint, at most one *P* past the call on median at G 8 and G 16 alike; E: a seek, a flush and the decode from the key frame, at least one *P* above O on median at G 8; a mode near 250 ms if the decoder reports a stall (§7.2) | O's median over one *P*, or O-sw16 slower than O-sw8 beyond the opens' spread; E's median at or under O's |
| a jump within the clip | as a step: O flat; E rising with the distance to the key frame | the same |
| CPU a frame shown, loops 2–3 | O below E on the total: O decodes nothing, E decodes every frame; E's decode is in the codec service in hardware | E at or below O on the total beyond the A/A spread |
| CPU a frame shown, loop 1 | O-hw and E alike within the spread; O-sw above both by dav1d's 2.3–6.9 ms (§5.1) | O-sw at or below O-hw |
| PSS peak growth | O above E by about the clip's decoded bytes (4.7–129 MiB, §7.1) plus the decoder's pool; E's few frames ahead and the coded clip | O at or below E, or O above E by more than the clip's bytes plus 64 MiB |
| energy | undecided or a tie under about 100 mW (§24.2: either sign) | — (a bound, not a prediction to refute) |

**Verdict, per measure and fixture.** Paired within a round (an arm's two runs averaged), each O arm against E: a difference
inside the larger of the two arms' A/A spreads is a tie. *Plays on time*: at least 99 % of frames after the first on time,
pooled over a cell's hardware runs, each fixture's count beside. A hardware arm's runs count only where the log names a hardware
AV1 decoder and no software one (§5's rule); the count of runs of each kind is reported. Latency quoted as latency only; CPU and
PSS as columns of their own. The winner on a measure is named only beyond the spread; the page names no overall winner: which
measures matter is the owner's (Amendment 24).

**Cloud first.** `dry` runs every cell headless (Chromium, software, `no-preference` standing in for hardware, one round, T without
a recorder: its reader on a recorded file made from the page's own canvas capture); the mutants first; nothing about the phone
claimed. Then the phone.

**Where it saturates.** One Galaxy S23, its Chrome and the display period it runs (adaptive up to 120 Hz: recorded per open,
not forced); warm or not (`claude/view-feel:docs/phone-rows/view-feel.md` §5), the temperature each run, the rounds interleaved so
heat falls on every arm. Nothing claimed past that phone, that Chrome and these clips; nothing for breast.

**Time on the phone** (*derived*, at 5–8 s a fresh Chrome start): P2 about 90 s a run, 24 runs, about 40 min; S2 about 60 s a
run, about 25 min; T about 10 min; N 2 pairs × 6 rounds × 2 blocks of 3 min, about 75 min, cable out. About 2.5 h, in two
sittings if needed (N alone is one).
