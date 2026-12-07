# Hardware decode

## On one screen (2026-12-04)

Labels: **M** measured here (one phone: §19); **S** a source at a pinned revision (§10, §19.2); **D** derived; **not
known** where neither the repository nor a source read answers. The product asks every AV1 decoder for
`prefer-software` (`client/decode/av1-webcodecs.js:85`), so no hardware path below runs in it today.

**AV1's profiles** (S, AV1 §6.4.1, Annex A.2; chips as §5 and §19):

| `seq_profile` | bits | layouts | what consumer chips take | what it carries here |
| --- | --- | --- | --- | --- |
| 0 Main | 8, 10 | 4:2:0, 4:0:0 | every AV1 decoder found takes 4:2:0 at 8 and 10 bits (S); 4:0:0 shown only on NVDEC (S); the phone's Qualcomm codec fails it (M) | every grey stream up to 10 bits: the view (10-bit 4:0:0 for `dbts_b1`, the cut for 12-bit sources) and the exact streams' tops and lows |
| 1 High | 8, 10 | + 4:4:4, no 4:0:0 | Windows where the driver lists Profile 1 (S); no Android constant, no VA-API (S) | RGB as one 10-bit 4:4:4 RCT stream |
| 2 Professional | 8, 10, 12 | + 4:2:2, 12-bit everything | D3D12 and Vulkan per driver, AMD VCN 4.0.0 and ≥ 5.0 (S) | the 12-bit top of a 14-bit split, an exact stream only |

**Each browser, through WebCodecs** ("chip": can a page reach the hardware decoder; "4:0:0 at 10": the view as coded):

| browser · platform | chip | 4:0:0 at 10 bits in hardware | from the chip | from software | known by |
| --- | --- | --- | --- | --- | --- |
| Chrome · Android | yes, MediaCodec, `prefer-hardware` (M: `c2.qti.av1.decoder`); `no-preference` took software at 256 × 256 (M) | **no**: configures, then `EncodingError` at flush (M) | `RGBA`, 8 bits, the device's conversion: an 8-bit full-range neutral-grey frame exact, a 10-bit one off by one on 30–75 % of samples (M) | `I420`/`I420P10`, exact, 4:0:0 as `I420` at 8 bits and `I420P10` at 10 (M) | M, one phone (Galaxy S23, Chrome 157); S §12 |
| Chrome · Windows | D3D11 where the device lists the profile (S) | no: refused before the chip (S) | 8-bit `NV12` planes; 10-bit `P010`, `format` null, `copyTo` throws (S) | dav1d, `I420P10`, exact (M on Linux, S here) | S; not run |
| Chrome · Linux | VA-API, Main only (S) | no (S) | as Windows (S) | as Windows (M, 141 headless) | M software; S hardware |
| Chrome · Mac | VideoToolbox, Main only, where `VTIsHardwareDecodeSupported` (S) | no (S) | 8-bit `NV12`; 10-bit asked as `420YpCbCr10BiPlanar`, which is `P010`: `format` null (S, §19.2) | as Windows (S) | S; not run |
| Edge | Chromium's rows, assumed (no Microsoft document found) | not known | not known | not known | not known |
| Safari · Mac, iPhone | yes where the device has AV1 hardware: WebKit then turns WebCodecs AV1 on (S, §4.3) | not known (Apple publishes no list) | 8-bit `NV12`; 10-bit `format` null, `copyTo` only to 8-bit RGB (S) | without AV1 hardware: dav1d behind a flag, 8-bit 4:2:0 only, 4:0:0 refused (S) | S; not run |
| Firefox · desktop | WMF, VideoToolbox, VA-API in its decoder process (S) | no: 4:0:0 refused (M, 157) | a texture frame, 8-bit `BGRX` (S, bug 1969762 open) | `BGRX` on 157 (M); from 160 CPU-plane frames `I420P10`/`I420P12` (S, bug 2071132) | M 157; S 160, not run |
| Firefox · Android | no WebCodecs (S) | — | — | — | S |

**So** (D): no browser returns a 10-bit hardware frame's samples, so none serves the checked 10-bit view; software
decode stays the product's (Chromium's WebCodecs where its probe decodes exactly, dav1d-WASM elsewhere). Painting is
another matter: the phone's 10-bit hardware frame reached a WebGL2 `RGBA16F` texture with 1024 levels, none exact
(M, §19). **Not known**: any hardware decode on Windows, Linux or a Mac; Safari's 4:0:0; Firefox 160's frame; a
hardware frame at a view's size (the phone ran 256 × 256 only).

**The DBT view in hardware** (§20, 2026-12-06): as 4:2:0 with neutral chroma at 10 bits it costs no bytes against 4:0:0 (M,
`dbts_b1`, Q 8); it would come back 8-bit and unchecked; the gain is decode time, declared and not yet decoded at that size.
Verdict (§21, corrected 2026-12-06 on the owner's word): **tried, as a candidate**, not discarded; the 1 024 levels the S23 kept
are WebGL2's GPU copy of a hardware frame into a half-float texture, inexact, one phone, and the arm draws there (§23).

**A frame's cost split** (§22, 2026-12-06): theory and a pre-registered phone protocol with its tool, not run on a phone. From
Chromium 157's sources, a hardware frame copies only coded bytes before `output` and crosses two process hops; its decoded
pixels are copied or drawn only by the page's use of it, whose first use waits up to 5 ms by default for the surface (a decoder's
first frame waits before its `output` instead).

*Queue row 161, HWDECODE, 2026-10-13. Theory only: nothing built or run, no device touched. One question: **which
hardware decode paths can serve the diagnostic viewer?** Every choice stays the owner's.*

*Re-read 2026-11-14 (queue row HW-DECODE-DEEP), theory and sources only, nothing run on a device, for the
optimal-quality view at Chromium 157 (the phone's) and 158 (today's stable): [§11–§17](#11-the-optimal-quality-view-2026-11-14).
Where it corrects the 2026-10-13 text, the text stays and a *Corrected 2026-11-14* note follows it.*

*Reviewed 2026-11-14 (queue row HW-DECODE-DEEP-REVIEW, a session that wrote none of §11–§17): 15 sources drawn at
random and fetched, the owner's amendments applied, corrections in place marked *Corrected in review*: [§18](#18-review-2026-11-14).*

**How a claim is labelled.** **(S)** source: a file and line at a pinned tag, or a spec, document or page with its
section, each pinned in §10 with the SHA-256 prefix of the copy read; **(D)** derived: arithmetic or reasoning on
sources, written out; **(M)** measured: this repository, with its queue row. Nothing here is measured on a GPU: every
(M) is a container's, without one.

## Contents

1. [What it shows](#1-what-it-shows)
2. [What "serve the viewer" needs](#2-what-serve-the-viewer-needs)
3. [AV1's profiles and the product's layouts](#3-av1s-profiles-and-the-products-layouts)
4. [The browser paths](#4-the-browser-paths)
5. [The native paths](#5-the-native-paths)
6. [Other codecs in hardware](#6-other-codecs-in-hardware)
7. [Coverage](#7-coverage)
8. [What it means for the AV1 design](#8-what-it-means-for-the-av1-design)
9. [What a device run would settle](#9-what-a-device-run-would-settle)
10. [Sources](#10-sources)
11. [The optimal-quality view, 2026-11-14](#11-the-optimal-quality-view-2026-11-14)
12. [The gates at Chromium 157 and 158](#12-the-gates-at-chromium-157-and-158)
13. [Painting without a read-back](#13-painting-without-a-read-back)
14. [Coded forms that reach hardware](#14-coded-forms-that-reach-hardware)
15. [Phones, native, and beyond AV1](#15-phones-native-and-beyond-av1)
16. [What the sources decide](#16-what-the-sources-decide)
17. [A device probe for the phone round](#17-a-device-probe-for-the-phone-round)
18. [Review, 2026-11-14](#18-review-2026-11-14)
19. [The phone's probe, 2026-11-22](#19-the-phones-probe-2026-11-22)
20. [The DBT view in a phone's hardware decoder, 2026-12-06](#20-the-dbt-view-in-a-phones-hardware-decoder-2026-12-06)
21. [The verdict on the DBT view in hardware, 2026-12-06](#21-the-verdict-on-the-dbt-view-in-hardware-2026-12-06)
22. [A frame's cost through the hardware decoder, fixed and per pixel, 2026-12-06](#22-a-frames-cost-through-the-hardware-decoder-fixed-and-per-pixel-2026-12-06)
24. [What the hardware decoder saves in energy, and whether a sitting can tell, 2026-12-07](#24-what-the-hardware-decoder-saves-in-energy-and-whether-a-sitting-can-tell-2026-12-07)

## 1. What it shows

* **No browser path can serve the viewer as the product codes AV1 today.** Chromium's hardware path refuses 4:0:0
  before it decodes (§4.1), and every grey stream the product codes is 4:0:0. Its RGB stream is 10-bit 4:4:4, which
  no hardware path Chromium uses advertises outside Windows. And even a stream hardware does decode cannot be read
  back at 10 bits: WebCodecs has no format for a hardware 10-bit frame, so `copyTo` refuses it (§4.1). Firefox returns
  8-bit RGB from every path (§4.2), and Safari's WebCodecs AV1 is software, 8-bit 4:2:0 only (§4.3).
* **One browser case is open: 8-bit 4:2:0 in Chromium on a desktop GPU.** An 8-bit stream coded as full-range 4:2:0
  with mid-grey chroma (row GREY420's form, built and not adopted) would reach a hardware decoder. It would come back
  as `NV12`, which `copyTo` copies plane by plane on a mappable frame (D, §4.1). Whether those samples are exact, and
  whether that is faster than dav1d once the read-back is paid, waits on a device run. On Android it cannot be exact:
  Chromium wraps MediaCodec's output as an RGB texture (§4.1).
* **Native, the samples come back exactly by API** (D, §5): VideoToolbox, MediaCodec, VA-API, NVDEC, D3D11/12 and
  Vulkan Video all hand the application the decoder's own planes (`NV12`/`P010` and their kin) with no colour
  conversion it did not ask for. What limits a native viewer is the formats each decoder takes. All of them take
  AV1 Main 4:2:0 at 8 and 10 bits (S). Few take 4:0:0, and only NVDEC is shown taking it (S, §5.4). 4:4:4 and
  12 bits are offered only through D3D12 and Vulkan Video, wherever a driver reports them (S, §5.5, §5.6).
* **Lossless needs no special support, by the spec.** `CodedLossless` is part of every profile's decoding process
  (S, AV1 §5.9.2, Annex A). Whether a given chip's lossless path is correct is a conformance question, and only a
  device run answers it (§9).
* **Coverage is small on phones and large on gaming desktops.** 9.76 % of smartphone use had an AV1 hardware decoder
  in 2024 Q2 (S, ScientiaMobile). In Valve's September 2026 survey, 69.6 % of desktop GPUs decode AV1, 17.2 % do
  not, and 13.2 % cannot be told (D, §7). These are a web-analytics vendor's sample and gamers who opted in; neither
  is a radiology reading room.
* **So, for this product: no hardware path changes a verdict today.** dav1d-WASM and WebCodecs in software stay the
  decoders. The one path worth a device run is native: NVDEC, VideoToolbox or VA-API returning a 4:2:0 or 4:0:0
  stream's planes for the native viewer (§9). The client asks WebCodecs for `prefer-software` (S,
  `client/decode/av1-webcodecs.js:80`), so nothing in §4.1 reaches it today.

*Corrected 2026-11-14:* the first bullet's 4:0:0 refusal is the desktop backends'. Android's MediaCodec path does
not run Chromium's AV1 front end, so a 4:0:0 stream reaches the device's codec, which decides (§12). And the 10-bit
planar `copyTo` formats were not off at 141: their flag was already `stable` (§12). What still closes 10 bits from
hardware is `P010`'s missing format and, on Android, the RGB wrapping; the conclusion for the browser stands.

*Corrected 2026-12-04:* two bullets above missed. "On Android it cannot be exact": the phone's hardware decoder gave
an 8-bit full-range neutral-grey frame back as `RGBA` with R = G = B = the luma, every sample exact; at 10 bits it
was off by one (M, §19). Exact by the form's arithmetic, not a read-back of the planes. And Safari's WebCodecs AV1 is
not only software: on a device with AV1 hardware WebKit turns it on and sends it to VideoToolbox (S, §4.3, §19.2).

## 2. What "serve the viewer" needs

A hardware path serves the diagnostic viewer only if all of these hold. The exactness check decides; the rest follow
from it.

| function | needs | survives a colour-converted 8-bit picture? |
| --- | --- | --- |
| **the exactness check** (samples hash against the encoder's input) | every sample, at its coded depth | **no**: the samples are gone |
| **window/level on > 8 bits** | the full-depth samples, mapped by the viewer | **no**: an 8-bit RGB picture holds at most 256 levels of a 4 096-level (12-bit) range |
| **zoom** | the samples, resampled by the viewer | yes, on the wrong samples |
| **measurement** (distance, ROI statistics) | geometry from the metadata; ROI statistics need the samples | geometry yes; statistics **no** |
| **cine** | a decoded frame per display interval | yes |

(D) A path is **exact** when the application can read the decoder's own planes at their coded depth: the planes are
copied, not converted to RGB. Then every row survives, because the viewer does what it does today on samples that
are the same. A path that returns only an RGB picture keeps zoom geometry and cine and loses the rest. That is a
display path, not a diagnostic one.

## 3. AV1's profiles and the product's layouts

**The profiles (S, AV1 §6.4.1 and Annex A.2):**

| seq_profile | name | bit depth | layouts |
| --- | --- | --- | --- |
| 0 | Main | 8, 10 | 4:2:0, **monochrome (4:0:0)** |
| 1 | High | 8, 10 | adds 4:4:4 (no monochrome) |
| 2 | Professional | 8, 10, 12 | adds 4:2:2; at 12 bits 4:0:0, 4:2:0, 4:2:2, 4:4:4 |

"Main compliant decoders must be able to decode streams with seq_profile equal to 0" (S, Annex A.2), and the note
there names monochrome as part of Main. So **a conforming Main decoder takes the product's 4:0:0 streams.** Where a
hardware path refuses them (§4.1), the refusal is that path's, not the spec's.

**What the product codes** (S, [`../av1/payload-format.md`](../av1/payload-format.md) §Representation at ingest;
[`../codecs/README.md`](../codecs/README.md) §The choice, as built):

| source | stream(s) | profile needed |
| --- | --- | --- |
| grey ≤ 8 bits | 8-bit 4:0:0 | Main |
| grey 9 bits | 10-bit 4:0:0 | Main |
| grey 10–13 bits (split) | top 8–10-bit 4:0:0, low 8-bit 4:0:0 | Main ×2 |
| grey 14 bits (split) | top 12-bit 4:0:0, low 8-bit 4:0:0 | **Professional** + Main |
| RGB 8-bit | RCT, one 10-bit 4:4:4 | **High** |
| 8-bit grey as 4:2:0 (row GREY420, ingest flag, not adopted) | 8-bit 4:2:0, mid-grey chroma, full range | Main |

## 4. The browser paths

### 4.1 Chromium: WebCodecs and `<video>`/MSE

Chromium 141.0.7390.37, the lab's (§10). WebCodecs and `<video>` share one decoder stack. A hardware AV1 frame passes
three gates.

**Gate 1: which profiles each platform advertises** (S):

| platform | backend | AV1 profiles advertised |
| --- | --- | --- |
| Linux, ChromeOS | VA-API | Main only; High is commented out: "VaapiWrapper does not support AV1 Profile 1" (`media/gpu/vaapi/vaapi_wrapper.cc:778–780`) |
| macOS | VideoToolbox | Main only, and only where `VTIsHardwareDecodeSupported(kCMVideoCodecType_AV1)` (`media/gpu/mac/video_toolbox_video_decoder.cc:63–65, 497–504`) |
| Windows | D3D11 (DXVA) | Main, High and Professional, each where the device lists `DXVA_ModeAV1_VLD_Profile0/1/2`; the 12-bit Professional GUIDs are not tested (`media/gpu/windows/supported_profile_helpers.cc:327–362`) |
| Android | MediaCodec | where a hardware AV1 codec is listed (`media/gpu/android/media_codec_video_decoder.cc:73`) |

A configuration matches on profile, coded size and encryption alone; chroma layout and bit depth are not compared
(S, `media/base/supported_video_decoder_config.cc:28–51`).

**Gate 2: what the shared AV1 front end refuses** (S, `media/gpu/av1_decoder.cc`). VA-API, D3D11 and VideoToolbox all
run Chromium's `AV1Decoder` before the hardware (`d3d11_video_decoder.cc:177`, `video_toolbox_video_decoder.cc:198`).
On each sequence header it:

* returns `kDecodeError` for anything but 4:2:0 and 4:4:4, so **4:0:0 and 4:2:2 fail**: "Only YUV 4:2:0 and YUV
  4:4:4 are supported" (`:304–307`);
* takes 8 or 10 bits at Main and High, and 12 only at Professional (`:68–77`, `:314–318`).

A decode error closes a WebCodecs decoder with `EncodingError`. There is no fall-back to software inside it (S,
`third_party/blink/renderer/modules/webcodecs/decoder_template.cc:702–705`). `no-preference` offers hardware first
and `prefer-software` never offers it (S, `video_decoder_broker.cc:208–225`). **So with `no-preference` on a GPU
that advertises AV1 Main, the product's 4:0:0 grey would configure, reach hardware, and fail on its first chunk**
(D). The product's per-layout probe would then send it to dav1d-WASM
([`../av1/payload-format.md`](../av1/payload-format.md) §Decoder choice, per payload). The client asks for
`prefer-software` (S, `client/decode/av1-webcodecs.js:80`), so today none of this happens. Not run: the lab has no GPU.

**Gate 3: whether the page can read the frame** (S, `third_party/blink/renderer/modules/webcodecs/video_frame.cc`):

* `copyTo`'s format is the frame's own only if it is mappable, or a shared image at 8 bits. "Readback is not
  supported for high bit-depth formats" on a non-mappable frame (`:441–475`, `:449–451`).
* The format must be in `IsFormatEnabled` (`:205–233`), which lists `I420`, `I422`, `I444`, `NV12` and RGB at 8 bits.
  The 10- and 12-bit planar formats are behind a runtime flag, `WebCodecsHBDFormatsEnabled`. **`P010`, the 10-bit
  format hardware decoders output, is in neither list**, so its `format` is `null`. `copyTo` then throws
  `NotSupportedError`, "Operation is not supported when format is null" (`:530–543`). The WebCodecs spec has no
  `P010` either (S, WebCodecs §9.8 `VideoPixelFormat`; §9.4.1: `format` "will be null whenever the underlying format
  does not map").

  *Corrected 2026-11-14:* "behind a runtime flag" read as off; at 141 that flag was already on by default:
  `name: "WebCodecsHBDFormats", status: "stable"` (S, 141.0.7390.37
  `third_party/blink/renderer/platform/runtime_enabled_features.json5:5540–5541`). By 157 the flag is gone and the
  formats are listed unconditionally (§12). `P010` is still in neither list.
* A frame whose shared image "prefers an external sampler" reads back only as `BGRX`: RGB, converted (`:455–462`). On
  Android every MediaCodec frame is wrapped as `ABGR` (S, `media/gpu/android/video_frame_factory_impl.cc:155`), so
  **an Android hardware frame never comes back as its YUV planes** (D).
  *Corrected 2026-12-04:* Chromium's `ABGR` is WebCodecs' `RGBA`, so the frame reports `RGBA`, and `copyTo` gives
  any of the four RGB formats; measured `RGBA` on the phone (S, M, §19). Never the planes still holds.
* `copyTo({format: "RGBA"…})` is a colour conversion (`:1390–1404`): not exact.
* *Corrected 2026-11-14:* gate 2's list above names the desktop backends only, but the table below applied its
  4:0:0 rows to every platform. Android's `MediaCodecVideoDecoder` hands the stream to MediaCodec without
  `AV1Decoder` (§12): there, whether 4:0:0 decodes is the device codec's answer, not Chromium's.
* `new VideoFrame(videoElement)` wraps the `<video>` element's current decoded frame directly (`:663–672`), so the
  MSE path has the same three gates, plus a container: MSE takes fragmented MP4 or WebM (row 159's subject).

**So, in Chromium 141** (D, from the three gates):

| stream | hardware decodes it | samples back |
| --- | --- | --- |
| 8-bit 4:0:0 (product grey ≤ 8, every split's low) | **no**, refused at gate 2 | — |
| 10-bit 4:0:0 (grey 9, tops of grey 10–13) | **no**, gate 2 | — |
| 12-bit 4:0:0 (top of grey 14) | **no**, gate 2; Chromium's software path refuses 12 bits too (M, row WCAP) | — |
| 10-bit 4:4:4 RCT (product RGB) | Windows only, where the device lists Profile1; gate 1 elsewhere | **no**: 10 bits, gate 3 |
| 8-bit 4:2:0 grey (GREY420 form) | yes, where Main is advertised | `NV12` on desktop, a plane copy (exactness unmeasured); RGB on Android |
| 10-bit 4:2:0 | yes | **no**: `P010`, gate 3 |

### 4.2 Firefox

From row XENGINE's reading of Firefox 157 (S, [`README.md`](README.md) §Why, and what would make it exact): WebCodecs
decodes in the RDD process and hands the page a texture, so **every frame reaches the page as 8-bit `BGRX`**, whatever
its depth or layout, and Gecko's image formats have no 10-bit YUV. A hardware decoder behind it changes neither
fact (D). No Firefox hardware path is exact above 8 bits. At 8 bits only GBR and full-range 4:2:0 grey survive
the RGB conversion (M, row XENGINE).

*Corrected 2026-11-14:* "every frame" holds for a frame decoded in another process, not for every image. At Gecko
`c72617c0` a decoded frame's format is guessed from its image: a planar YCbCr image maps to `I420`, `I420P10` or
`I420P12` by its depth, and a remote one does not: "This process only reads a remote image back as RGB", `BGRX` (S,
`dom/media/ImagePixelFormat.cpp:28–73, 144–146`; `dom/media/webcodecs/VideoDecoder.cpp:505`). A hardware frame
is a remote one, so the conclusion above stands; which images Firefox's WebCodecs output is today was not re-read.

*Corrected 2026-12-04:* from Firefox 160 a frame decoded to CPU planes reports `I420P10` or `I420P12` (bug 2071132,
fixed in 160); a remote texture frame, a hardware one included, is still `BGRX` (bug 1969762, open) (S, §19.2). Not
run on 160. The hardware conclusion stands; the software one does not.

### 4.3 Safari

From the same row's reading of WebKit's source (S, [`README.md`](README.md) §Why, and what would make it exact):
WebCodecs AV1 is behind `WebCodecsAV1Enabled`, off by default on Cocoa, and is libwebrtc's dav1d in software,
refusing anything but 8-bit 4:2:0. `<video>` AV1 on Apple is hardware only. ScientiaMobile reports that Safari plays
AV1 only on devices with a hardware decoder (S, ScientiaMobile 2024 Q2). Its read-back is the `<video>`-to-canvas path,
RGB (D). No Safari path reads hardware AV1 planes.

*Re-checked 2026-11-14:* unchanged at WebKit `main` `b4291f79`: `WebCodecsAV1Enabled`, `status: preview`,
`defaultValue: "USE(GSTREAMER)": true, default: false` (S, `Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml:7290–7300`).
On Apple platforms WebCodecs AV1 is off unless the reader turns it on.

*Corrected 2026-12-04:* that holds only where the device has no AV1 decoder. Where it has one, WebKit turns
`WebCodecsAV1Enabled` on for every page and routes `av01.0` to VideoToolbox in the GPU process: hardware, 8-bit `NV12`
or a 10-bit frame whose `format` is null (S, WebKit `5dbb0d4dcc9b`, §19.2 and [`browser.md`](browser.md) §WebKit;
Safari 17.5's notes: "Added support for WebCodecs AV1 when an AV1 hardware decoder is available"). The software path
is the one behind the flag. No Safari path reads hardware AV1 planes at 10 bits; at 8 bits `NV12` is untested.

## 5. The native paths

A native viewer reads the decoder's surface itself. Each API below returns that surface in the decoder's format,
and copying its planes is exact by construction: a memory copy, with no conversion in it (D). `P010` keeps 10 bits
in the top of a 16-bit word, "the lower 6 bits set to zero" (S, Android `ImageFormat.YCBCR_P010`), so a shift
recovers them. The limits are the formats each decoder accepts.

| API | AV1 in hardware, by the source | 4:0:0 | 4:4:4 | 12-bit | how the planes come back |
| --- | --- | --- | --- | --- | --- |
| **VideoToolbox** (Apple) | A17 Pro and M3 and later: "a dedicated AV1 decoder" (S, Apple newsroom 2023-09-12, 2023-10-30); profiles not published | not published | not published | not published | `CVPixelBuffer` in the session's output format, locked and read (D) |
| **MediaCodec** (Android) | `AV1ProfileMain8`, `AV1ProfileMain10` (+HDR variants), API 29; no High or Professional constant (S, `MediaCodecInfo.CodecProfileLevel`) | not in the API's names | **no constant** | **no constant** | `Image`: `YUV_420_888` (API 19), `YCBCR_P010` (API 31) (S, `ImageFormat`) |
| **VA-API** (Intel) | `VAProfileAV1Profile0/1` exist (S, libva `va.h:537–538`); Intel's driver decodes AV1 8-bit to `NV12` and 10-bit to `P010` from Tiger Lake (Gen12) on (S, media-driver `media_features.md:28–31`) | no output format listed | no output format listed | no | `vaDeriveImage`/`vaGetImage` of the surface (D) |
| **VA-API** (AMD, Mesa) | AV1 decode on VCN ≥ 3.0 except VCN 3.0.33; 12-bit (`PROFILE2`) on VCN 4.0.0 and ≥ 5.0 (S, Mesa `si_get.c:470–473`) | the `mono_chrome` flag reaches the firmware (S, `radeon_vcn_dec.c:731, 869`) | — | VCN 4.0.0, ≥ 5.0 | as above |
| **NVDEC** (NVIDIA) | "AV1 Main Profile decoding" on GA10x, Ada and Blackwell (S, NVDEC application note 13.0, §2) | **yes**: FFmpeg routes `GRAY8`/`GRAY10` AV1 to NVDEC alone (S, FFmpeg n8.0 `av1dec.c:643–651`); `mono_chrome` in `CUVIDAV1PICPARAMS` (S, `cuviddec.h:773`) | no (Main only) | no | `cuvidMapVideoFrame` → `NV12`/`P016` device memory (S, `cuviddec.h:93–101`), copied to the host (D) |
| **D3D11 / D3D12 / Media Foundation** (Windows) | `D3D12_VIDEO_DECODE_PROFILE_AV1_PROFILE0/1/2`, `_12BIT_PROFILE2`, `_12BIT_PROFILE2_420` (S, DirectX-Headers `d3d12video.h:6329–6333`) | per driver | per driver (Profile1) | per driver | a staging copy of the `NV12`/`P010` texture, mapped (D) |
| **Vulkan Video** | `VK_KHR_video_decode_av1`; `STD_VIDEO_AV1_PROFILE_MAIN/HIGH/PROFESSIONAL` (S, Vulkan-Headers `vulkan_video_codec_av1std.h:48–50`) | `VK_VIDEO_CHROMA_SUBSAMPLING_MONOCHROME_BIT_KHR` exists (S, `vulkan_core.h:9206`); per driver | per driver | per driver | `vkCmdCopyImageToBuffer` (D) |

**5.1 FFmpeg's view, as a cross-check** (S, FFmpeg n8.0 `libavcodec/av1dec.c:554–651`). FFmpeg offers 8- and
10-bit 4:2:0 AV1 to every hardware API it has (DXVA2, D3D11VA, D3D12VA, NVDEC, VA-API, VDPAU, VideoToolbox, Vulkan).
It offers 12-bit, 4:2:2 and 4:4:4 only to Vulkan, and grey only to NVDEC. That is FFmpeg's routing, not each chip's
limit, but it is what an ffmpeg-based native viewer gets.

**5.2 Throughput, where published.** NVDEC decodes AV1 at 790 (Ampere), 1 018 (Ada) and 1 119 (Blackwell) frames a
second, 1920×1080 4:2:0, at the highest video clock (S, NVDEC application note 13.0, §3). That is throughput across
sessions, not one frame's latency. The bit depth is not stated. No other vendor publishes a per-frame figure. Android's
media performance class bounds a hardware decoder's *initialization* at 40 ms under load (S, CDD 16 §2.2.7.1,
5.1/H-1-12), not a frame's decode.

**5.3 What a handset guarantees.** Every Android 16 handheld must decode AV1 for third-party applications (S, CDD 16
§2.2.2, 5.3/H-0-6), software allowed. One declaring media performance class V "MUST support AV1 hardware decoder
Main 10, Level 4.1" (S, CDD 16 §2.2.7.1, 5.1/H-1-14). Level 4.1's picture limit is under both tomosynthesis sets
([`../av1/README.md`](../av1/README.md) §Browser and device support).

## 6. Other codecs in hardware

| codec | in hardware | lossless | grey / > 10 bits | for this product |
| --- | --- | --- | --- | --- |
| **HEVC** | in > 95 % of smartphones (S, ScientiaMobile 2024 Q2); Intel from Ice Lake/Tiger Lake up to 12-bit 4:4:4 (S, `media_features.md:16–21`); NVIDIA "Main 4:2:2/4:4:4 10/12 profile (exclude YUV400)" (S, NVDEC note §1) | **in Main and Main 10**: `transquant_bypass_enabled_flag` is not constrained by either profile (S, H.265 (09/2023) §A.3.2, §A.3.3, §7.4.3.3.1) | 4:0:0 only in RExt's monochrome profiles; Android has `HEVCProfileMain400` from API 37 (S); FFmpeg routes no grey HEVC to hardware (S, `hevcdec.c:594–700`) | a lossless 8/10-bit 4:2:0 path that hardware would take is plausible. Grey would need GREY420's mid-grey chroma (D). HEVC's patent pools are the owner's question; not proposed |
| **VVC** | Intel Lunar Lake and Panther Lake, 8/10-bit 4:2:0 (S, `media_features.md:32–35`); `VAProfileVVCMain10` (S, `va.h:543`); Android `VVCProfileMain10` from API 37 (S) | — | — | nothing in any browser at the pinned Chromium; not pursued |
| **JPEG 2000 / HTJ2K** | no fixed-function decoder found. nvJPEG2000 is CUDA compute, not NVDEC: up to 16 bits a component, reversible 5/3, and "High throughput jpeg2000 (all code-blocks have to be HT code-blocks…)" (S, nvJPEG2000 docs) | reversible 5/3 | up to 16 bits | native, NVIDIA only. Row FASTHTJ2K's WebGPU block decoder is the browser's GPU route ([`README.md`](README.md) §Faster HTJ2K in the browser) |

## 7. Coverage

* **Phones.** 9.76 % of smartphone device usage had AV1 hardware decode in 2024 Q2. The A17 Pro was 3.72 % and the
  Snapdragon 8 Gen 2 1.90 % (S, ScientiaMobile, 2024-08-08). Bias: a device-detection vendor's sample of its own
  customers' web traffic, weighted by use. Meta's David Ronca, February 2025: "maybe 10 % of the Android ecosystem
  has hardware AV1 decoders" (S, Streaming Media, 2025-02-21): an engineer's estimate, not a measurement. No
  independent share for 2025–2026 was found.
* **Desktops** (D, Steam Hardware & Software Survey, "All video cards", September 2026). Each listed GPU is classed
  by §5's sources:
  * **decodes AV1, 69.6 %:** RTX 30/40/50 and RTX 2050 (all Ampere or later), Intel Iris Xe and Arc (Gen12 and
    later), Radeon RX 6600–6900, 7000 and 9000, Radeon 780M;
  * **does not, 17.2 %:** GTX 10/16, RTX 20 (Turing), GT 1030, RX 500, RX 5700, RX 6500 XT (VCN 3.0.33, excluded at
    `si_get.c:473`), Vega, Intel UHD 620/630 and HD;
  * **cannot be told, 13.2 %:** "Other" 8.33 % and generic names such as "AMD Radeon Graphics" and "Intel UHD
    Graphics", which span generations.

  Bias: gamers who opted in, Windows-heavy. Hospital workstations, and the medical-grade displays' GPUs in
  particular, are not in it.
* Coverage counts only decoders of AV1 *Main 4:2:0*. The share that would take the product's own layouts (4:0:0,
  4:4:4 RCT, 12-bit) is unknown and smaller (D, §5).

## 8. What it means for the AV1 design

* **The split into 8/10-bit planes** ([`../av1/README.md`](../av1/README.md) §The bit split, explained) was made for
  software decoders, and hardware keeps it. Every top at 8–10 bits and every 8-bit low is a Main stream that a
  conforming decoder must take (S, Annex A.2). The 14-bit series' 12-bit top is Professional, which no
  phone API names (S, §5) and no Chromium path but Windows advertises.
* **4:0:0 is the obstacle, not depth.** The AV1 spec puts monochrome in Main; Chromium's hardware front end and
  most published decoder tables do not (§4.1, §5). Coding grey as 4:2:0 with mid-grey chroma (row GREY420: +0.20–0.23 %
  bytes, built, not adopted, [`../av1/payload-format.md`](../av1/payload-format.md) §8-bit grey as 4:2:0) would make
  every grey stream a plain Main 4:2:0 stream, the one layout every hardware decoder here takes (D). That is a
  reason to revisit GREY420 for a native viewer; it is not one for the browser, where 10-bit read-back is closed at
  gate 3 anyway.
* **Chromium's 12-bit refusal** (M, row WCAP: libgav1 built with `LIBGAV1_MAX_BITDEPTH=10`, row VERSIONS) is the
  software path's. Its hardware path takes 12 bits only at Professional on Windows (S, §4.1), and the page could
  not read the result (gate 3).
* **The measured decoders** (rows 8 DEC, 37 XBROWSER, 49 DECODE) ran headless with no GPU, so
  `prefer-hardware` was unsupported in every cell (M, row WCAP). Their verdicts are software verdicts, and §4 says
  hardware would not change the browser's: the WebCodecs path the client chose is the right one to have measured.
  Row 49's reused-buffer `copyTo` would have nothing to copy from a hardware 10-bit frame.
* **Lossless decode in hardware** is in the spec for every profile (S, §1); `CodedLossless` reaches AMD's firmware
  as a per-segment flag (S, `radeon_vcn_dec.c:993`). Whether each chip's implementation is right is not published
  anywhere read here.

## 9. What a device run would settle

Proposed for the owner, not queued: a native harness on three machines (an M3 Mac, an Ampere or later NVIDIA GPU
under Linux, an Intel Gen12 laptop), decoding the lab's lossless AV1 streams through VideoToolbox, NVDEC and VA-API.
Every plane is hashed against the encoder input's checksum (the rule of [`README.md`](README.md) §Ground truth).

* **Cells:** 8- and 10-bit × 4:0:0, 4:2:0 (GREY420 form) and 4:4:4 RCT × intra and G = 8.
* **Predictions** (from §5): every 4:2:0 cell exact on all three. 4:0:0 exact on NVDEC, refused or unknown on the
  other two. 4:4:4 refused on all three. A wrong sample in any cell means a hardware lossless defect, and that
  decoder serves nothing.
* **Then, only for exact cells:** a decode-plus-read-back time per frame, interleaved against dav1d native on the
  same frames (CLAUDE.md §Measurement).

The same for Chromium on a desktop GPU with `no-preference`. It would confirm gate 2's 4:0:0 refusal and gate 3's
`P010` refusal, and decide whether GREY420's `NV12` comes back exact.

## 10. Sources

Read 2026-10-13. Each SHA-256 prefix is of the copy read.

**Chromium 141.0.7390.37** (the lab's pin), via `raw.githubusercontent.com/chromium/chromium/141.0.7390.37/`:
`media/gpu/av1_decoder.cc` (`5c815bbc607a`); `media/gpu/vaapi/vaapi_wrapper.cc` (`fff466f8d1e3`);
`media/gpu/vaapi/av1_vaapi_video_decoder_delegate.cc` (`5c0917c18661`);
`media/gpu/windows/supported_profile_helpers.cc` (`97a00d0e7a1c`); `media/gpu/windows/d3d11_video_decoder.cc`
(`aa038e247c67`); `media/gpu/mac/video_toolbox_video_decoder.cc` (`6d3e544aac74`);
`media/gpu/android/media_codec_video_decoder.cc` (`fc17fc32b9a5`); `media/gpu/android/video_frame_factory_impl.cc`
(`08b8274cce04`); `media/base/supported_video_decoder_config.cc` (`53c5043cc75d`); `media/base/media_switches.cc`
(`7b928cd54e30`); `third_party/blink/renderer/modules/webcodecs/video_frame.cc` (`312d100462d8`),
`video_decoder_broker.cc` (`46590f523d36`), `decoder_template.cc` (`ffebf289662d`).

**Native APIs and drivers:** FFmpeg `n8.0` `libavcodec/av1dec.c` (`65f0ce82927a`), `libavcodec/hevc/hevcdec.c`
(`cf1000432ffd`); libva `2.22.0` `va/va.h` (`7a3da5d93255`); Intel media-driver `intel-media-25.3.0`
`docs/media_features.md` (`45d52242205d`); Mesa `mesa-25.2.0` `src/gallium/drivers/radeonsi/si_get.c`
(`1d90c032e560`), `radeon_vcn_dec.c` (`560b14ce18be`); nv-codec-headers `n13.0.19.0`
`include/ffnvcodec/dynlink_cuviddec.h` (`1244165ea552`); DirectX-Headers `v1.616.0` `include/directx/d3d12video.h`
(`501601d8eb22`); Vulkan-Headers `v1.4.328` `include/vk_video/vulkan_video_codec_av1std.h` (`23d31b4b03ed`),
`include/vulkan/vulkan_core.h` (`fb8ef9af8011`).

**Specifications:** AV1 Bitstream & Decoding Process Specification, v1.0.0 with Errata 1
(`aomediacodec.github.io/av1-spec/av1-spec.pdf`, `ec44e9fc42c4`), §6.4.1, Annex A.2; ITU-T H.265 (V9) (09/2023)
(`30b1f2dc016e`), §A.3.2, §A.3.3, §7.4.3.3.1; W3C WebCodecs, Working Draft 7 October 2026 (`4d3cfc10f8ce`), §9.4.1,
§9.8.

**Vendor documents** (unversioned pages; the hash is the copy read): NVIDIA Video Codec SDK 13.0 NVDEC application
note (`98b3bab5664a`) and programming guide (`087a77ceb54e`); nvJPEG2000 documentation, index (`90d4ffb32263`) and
release notes (`e86401a4ce61`); Android `MediaCodecInfo.CodecProfileLevel` (`bce5ece65090`), `ImageFormat`
(`cd692a2bcab2`), Android 16 CDD (`886c7f4df1c3`); Apple newsroom, "Apple unveils iPhone 15 Pro and iPhone 15 Pro
Max", 2023-09-12 (`b073191771e0`), and "Apple unveils M3, M3 Pro, and M3 Max", 2023-10-30 (`d2a4151de4f6`).

**Coverage:** ScientiaMobile, "Update: AV1 Hardware Decode Adoption Hits 9.76% in 2024Q2", 2024-08-08, read at
`www-2018.scientiamobile.com/?p=29961` (`bd4f2ef064f9`; the main site's copy returned 404); Streaming Media, "Meta's
David Ronca Talks Benchmarking and Deploying AV1 in the Android Ecosystem", 2025-02-21 (`42b0319df2ef`); Valve, Steam
Hardware & Software Survey, video cards, September 2026 column (`store.steampowered.com/hwsurvey/videocard/`,
`dbfa65fca588`).

**Read 2026-11-14 (§11–§17).** Each SHA-256 prefix is of the copy read.

*Chromium* 157.0.8103.79 (the newest 157 on Android's stable channel, chromiumdash, 2026-11-14; the phone's exact
157 build is not recorded) and 158.0.8127.36 (Android stable, 2026-11-14), via
`raw.githubusercontent.com/chromium/chromium/<tag>/`. At 157: `media/gpu/av1_decoder.cc` (`c737d6d8a82e`),
`media/gpu/android/media_codec_video_decoder.cc` (`55fb0c80da25`), `media/gpu/android/video_frame_factory_impl.cc`
(`fb4bc6c5fb50`, the same at 158), `media/base/supported_video_decoder_config.cc` (`53c5043cc75d`),
`media/base/video_codec_string_parsers.cc` (`a5df66a60183`), `media/base/media_switches.cc` (`08f2faab9844`),
`third_party/blink/renderer/modules/webcodecs/video_frame.cc` (`28e41e741719`), `video_decoder.cc`
(`ac73aca73b90`), `video_decoder_broker.cc` (`88b37012a004`), `video_pixel_format.idl` (`fbc4e1fd5cd0`),
`third_party/blink/renderer/modules/webgpu/external_texture_helper.cc` (`cec4fc80a2cc`),
`third_party/blink/renderer/modules/webgl/webgl_rendering_context_base.cc` (`b89b445caeea`),
`third_party/blink/renderer/platform/graphics/video_frame_image_util.cc` (`f1b93846c0b4`). At 158:
`media/gpu/av1_decoder.cc` (`fb902c60ef53`), `webcodecs/video_frame.cc` (`8a066993aa2a`),
`webgpu/external_texture_helper.cc` (`2e1f8985b250`). At 141.0.7390.37:
`third_party/blink/renderer/platform/runtime_enabled_features.json5` (`645f5b7eaba4`).

*Engines:* WebKit `main` `b4291f793ce5`, `Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml`
(`6de1b27d7994`); Gecko (`github.com/mozilla-firefox/firefox`) `main` `c72617c01649`,
`dom/media/ImagePixelFormat.cpp` (`7de5cba7d740`), `dom/media/webcodecs/VideoDecoder.cpp` (`00f2e761b4ae`).

*Specifications:* W3C WebCodecs, Working Draft 9 November 2026 (`www.w3.org/TR/webcodecs/`, `0fa152953edb`); W3C
WebGPU, Candidate Recommendation Draft 15 September 2026 (`www.w3.org/TR/webgpu/`, `7c6768143075`); W3C WGSL,
Candidate Recommendation Draft 6 November 2026 (`www.w3.org/TR/WGSL/`, `c7b8cc9d175f`); Khronos WebGL 1.0 and 2.0
`specs/latest/` at `KhronosGroup/WebGL` `main` `39443210f7f8` (`0735f489eba0`, `05da9e8c2110`). The AV1
specification as pinned above.

*Vendor documents:* Android reference, "Last updated 2026-08-03 UTC": `MediaCodecInfo.CodecProfileLevel`
(`77e960c06044`), `MediaCodecInfo.CodecCapabilities` (`bb803b9d9fc2`), `ImageFormat` (`e7427d7aabe8`); Qualcomm,
Snapdragon 8 Gen 2 Mobile Platform product brief, two revisions: the launch press kit's (PDF modified 2022-11-12,
`b802e2cc3ce7`) and the current one (modified 2024-11-19, `493f0b17eba3`); Qualcomm, Snapdragon 8 Elite (SM8750-3-AB)
product brief (modified 2025-02-14, `f9a7b000cebe`); MediaTek, Dimensity 9200 product page (`55eec0742823`); Apple
developer documentation JSON for `VTIsHardwareDecodeSupported(_:)` (`68a68a5f9b48`),
`kCVPixelFormatType_420YpCbCr10BiPlanarFullRange` (`79f8ddf79873`), `kCMVideoCodecType_AV1` (`9daf916c7835`).
Not read: Samsung's Galaxy S23 page and its Exynos and Google Tensor pages, which serve no text without a script.

**Read 2026-11-14 in review (§18).** The 15 sampled copies above, fetched again (same hashes, Android's pages
excepted, §18.0); W3C WebCodecs WD 9 November 2026 §9.4.1, §9.4.5, §9.4.6 and WebGPU CRD 15 September 2026 §6.4, as
pinned; WebGL 1.0 `specs/latest/1.0/index.html` at `39443210` (`0735f489eba0`), §Pixel Storage Parameters; Chromium
157.0.8103.79 `webcodecs/video_frame.cc:487–540, 1274–1300, 1428–1450` and 158 `:509`,
`webgl/webgl_rendering_context_base.cc:6575–6707`, `media/gpu/android/media_codec_video_decoder.cc:84–100`; Qualcomm's
release "Snapdragon 8 Gen 2 Defines a New Standard for Premium Smartphones" (qualcomm.com, script-only, not read) as
republished at `edge-ai-vision.com/2022/11/snapdragon-8-gen-2-defines-a-new-standard-for-premium-smartphones/`.

## 11. The optimal-quality view, 2026-11-14

**The question, again:** which hardware decode paths can serve the optimal-quality view, in which browsers and
engines, and what would each need? The view as coded is **grey 4:0:0 at D = 8 or 10, Main profile** (`--monochrome
--profile=0`; D > 10 is always the depth cut, so 12 bits never reaches a viewer; S,
[`../av1/payload-format.md`](../av1/payload-format.md) §Optimal quality, §Depth cut). `dbts_b1` is 10-bit; `dbts_a1`
and `dbts_c1` are 12-bit sources whose view is the 10-bit cut. The view must be painted with its window table, its
`valueAt` read, and, where the metadata carries it, checked against its reconstruction digest (XXH3-64 of the
decoded samples, `claude/oq-integrity-build:docs/av1/payload-format.md` §Integrity).

What the sources show (each in §12–§15):

* **On the phone (Android, Chrome 157), no hardware path gives the view's samples back, at any depth.** Chromium
  wraps every MediaCodec frame as RGB (`ABGR`) behind an external sampler, and `copyTo` of such a frame is `BGRX`,
  converted. Unlike desktop, Chromium does not refuse 4:0:0 there: the device codec decides, and Android's own API
  defines its AV1 profiles as "4:2:0" and has no monochrome AV1 profile.
* **On desktop Chromium, 4:0:0 is still refused before the hardware** (157 and 158), and 10-bit hardware frames
  (`P010`) still have no WebCodecs format. Only an 8-bit 4:2:0 stream comes back as planes (`NV12`).
* **The view need not be read back to be painted, but no browser path keeps more than 8 bits on the GPU today.**
  In Chromium 157 and 158 WebGPU's `importExternalTexture` imports only `NV12` without a copy, as 8-bit planes, and
  copies everything else into an 8-bit RGBA image: "High bit depth formats should also use F16, but do not yet." The
  WebGPU spec asks for "at least the precision of the source". WebGL's video upload goes through the same kind of
  8-bit image except on paths the source read here does not settle (§13).
* **The checks need samples.** The reconstruction digest and `valueAt` read the decoded samples. With no read-back
  of a 10-bit hardware frame in any browser, both are impossible on a hardware 10-bit view. At 8 bits on desktop
  they are possible from `NV12`.
* **So no browser hardware path serves the optimal-quality view as coded, on the phone or on desktop.** The nearest
  is GREY420 (8-bit 4:2:0, neutral chroma) on desktop Chromium: hardware decode and an `NV12` plane copy, 8 bits
  only. Native APIs return the planes (§5, confirmed in §15).

*Corrected in review (amendment 1):* "need not be read back to be painted" does not stand alone: every view frame is
checked, in production too, so a path that paints without returning the samples to an XXH3 does not serve the view.
Of the browser paths, only desktop Chromium's 8-bit GREY420 returns them (§18.1).

*Corrected 2026-12-04:* "no browser path keeps more than 8 bits on the GPU" is measured wrong once: on the phone a
10-bit hardware frame reached a WebGL2 `RGBA16F` texture with 1024 levels, none exact (M, §19). On the phone the
frame is `RGBA`, not `BGRX` (§19.2).

## 12. The gates at Chromium 157 and 158

**Gate 2, desktop: unchanged.** `AV1Decoder` still refuses anything but 4:2:0 and 4:4:4: "Only YUV 4:2:0 and YUV
4:4:4 are supported", `return kDecodeError` (S, 157 `media/gpu/av1_decoder.cc:335–338`; 158 `:389–392`).

**Gate 2, Android: it does not apply.** `media_codec_video_decoder.cc` at 157 includes no AV1 parser or
`AV1Decoder`. It lists one supported configuration per device codec with only `info.profile` and the coded sizes
(S, `:64–119`: `supported_configs.emplace_back(info.profile, info.profile, info.coded_size_min,
info.coded_size_max, …)`), and a configuration matches on profile, coded size and encryption alone (S,
`media/base/supported_video_decoder_config.cc:27–51`). The codec string's monochrome digit is parsed into a chroma
layout, `result.subsampling = VideoChromaSampling::k400` (S, `media/base/video_codec_string_parsers.cc:344–359`),
which that match never reads. So on Android, **`isConfigSupported({…, hardwareAcceleration: "prefer-hardware"})`
answers by profile and size**, not by layout (D), and a 4:0:0 stream is handed to the device's AV1 codec. Whether it
decodes is that codec's. Android's API names the AV1 profiles a codec can advertise as `AV1ProfileMain8`, "AV1 Main
profile 4:2:0 8-bit", and `AV1ProfileMain10`, "AV1 Main profile 4:2:0 10-bit" (S, `MediaCodecInfo.CodecProfileLevel`,
API 29), and has no monochrome AV1 constant. A codec therefore has no way to advertise 4:0:0 (D). The AV1
specification puts monochrome inside Main (§3); whether a given phone codec honours it is a device question (§17).

**`WebCodecsHBDFormatsEnabled`: shipped.** At 157 and 158 `IsFormatEnabled` lists `I420P10`, `I420P12`, `I422P10`,
`I444P10` and the rest with `return true` and no flag (S, `webcodecs/video_frame.cc:205–228` at 157). At 141 the flag
was already `stable` (§4.1, corrected).

**`P010`: not in WebCodecs, not in Chromium's list.** The spec's `VideoPixelFormat` enumerates `I420` … `I444AP12`,
`NV12`, `RGBA`, `RGBX`, `BGRA`, `BGRX` and no `P010` (S, WebCodecs WD 2026-11-09 §9.8); Chromium's IDL at 157 is the
same set (S, `video_pixel_format.idl`). `IsFormatEnabled` has no `PIXEL_FORMAT_P010LE`, so a hardware 10-bit frame's
`format` is null and `copyTo` throws "Operation is not supported when format is null." (S, `video_frame.cc:478–500`
at 157). A non-mappable frame above 8 bits fails before that: "Readback is not supported for high bit-depth formats"
(S, `:459–462`).

**Android still wraps every MediaCodec frame as `ABGR`.** "we need to use the pixel format as ABGR here(which
corresponds to 32bpp RGBA)", `VideoPixelFormat pixel_format = PIXEL_FORMAT_ABGR;` (S, 157 and 158
`media/gpu/android/video_frame_factory_impl.cc:150–157`). Such a frame "prefers an external sampler", and
"Externally-sampled frames can be read back as YUV (NV12/I420) or RGB": `NV12` or `I420` if the frame's format is
one, else `PIXEL_FORMAT_XRGB` (S, `video_frame.cc:465–476` at 157). An `ABGR` frame is neither, so `copyTo` gives
`BGRX` (D): the device's YUV-to-RGB conversion, 8 bits a channel, never the coded samples. Chromium 157 has
`kMediaCodecBlockModelOutput`, `FEATURE_DISABLED_BY_DEFAULT` (S, `media_switches.cc:1303`); what it would change is
not read here.

*Corrected 2026-12-04:* the frame's `format` is `RGBA` (Chromium's `ABGR`, §19.2), and `copyTo` with no format gave
`RGBA` on the phone, with an RGB format any of the four (M, §19). "Never the coded samples" holds at 10 bits; an 8-bit
full-range neutral-grey frame came back with R = G = B = its samples (M).

**`prefer-hardware` on Android is MediaCodec or nothing.** With `prefer-hardware` the broker's only factory is the
external (Mojo) one; `prefer-software` never creates it (S, `video_decoder_broker.cc:200–216`). Android's own
software AV1 codecs are left out for clear content unless `kAllowMediaCodecSoftwareDecoder`
(`FEATURE_DISABLED_BY_DEFAULT`, S, `media_switches.cc:1268–1269`; `media_codec_video_decoder.cc:86–98`), so a
`prefer-hardware` decoder on the phone is the device's hardware codec where one is listed (D).

## 13. Painting without a read-back

Today every view frame is copied out (`copyTo`, `client/decode/av1-webcodecs.js:137`) because the paint, the frame
check, `valueAt` and a decoded cache read samples. A software-decoded frame is already in memory, so that copy is a
memory copy; only a hardware frame makes it a GPU read-back (D). For a frame that stays on the GPU:

| | WebGL2 `texImage2D(VideoFrame)` | WebGPU `importExternalTexture` |
| --- | --- | --- |
| spec | `TexImageSource` includes `VideoFrame`; "the source image data is converted to the data type and format specified by the format and type arguments"; for DOM sources "commonly each channel's representation is an unsigned integer type of at least 8 bits" (S, WebGL 1.0 `texImage2D`, and WebGL 2.0's format table for `texImage2D`, at `39443210`) | "a sampleable 2D texture wrapping an external video frame" (S, WebGPU §6.4); colours of high bit depth "are preserved through color space conversion, with intermediate computations having at least the precision of the source" (S, §3.11) |
| Chromium 157/158 | GPU-to-GPU copies need an 8-bit source: "glCopyTextureCHROMIUM requires the source texture to be in 8-bit format. Converting 16-bits formatted source texture to 8-bits formatted texture will cause precision lost" (S, `webgl_rendering_context_base.cc:6640–6644`); the general path draws through `.format = GetN32FormatForCanvas()`, "N32 may be incorrect when drawing high bit depth frames" (S, `video_frame_image_util.cc:354–356`); a CPU `Y16` frame has its own path (`:6608`) | zero copy only for `NV12`, as `R8Unorm` and `RG8Unorm` planes (S, `external_texture_helper.cc:279–308` at 157); everything else is drawn into an N32 image: "High bit depth formats should also use F16, but do not yet." (S, `:401` at 157 and 158) |
| a 10-bit grey value reaches the shader as | 8 bits on the paths quoted; the YUV-plane upload into a half-float target (`CopyVideoFrameYUVDataToGLTexture`, `:6661`) was not traced to its intermediate's format: **unknown**, the probe's precision check (§17) | **8 bits** (D, from the two quotes); Chromium falls short of §3.11 here |
| on Android | the frame is already the external sampler's RGB, converted by the device (§12) | the same image, `ABGR`, not `NV12`: the N32 copy |

*Corrected in review:* the half-float upload (`CopyVideoFrameYUVDataToGLTexture`) is not a hardware frame's path.
It runs only `if (!media_video_frame->HasSharedImage() && …)`, for frames that "start on the CPU (e.g. video camera
frames)" (S, 157 `webgl_rendering_context_base.cc:6657–6661`). A hardware frame has a shared image and goes through
`CopySharedImageDirectlyToGLTexture` or `CopyVideoFrameTexturesToGLTextureViaIntermediateSI` (S, `:6672–6707`), whose
precision was not traced. The cell stays **unknown**, for those two calls. It decides nothing for the view: WebGL's
YUV-to-RGB conversion is unspecified ("The precise conversions may be specific to both the browser and file type", S,
WebGL 1.0 §Pixel Storage Parameters, `UNPACK_COLORSPACE_CONVERSION_WEBGL`), so no texture it fills can be checked
against a digest (§18.2).

*Corrected 2026-12-04:* "8 bits" in the WebGL2 column is measured wrong on the phone: a 10-bit hardware frame
uploaded by `texImage2D(VideoFrame)` into `RGBA16F` reached the shader with 1024 distinct values, none exact, at most
2.61 codes off; into `RGBA32F` it gave 255, and WebGPU 261 (M, §19). Android's frame is sampled through an external
sampler, so which of the calls above ran there is **not traced**. It still decides nothing for the view's check.

**The window table (VOI)** maps a sample of D bits through the window to a display level. On 8 bits of a 10-bit
view, a window narrower than 1024 codes repeats display levels four codes at a time (D): a narrow window shows
steps a 10-bit view would not. A window table is a texture lookup either way, so the shader is not the obstacle;
the precision of the value it receives is.

**The reconstruction digest and `valueAt` without a read-back.** The digest is XXH3-64 over the decoded samples as
stored (two bytes a sample above 8 bits). A GPU could compute it only from a texture that holds those samples
exactly; no path above gives a 10-bit hardware frame's samples to a shader exactly (D). `valueAt` reads one sample:
`copyTo` takes a `rect` (S, WebCodecs §9.4 `VideoFrameCopyToOptions`), a cheap read of a few samples, but it
refuses a `P010` frame as the whole does (§12). So a hardware 10-bit frame can be painted (at 8 bits) but neither
checked nor sampled; the client's rule for an unchecked view frame applies to it.

*Corrected 2026-12-04:* "at 8 bits" holds for WebGPU; WebGL2 painted the phone's 10-bit hardware frame with 1024
levels, none exact (M, §19). Neither checked nor sampled stands.

## 14. Coded forms that reach hardware

* **4:2:0 with neutral chroma at 8 bits** (GREY420, `ingest.py --grey8 420`, built, not adopted): +0.20–0.23 %
  bytes (≈ 100–140 B a frame) on the two 8-bit grey series, lossless (M, row GREY420,
  [`../av1/payload-format.md`](../av1/payload-format.md) §8-bit grey as 4:2:0). For the lossy view the cost is
  **not measured**: the chroma planes are constant, so a small cost is expected (D), not shown. The client already
  takes it (`g8f`, `client/decode/av1-payload.js:172`, and its neutral-chroma check, `av1-webcodecs.js:146`).
* **4:2:0 with neutral chroma at 10 bits:** not built (`--grey8` is 8-bit only). It would reach every desktop
  hardware decoder of Main 10, then fail at gate 3 (`P010`) on desktop and come back as RGB on Android (§12). Building
  it changes no browser verdict today (D).
* **Which decoders take 4:0:0,** by vendor documentation: NVDEC (`mono_chrome` in `CUVIDAV1PICPARAMS`, FFmpeg's
  routing, §5); AMD's firmware receives the flag (§5); Vulkan Video has
  `VK_VIDEO_CHROMA_SUBSAMPLING_MONOCHROME_BIT_KHR`, per driver (§5). Intel's media-driver lists no 4:0:0 output
  (§5). Android's API has no way to say (§12). Apple publishes no AV1 profile list (§15). No other vendor document
  read here names AV1 monochrome.

## 15. Phones, native, and beyond AV1

**Android SoCs with a hardware AV1 decoder, by their vendors' documents:**

| SoC | the vendor's words | AV1 4:0:0 / 10-bit |
| --- | --- | --- |
| Snapdragon 8 Gen 2 (Galaxy S23; part SM8550-AC per the current brief's "Part Number: SM8550-AB, SM8550-AC2") | both product-brief revisions: "Hardware-accelerated H.265 and VP9 decoder" — **no AV1** (S, Qualcomm briefs 2022-11-12 and 2024-11-19); press coverage of Qualcomm's launch release reports AV1 decode up to 8K60, but the release itself was not read | not documented |
| Snapdragon 8 Elite (SM8750-3-AB) | "Hardware-accelerated H.265, VP9, AV1 decoder" (S, Qualcomm brief 2025-02-14) | not documented |
| Dimensity 9200 | "Video Playback H.264 HEVC Vp-9 AV1" (S, MediaTek product page) | not documented |
| Apple A17 Pro, M3 and later | "a dedicated AV1 decoder" (S, Apple newsroom, §5) | not published |

*Corrected in review:* Qualcomm's release of 2022-11-15 is script-only at qualcomm.com and was not read there. Its
republication attributed to Qualcomm (edge-ai-vision.com, "Nov 15, 2022") says: "This is also the first Snapdragon to
include an AV1 codec with support for video playback up to 8K HDR at 60 frames per second." That is a copy, not the
official page, and it contradicts both briefs. Nor does a Samsung source read here say which SoC the Galaxy S23 uses:
"Galaxy S23 = Snapdragon 8 Gen 2 (SM8550-AC)" is **unsourced**. The device answers both (§17: `chrome://gpu`, the codec name).

So **whether the Galaxy S23 decodes AV1 in hardware is not settled by its vendor's own brief**, which lists none;
ScientiaMobile counted the Snapdragon 8 Gen 2 among AV1 decoders (§7). The phone answers it (§17). No vendor
document read lists AV1 4:0:0 or a Codec2 component's layouts. Android's CDD requires an AV1 decoder for every
handheld, software allowed, and Main 10 in hardware only at media performance class V (§5.3).

*Corrected 2026-12-04:* settled by the phone. The Galaxy S23 run here (`SM-S911B`) lists `c2.qti.av1.decoder`,
96 × 96 to 8192 × 8192, and allocated it for every 256 × 256 `prefer-hardware` unit; it decodes 4:2:0 at 8 and 10
bits and fails 4:0:0 at flush (M, §19). Its decoders are Qualcomm's (`c2.qti`, `OMX.qcom`, M); the chip's part number
was not read from the device, so "Snapdragon 8 Gen 2" stays the press release's.

**iOS.** Hardware AV1 reaches Safari's `<video>` only (§4.3); WebCodecs AV1 is off by default and is software when
on (re-checked at WebKit `b4291f79`, §4.3). Apple documents `VTIsHardwareDecodeSupported(_:)`: "Returns a Boolean
value that indicates whether the current system supports hardware decode for the specified codec" (S, Apple
developer documentation), and `kCMVideoCodecType_AV1` exists, but no AV1 profile, layout or depth list was found.
The 10-bit output format `kCVPixelFormatType_420YpCbCr10BiPlanarFullRange` exists (S); that it is AV1's output is
not documented (D, unverified).

*Corrected 2026-12-04:* "off by default and is software when on" holds only on an iPhone with no AV1 decoder. Where
the device has one, WebKit turns WebCodecs AV1 on for every page and decodes it in hardware through VideoToolbox, as
§4.3's correction and §19.2 say (S, WebKit `5dbb0d4dcc9b`; Safari 17.5's notes: "Added support for WebCodecs AV1 when
an AV1 hardware decoder is available"). Its 10-bit frame's `format` is null there too; the 4:0:0 view in hardware is
not known.

**Native, §5 confirmed for the view** with one addition: every API there returns the decoder's own planes, so a
native viewer keeps 10 bits and can compute the reconstruction digest and `valueAt` from them (D). Android's
`ImageFormat.YCBCR_P010`: "Each sample is represented by a 16-bit little-endian value, with the lower 6 bits set to
zero" (S, `ImageFormat`, API 31), and `CodecCapabilities.COLOR_FormatYUVP010`, "10 MSB of actual data" (S, API 33).
Android also keeps `COLOR_FormatL8`, "8 bits per pixel Y color format" (S, API 16); no AV1 codec is documented to
output it. The 4:0:0 limit of §5 is unchanged: a native viewer on Android would need GREY420's form or a codec that
honours Main's monochrome.

**Beyond AV1, named only** (decode is the phone's bound): nvJPEG2000, CUDA compute, HT code-blocks only (§6);
row FASTHTJ2K's WebGPU block decoder ([`README.md`](README.md) §Faster HTJ2K in the browser). No phone GPU HTJ2K
decoder was found in a vendor document. Not evaluated.

## 16. What the sources decide

| path | stream form | decodes in hardware? | painted without read-back at full precision? | samples read back? |
| --- | --- | --- | --- | --- |
| Chrome Android (157) WebCodecs `prefer-hardware` | 8/10-bit 4:0:0 (as coded) | the device codec's; not refused by Chromium; unknown | no: RGB, 8 bits | no: `BGRX`, converted |
| Chrome Android (157) | 8-bit 4:2:0 neutral (GREY420) | yes where an AV1 codec is listed | 8-bit RGB, converted | no: `BGRX` |
| Chrome Android (157) | 10-bit 4:2:0 neutral (not built) | yes where Main 10 is listed | no: 8-bit RGB | no |
| Chrome desktop (157/158) | 8/10-bit 4:0:0 | **no**: refused at gate 2 | — | — |
| Chrome desktop | 8-bit 4:2:0 neutral | yes where Main is advertised | 8 bits is full precision: yes, `NV12` zero copy (WebGPU) | yes, `NV12` plane copy |
| Chrome desktop | 10-bit 4:2:0 neutral | yes | no: 8 bits (WebGPU); WebGL unknown | no: `P010` has no format |
| Firefox | any | remote frames come back `BGRX` | — | 8-bit RGB only |
| Safari | any | `<video>` only | — | no planes |
| native (VideoToolbox, MediaCodec, VA-API, NVDEC, D3D12, Vulkan) | 4:2:0 at 8/10 bits; 4:0:0 where §5 shows | per §5 | yes, own planes | yes |
| any browser, software (today) | as coded | — | the copy is a memory copy | yes |

*Corrected in review (amendment 1):* the view is checked in production, so "painted without read-back" serves
nothing unless the samples also reach an XXH3. Only two rows reach one: desktop Chromium's 8-bit GREY420 (`NV12`
plane copy) and native. Every other row is a display path (§18.1).

**Decided by the sources alone:**

* No browser hardware path serves the optimal-quality view at 10 bits with its digest and `valueAt`; on the phone
  none serves it at any depth with them. A hardware path in a browser is a display path for this view (§2's
  definition), not a checked one.
* `isConfigSupported` with `prefer-hardware` cannot tell whether the view's layout decodes, on Android or desktop:
  it matches profile and size (§12). Only a decoded unit can.
* On desktop, GREY420 at 8 bits is the one exact hardware form; it would serve an 8-bit view only.

**Not decided:** whether the Galaxy S23 has a hardware AV1 decoder at all (its vendor's brief says no; §15);
whether its codec decodes 4:0:0; WebGL's precision on the half-float YUV upload; whether hardware decode is faster
than software once a hardware path is chosen. Any choice between an 8-bit hardware view and the 10-bit software one
is the owner's.

*Corrected 2026-12-04:* the phone settled two: the S23 decodes AV1 in hardware, and its codec does not decode 4:0:0
(M, §19). Speed at a view's size is still not decided.

*Corrected 2026-12-06:* the table's "no: 8-bit RGB" for a 10-bit 4:2:0 frame on Chrome Android holds for `copyTo` and for
WebGL2 into `RGBA32F` (255 levels); WebGL2 into `RGBA16F` kept 1 024, none exact (M, §19.1). "WebGL's precision on the
half-float YUV upload" is answered for one phone at 256 × 256: more than 8 bits, not exact; why, from Chromium's source, §21.1.

## 17. A device probe for the phone round

Exploratory, deciding nothing (the phone round's cell 3). On the phone and, where the round has one, a desktop GPU.
Each probe is one tiny lossless unit with its sequence header, configured with the codec string the client derives
from it (`codecString`, `client/decode/av1-payload.js:161`), decoded once:

| probe | unit | configs |
| --- | --- | --- |
| `g8` | 8-bit 4:0:0, Main | `prefer-hardware`, then `prefer-software` as the control |
| `g10` | 10-bit 4:0:0, Main | the same |
| `g8f` | 8-bit 4:2:0, mid-grey chroma, full range (GREY420) | the same |
| `g10f` | 10-bit 4:2:0, mid-grey chroma (needs a lab-only unit: `--grey8` is 8-bit) | the same |
| `ramp10` | 10-bit 4:2:0 neutral, luma a ramp over 0…1023 (lab-only) | `prefer-hardware`, for the precision check |

Each at the existing 16 × 16 (`av1-probe.js`) and at 256 × 256, since a device codec lists a minimum coded size and
`isConfigSupported` refuses below it (§12, `coded_size_min`).

**Record, per probe and config:** `isConfigSupported`'s `supported`; the decode's outcome (a frame, or the error's
name and message); the frame's `format`; `copyTo`'s layout or its exception; the samples against the unit's source
(exact or not); `chrome://media-internals`' decoder name for the player (MediaCodec or a software decoder) and
`chrome://gpu`'s "Video Acceleration Information" list; and for `ramp10` the count of distinct values read back
from a WebGL2 `RGBA16F` texture filled by `texImage2D(VideoFrame)` and from a WebGPU pass sampling
`importExternalTexture` into an `rgba16float` target: more than 256 distinct values means more than 8 bits reached
the shader. **Predictions** (from §12–§13): on the phone, `g8f` and `g10f` decode in hardware if an AV1 codec is
listed, and come back `BGRX`; `g8` and `g10` unknown; `ramp10` at most 256 values on both APIs. On desktop Chromium,
`g8` and `g10` fail on their first chunk; `g8f` comes back `NV12` exact; `g10f` throws at `copyTo`; `ramp10` 256
values through WebGPU, WebGL unknown.

*Run 2026-11-22 on the phone* (§19): the 4:2:0 forms decoded in hardware, as predicted; they came back `RGBA`, not
`BGRX`; `g8` and `g10` failed at flush; `ramp10` gave 1024 values on WebGL2's `RGBA16F`, 261 on WebGPU. The desktop
half was not run.

## 18. Review, 2026-11-14

*Queue row HW-DECODE-DEEP-REVIEW, a session that wrote none of §11–§17. Theory and sources only; nothing run on a
device or a GPU.*

### 18.0 The sources, sampled

15 of the 39 quoted claims in §11–§17 and their corrections, drawn with Python's `random.Random(20261114).sample`,
each fetched again from its pinned revision and read at its lines:

| # | claim | source as pinned | holds |
| --- | --- | --- | --- |
| 2 | "Only YUV 4:2:0 and YUV 4:4:4 are supported", `return kDecodeError` | 158.0.8127.36 `media/gpu/av1_decoder.cc:389–392` (`fb902c60ef53`) | yes |
| 5 | `result.subsampling = VideoChromaSampling::k400` | 157.0.8103.79 `media/base/video_codec_string_parsers.cc:357–359` (`a5df66a60183`) | yes |
| 8 | `name: "WebCodecsHBDFormats", status: "stable"` | 141.0.7390.37 `runtime_enabled_features.json5:5540–5541` (`645f5b7eaba4`) | yes |
| 9 | `VideoPixelFormat` has no `P010` | W3C WebCodecs WD 9 November 2026, §9.8 (`0fa152953edb`) | yes |
| 14 | "Externally-sampled frames can be read back as YUV (NV12/I420) or RGB", else `PIXEL_FORMAT_XRGB` | 157 `webcodecs/video_frame.cc:465–476` (`28e41e741719`) | yes |
| 15 | `kMediaCodecBlockModelOutput`, `FEATURE_DISABLED_BY_DEFAULT` | 157 `media/base/media_switches.cc:1303` (`08f2faab9844`) | yes |
| 16 | `prefer-hardware` keeps only the external factory | 157 `video_decoder_broker.cc:200–216` (`88b37012a004`) | yes |
| 24 | "N32 may be incorrect when drawing high bit depth frames" | 157 `video_frame_image_util.cc:354–356` (`f1b93846c0b4`) | yes |
| 26 | "High bit depth formats should also use F16, but do not yet." | 157 and 158 `external_texture_helper.cc:401` (`cec4fc80a2cc`, `2e1f8985b250`) | yes |
| 28 | "Hardware-accelerated H.265 and VP9 decoder"; "Part Number: SM8550-AB, SM8550-AC2" | Qualcomm Snapdragon 8 Gen 2 brief, modified 2024-11-19 (`493f0b17eba3`) | yes |
| 31 | "Returns a Boolean value that indicates whether the current system supports hardware decode for the specified codec." | Apple documentation JSON, `VTIsHardwareDecodeSupported(_:)` (`68a68a5f9b48`) | yes |
| 32 | "Each sample is represented by a 16-bit little-endian value, with the lower 6 bits set to zero" | Android `ImageFormat.YCBCR_P010`, "Last updated 2026-08-03 UTC" | yes; the page's hash is now `02d403da66e9` |
| 33 | `COLOR_FormatYUVP010`, "10 MSB of actual data", API 33 | Android `MediaCodecInfo.CodecCapabilities`, the same date | yes; hash now `b219fa52a8b7` |
| 36 | "This process only reads a remote image back as RGB." | Gecko `c72617c01649` `dom/media/ImagePixelFormat.cpp:145` (`7de5cba7d740`) | yes |
| 39 | 157.0.8103.79 the newest 157, 158.0.8127.36 stable, on Android | chromiumdash `fetch_releases?channel=Stable&platform=Android` | yes |

15 of 15 hold. Every Chromium, Gecko, W3C, Qualcomm and Apple copy has the pinned hash. Android's reference pages
changed bytes under the same "Last updated" date (a page template, presumably; the quoted text is unchanged).

### 18.1 Amendment 1: every frame checked, so how do the samples reach an XXH3?

The reconstruction digest is XXH3-64 over the decoded samples as stored (§13). For each path:

| path | how the decoder's samples could reach an XXH3 | checked? |
| --- | --- | --- |
| desktop Chromium, 8-bit 4:2:0 (GREY420) | `copyTo()` with no `format` on an `NV12` frame: a plane copy (§12, gate 3) | **yes**, after a GPU read-back; 8 bits only |
| desktop Chromium, 10-bit 4:2:0 | none: `P010` has no `VideoPixelFormat`, so `format` is null and `copyTo` throws; an explicit `format` other than RGB throws too (§18.2 b) | **no** |
| desktop Chromium, 4:0:0 | refused before decode (gate 2) | — |
| Chrome Android, any form | none: the frame is `ABGR` behind an external sampler; `copyTo` gives `BGRX`, the device's conversion (§12) | **no** |
| a shader hashing a texture (WebGL2, WebGPU) | only over a converted RGB picture, whose conversion no spec defines (§18.2 a), and at 8 bits on every path traced (§13) | **no**: not the samples, not predictable |
| Firefox | remote frames come back `BGRX` (§4.2) | **no** |
| Safari | `<video>` only; no planes (§4.3) | **no** |
| native (VideoToolbox, MediaCodec, VA-API, NVDEC, D3D12, Vulkan) | the decoder's own planes, hashed by the application (§5, §15) | **yes** |
| any browser, software (today) | `copyTo` of a frame in memory | **yes** (today's check) |

**So a browser hardware path serves the checked view only as desktop Chromium's 8-bit GREY420.** On the phone,
none does at any depth; at 10 bits, none does in any browser (S for each step, as cited; D for the table).

### 18.2 Amendment 10, re-verified

**(a) Can a hash on the GPU of a converted texture be checked against a digest predicted at ingest?** No: every
browser conversion from the decoder's YUV to what a page or shader sees is left to the implementation.

* WebCodecs, `copyTo` with an RGB `format`: the *Convert to RGB frame* algorithm makes "a new media resource
  containing the result of conversion of media resource referenced by frame's [[resource reference]] into a color
  space and pixel format specified by [[color space]] and [[format]] respectively" (S, W3C WebCodecs WD 9 November
  2026, §9.4.6). It names no matrix, range handling or rounding. Chromium's `ConvertAndCopyToRGB` (157
  `video_frame.cc:1274`) is one implementation of it.
* WebGPU, `importExternalTexture`: "The underlying representation of an external texture is unobservable (except
  for precise sampling behavior)", and "The configuration used internally by an implementation may be inconsistent
  across time, systems, user agents, media sources, or even frames within a single video source" (S, W3C WebGPU CRD
  15 September 2026, §6.4); "the result is in the color space set by colorSpace", and "It is
  implementation-dependent whether, for any given external texture, the sampler (and filtering) is applied before or
  after conversion" (S, the same, §6.5 Sampling External Texture Bindings).
* WebGL, `texImage2D(VideoFrame)`: "The precise conversions may be specific to both the browser and file type. If set
  to NONE, no colorspace conversion is applied, other than conversion to RGBA. (For example, a rec709 YUV video is
  still converted to rec709 RGB data …)" (S, WebGL 1.0 at `39443210`, §Pixel Storage Parameters, which WebGL 2.0
  inherits).

So a digest of a converted picture would be per engine, GPU, driver and even frame; it cannot be predicted at ingest,
and it would cover RGB at 8 bits a channel, not the 10-bit samples (D). **Verified**, with one exception the claim
missed: desktop Chromium's `NV12` plane copy, which is not a conversion (§18.1).

**(b) "How can the only mechanism to take out a frame from WebCodecs not support its output format?"** By the spec,
a frame leaves as its samples only in its own `format`; any explicit `format` must be RGB. *Parse
VideoFrameCopyToOptions*: "If options.format does not exist, assign [[format]] to format. Otherwise, if
options.format is equal to one of RGBA, RGBX, BGRA, BGRX, then assign options.format to format, otherwise return
NotSupportedError" (S, WebCodecs WD 9 November 2026, §9.4.6). And `format` "will be null whenever the underlying
format does not map" (§9.4.1), and copyTo rejects when "[[format]] is null and options.format does not exist"
(§9.4.5). So `copyTo({format: "I420P10"})` from a `P010` frame, a lossless re-layout, is **not specified**: the spec
returns `NotSupportedError`. Chromium 157 and 158 implement the same rule: "copyTo() doesn't support explicit copy to
non-RGB formats. Remove format parameter to use VideoFrame's pixel format." (S, `webcodecs/video_frame.cc:513–518`
at 157, `:509` at 158). **Verified**: a `P010` frame leaves only as an RGB picture, never as its samples.

### 18.3 Amendment 2: why `prefer-software`

`git log -S prefer-software --all` puts its first product use in row WCDEC, `5810acc8` (2026-10-03): `vd.configure({
codec: "av01.0.04M.10", hardwareAcceleration: "prefer-software" })` in `client/downloader/decode-av1-webcodecs.js`.
That commit's docs (`docs/decode/README.md`, `docs/av1/adr-unit.md`, `docs/av1/README.md`, the downloader's README)
say nothing about the choice, and no later doc gives a reason: `payload-format.md` §Decoder choice and `av1/README.md`
§Phones state it as a fact. **No reason is recorded: a documentation finding.** What the record of that date does
hold: row WCAP (`58bcd246`, the same day) proved exactness only in software, with "`prefer-hardware` is unsupported
for every config here (no GPU)" (`docs/decode/README.md` §WCAP), and the view was then lossless, so an unproven
hardware path risked the exactness rule (D, a reading, not a recorded reason).

**Does it still hold?** The view is now lossy and checked by its reconstruction digest, so a hardware decoder would
not have to be lossless-exact; it would have to give the decoded samples back for the digest. §18.1 shows that only
desktop Chromium's 8-bit GREY420 does. With `no-preference` a 4:0:0 view on desktop fails on its first chunk (gate 2)
and on Android comes back unchecked as RGB (§12). So **today's sources still support `prefer-software` for the view
as coded**, now for a reason that should be written beside the line: no hardware path returns the view's samples for
its check. The parameter is a hint ("User Agents may ignore … for any reason", S, WebCodecs §7.9, as quoted in
`payload-format.md`), so the decoder Chrome took must be recorded, never assumed (`docs/client/design.md` §Open).

### 18.4 Amendment 3: 4:2:0 grey for hardware, re-judged

GREY420 was rejected on Chromium's software decode alone: "Chromium's total time is not unchanged — it is slower by
the bytes on every cell and by 3.4 % where its decode is the clock" ([`../av1/payload-format.md`](../av1/payload-format.md)
§8-bit grey as 4:2:0, not adopted, row GREY420). For hardware:

* **8 bits, desktop Chromium:** the one browser form a hardware decoder takes and gives back as samples (`NV12`,
  §18.1), so the one browser hardware path that could serve a checked view, an 8-bit one. Its byte cost on the lossy
  view is not measured (§14); its hardware decode time, and whether the `NV12` read-back is cheaper than software
  decode, wait on a desktop GPU (the owner's machine).
* **8 bits, Android:** decodes where a codec is listed, comes back `BGRX`: unchecked, so it does not serve.
* **10 bits, every browser:** Main 10 decoders take it, and no browser gives a 10-bit hardware frame's samples back
  (`P010`, §18.2 b): it does not serve. Building it (`--grey8` is 8-bit only) changes no browser verdict.
* **Native, 8 and 10 bits:** every API returns the planes (§5); GREY420 is the form every decoder there takes, where
  4:0:0 is shown only on NVDEC. The reason to revisit it is native, as §8 said.

So the re-judgement moves GREY420 from "rejected" to "the browser's only checkable hardware form, 8-bit, desktop
Chromium, unmeasured on hardware", and adds nothing at 10 bits or on the phone. Whether an 8-bit view is acceptable is
DEPTH8-THEORY's question and the owner's.

### 18.5 Amendment 4: claims sourced as written

§11–§17 quote their sources, with three gaps, now closed or marked: WebGL's precision cell named a path hardware frames
never take (corrected in §13); the Galaxy S23's SoC was unsourced, and Qualcomm's release was not read (marked in
§15); §16's "painted without read-back" column read as serving the view without its check (noted in §16). The
`kMediaCodecBlockModelOutput` line now reads in full: "Enables output-side block model (OutputFrame) on supported
devices", disabled by default (S, 157 `media_switches.cc:1302–1303`). It is off, so it changes nothing today.

### 18.6 For the owner: what the sources settle, what only a device can

**Settled by the sources:**

* No browser hardware path returns a 10-bit frame's samples, so none can serve the checked 10-bit view. On Android
  none returns samples at any depth (§18.1, §18.2).
* No spec defines a browser's YUV-to-RGB conversion, so a GPU hash of a converted texture cannot be checked against an
  ingest digest (§18.2 a). `copyTo` to `I420P10` from `P010` is neither specified nor implemented (§18.2 b).
* `isConfigSupported(prefer-hardware)` matches profile and size, never layout (§12).
* `prefer-software` was set with no recorded reason; today's sources support it for the view as coded (§18.3).

**Only a device run can settle** (the probe, §17): whether the Galaxy S23 has a hardware AV1 decoder at all (its
brief says no, a republished release says yes, §15); whether its codec takes 4:0:0; whether desktop Chromium's
GREY420 `NV12` read-back is exact and faster than software; the precision of WebGL's shared-image copies (§13).

*Corrected 2026-12-04:* the phone answered the first two (a hardware decoder, no 4:0:0) and part of the last (more
than 8 bits on one WebGL2 path, none exact) (M, §19). The desktop questions remain.

**The owner's:** whether an 8-bit view (GREY420 on desktop, checked) or an unchecked hardware view is ever acceptable
beside the 10-bit software one; and the line beside `prefer-software` that records its reason.

## 19. The phone's probe, 2026-11-22

*Measured, one row, by the phone round of 2026-11-22 (its hardware-decode probe, exploratory); read in
`claude/phone-run-2:docs/phone-rows/next-round-results.md`, the probe's section, and its review, brought here 2026-12-04
with the sources it contradicts re-read. Rows: [`hardware-probe/2026-11-22.json`](hardware-probe/2026-11-22.json),
stripped from that branch's `raw/2026-11-22/probe/rows/rows-2026-11-22.jsonl` (the link, the dials and the battery
dropped; each plane's comparison kept as counts).*

**Fixtures and limits.** One Galaxy S23 (`SM-S911B`), Android 16, Chrome 157.0.8103.78, strong Wi-Fi; §17's nine
lossless units (`g8`, `g10`, `g8f`, `g10f` at 16 × 16 and 256 × 256, `ramp10` at 256 × 256), four decodes each, under
`no-preference`, `prefer-hardware` and `prefer-software`. Nothing at a view's size, no desktop GPU, no other phone.

### 19.1 What came back

| unit | `prefer-hardware`, 16 × 16 | `prefer-hardware`, 256 × 256 | `no-preference`, `prefer-software` |
| --- | --- | --- | --- |
| `g8`, `g10` (4:0:0) | `isConfigSupported` false; `OperationError` | supported; `EncodingError` "Error during flush." | `I420` / `I420P10`, exact |
| `g8f` (8-bit 4:2:0, neutral chroma, full range) | the same refusal | `RGBA`, R = G = B = the luma, 65 536 of 65 536 exact | `I420`, exact |
| `g10f`, `ramp10` (10-bit, the same form) | the same refusal (`ramp10` has no 16 × 16 unit) | `RGBA`, 8 bits a channel, off by one on 19 480–49 002 of 65 536 samples a channel | `I420P10`, exact |

* The decoder: `logcat` names `c2.qti.av1.decoder` on 302 lines during the probe; the device's codec list declares it
  96 × 96 to 8192 × 8192, 138 240 blocks, performance points to 7680 × 4320 at 60. The 16 × 16 refusal is that
  minimum. `dbts_b1`'s 2560 × 3328 (33 280 blocks) is inside it: declared, not decoded.
* `copyTo` of a hardware frame gives `RGBA`, `RGBX`, `BGRA` and `BGRX` alike; any other `format` throws "copyTo()
  doesn't support explicit copy to non-RGB formats."
* Painted, `ramp10` from the hardware frame: WebGL2 into `RGBA16F`, **1024 distinct values**, 0 of 65 536 exact, at
  most 2.61 codes off; into `RGBA32F` 255 values (896 exact, 4.53 off); WebGPU 261 (3 968 exact, 4.33 off). The 8-bit
  `g8f` frame painted exact on all three.
* At 256 × 256 the first hardware decode took 36.09–45.51 ms, the next three 5.50–8.26 ms: the first is a start-up
  cost, not a frame's. Software, under `no-preference` and `prefer-software`, took 1.99–7.80 ms a decode at 256 × 256
  and 1.19–8.76 ms at every size, first decodes included.

§17's predictions: hardware decodes the 4:2:0 forms, **held**; "come back `BGRX`", **missed** (`RGBA`); `g8` and
`g10` unknown, **they fail at flush**; "at most 256 values on both APIs", **missed** on WebGL2's `RGBA16F` path.

### 19.2 Why, from the sources (read 2026-12-04)

* **`RGBA`, not `BGRX`.** Chromium's `PIXEL_FORMAT_ABGR` is WebCodecs' `RGBA`: `case V8VideoPixelFormat::Enum::kRGBA:
  return media::PIXEL_FORMAT_ABGR;` (S, 157.0.8103.79 `third_party/blink/renderer/modules/webcodecs/video_frame.cc:117–118`,
  `28e41e741719`). §12 read the wrapping right and its name wrong.
* **8 bits exact.** A full-range frame whose chroma is neutral converts to R = G = B = Y under any YCbCr matrix,
  rounding aside (D); the phone's conversion kept every 8-bit value. That is a property of this form, not a read-back
  of the samples: at 10 bits the same conversion rounds to 8 and misses (M).
* **More than 8 bits in WebGL2.** `hardware-10bit.md` §6 traced Chromium's upload calls to 8-bit copies; 1024 levels
  on `RGBA16F` say this phone's path kept more (M). Which call ran, and whether the external sampler's conversion
  happens in the shader at float precision, is **not traced** (D, a reading).
* **Chrome on a Mac, 10 bits.** For a 10-bit 4:2:0 stream Chromium asks VideoToolbox for
  `kCVPixelFormatType_420YpCbCr10BiPlanarVideoRange` (S, `media/gpu/mac/video_toolbox_decompression_session_manager.mm:249–251`,
  `794698297710`); its IOSurface is `viz::MultiPlaneFormat::kP010` (S, `ui/gfx/mac/io_surface.cc:221–233`, `d8958499e535`),
  which becomes `PIXEL_FORMAT_P010LE` (S, `media/base/format_utils.cc:40–41`, `f4e2001a8f9e`): no WebCodecs format,
  so `format` is null (§12). The AV1 path sends the stream's depth to the session (S,
  `media/gpu/mac/video_toolbox_av1_accelerator.cc:250–253`, `39353c2bc63a`). All at 157.0.8103.79.
* **Safari.** WebKit turns WebCodecs AV1 on for every page once an AV1 hardware decoder exists:
  `void LibWebRTCCodecs::setHasAV1HardwareDecoder(bool hasAV1HardwareDecoder)` … `settings.setWebCodecsAV1Enabled(true);`,
  and routes `av01.` to the GPU process only `if (hasAV1HardwareDecoder())` (S, WebKit `5dbb0d4dcc9b`,
  `Source/WebKit/WebProcess/GPU/webrtc/LibWebRTCCodecs.cpp:117–120, 130–143`, `2412145a86e8`); [`browser.md`](browser.md) §WebKit holds
  the rest.
* **Firefox from 160.** Bug 2071132, "VideoFrame.format reports I420 for 10-bit planar frames and BGRA for frames created
  from a video element": `RESOLVED FIXED`, `cf_status_firefox160: fixed` (S, bugzilla REST, read 2026-12-04). Bug
  1969762, "VideoFrame.format reports BGRX for remote-decoded frames and copyTo cannot return YUV planes (Chrome returns
  I420)": `ASSIGNED` (S, the same). So a frame decoded to CPU planes reports its depth from 160, and a frame handed over
  as a texture, a hardware one included, is still `BGRX` (D). Not run on 160.

## 20. The DBT view in a phone's hardware decoder, 2026-12-06

*Theory and one bytes cell, 2026-12-06: nothing built in the
product, nothing run on a phone. Labels as above, plus **T** theory (reasoning no source or row here checks). The view is a
preview under window and level, never the exact form, which is HTJ2K (the owner, 2026-12-06).*

**The question.** Can a DBT series' AV1 view be decoded by a phone's hardware decoder, and what would it cost? Worked on
`dbts_b1` (2560 × 3328, 50 frames, 10-bit stored, 0…1023), the one volume about twice a phone screen, whose view today is
10-bit 4:0:0 at Q 8, G 1 or G 8 (`scripts/demo-series.sh`).

**In one paragraph.** It could be, on a phone whose codec takes level 5 and with a different coded form, and it would give
up what makes the view checkable and its window deep. Hardware takes 4:2:0, and the view is 4:0:0, which the Galaxy S23's
decoder refused at flush (M, §19); recoded as 4:2:0 with neutral chroma at 10 bits it costs no more bytes and no quality
(−0.04 % to −0.001 %, median PSNR within 0.004 dB; M, §20.4). The frame is level 5.x, which Android does not promise and Google's Tensor refuses (S, D, §20.2). What
comes back is an 8-bit `RGBA` frame, off by one on 30–75 % of samples at 10 bits (M, 256 × 256), so the digest cannot be
checked and, read back by `copyTo`, a narrow window shows about a quarter of its levels (D, §20.3); drawn straight by WebGL2
into a half-float texture the same frame kept all 1 024 levels, none exact (M, §19.1; why, §21.1). What it could gain is decode rate: the phone's three
software decoders give about 17–25 view frames a second together (D from 122–178 ms a frame each, M); the S23's codec declares
about 234 a second at this size and level 5.0's floor is 32, so ×1.3 to ×14 (D from declarations, not a decode, §20.3). How long
one frame takes in hardware is not known. At 256 × 256 hardware was not faster than software a frame (M).
Energy: not known. Nothing here changes the product; the phone cell of §20.5 is what would.

### 20.1 The form hardware takes

* **4:2:0, not 4:0:0.** Android's codec API names AV1's profiles only as 4:2:0: `AV1ProfileMain8` "AV1 Main profile 4:2:0
  8-bit", `AV1ProfileMain10` "AV1 Main profile 4:2:0 10-bit" (S, `MediaCodecInfo.java`, §20.6). AV1 itself puts monochrome in
  Main: "The Main profile supports YUV 4:2:0 or monochrome bitstreams with bit depth equal to 8 or 10" (S, AV1 Annex A).
  So a phone's codec may take 4:0:0, and nothing in Android's API can say whether it does; the S23's did not (M, §19).
* **So the view would be recoded as 4:2:0 with neutral chroma at 10 bits**, the ingest's 8-bit grey form taken to the view's depth. The
  ingest writes 4:2:0 for 8-bit grey only (`--grey8 420`; a 10-bit series stays 4:0:0, `lossy_test.py` on `claude/us-element`).
  §20.4 codes it in the lab.
* **8 or 10 bits.** Both are Main (S, above). An 8-bit 4:2:0 view of a 10-bit series would read back exact on the S23 (R = G
  = B = Y, M at 256 × 256, §19) and so could be checked, at the price of the 10-bit window before it is ever coded (T; not
  coded here).

### 20.2 The size against AV1's levels and Android's limits

* **Level 5.x.** 2560 × 3328 is 8 519 680 samples. Level 4.1 allows 2 359 296; level 5.0 allows "MaxPicSize 8912896,
  MaxHSize 8192, MaxVSize 4352" (S, AV1 Annex A's table), under "UpscaledWidth * FrameHeight is less than or equal to
  MaxPicSize" (S, the same annex). So `dbts_b1`'s view is level 5.0 at the least (D), as `av1-chips.md` §3 found for 8 of 19
  volumes.
* **What Android reports.** Android maps `AV1Level5` to `SR = 273715200; FS = 8912896; BR = 30000; D = 8192` (S,
  `MediaCodecInfo.java`), the spec's numbers, and answers a size with `isSizeSupported(int width, int height)` ("Returns
  whether a given video size … is supported", S). On the S23 the codec list declares `c2.qti.av1.decoder` from 96 × 96 to
  8192 × 8192, 138 240 blocks, performance points to 7680 × 4320 at 60 (M, §19): `dbts_b1`'s 33 280 blocks of 16 × 16 are
  inside (D). Declared, not decoded.
* **Not every phone.** Google's Tensor (Pixel 6–9) declares 3840 × 2160 and 32 400 blocks, so `dbts_b1` (short side 2560,
  33 280 blocks) is refused whole (S, D, `av1-chips.md` §3). Android's CDD asks a hardware AV1 decoder for 1080p, and of
  media performance class V "Main 10, Level 4.1" (S, `av1-chips.md` §1): level 5 is nowhere promised (D).
* **Chromium checks both before it picks the codec**: `SelectMediaCodec` skips a decoder when "config.level() >
  info.level" or the frame exceeds `coded_size_max` (S, `av1-chips.md` §3, Chromium `main`, not Chrome 157's tag). So the
  codec string must carry the stream's level, 5.x (D).

### 20.3 What comes back, and what the view would lose and gain

**Loses** (on the S23, Chrome 157, 256 × 256 units, M §19):

* **Depth.** The hardware frame is `RGBA` at 8 bits a channel, and `copyTo` gives RGB only (M). A 10-bit neutral frame came
  back off by one on 19 480–49 002 of 65 536 samples a channel (30–75 %, M). Our painter's window today maps all 1 024 source
  levels; from 8 bits a window *w* source levels wide shows about *w*/4 greys (D, `us-element.md` §2 on `claude/us-element`).
  That holds for the `copyTo` read-back, for WebGL2 into `RGBA32F` on Android, and for every drawn path of a software frame; a
  hardware frame drawn by WebGL2 into `RGBA16F` kept more (next bullet, §21.1).
* **The check.** The view's digest is over its decoded samples (§16, amendment 1); no sample of a 10-bit hardware frame reads
  as Y, so no frame could be checked (D). Only the 8-bit form of §20.1 keeps one, through the `RGBA` read-back by the form's
  arithmetic (R = Y, M at 256 × 256; §1's correction of 2026-12-04, which §18.1 predates).
* **Painting deeper than 8 bits exists, inexact.** The same frame drawn by WebGL2 into an `RGBA16F` texture kept 1 024
  distinct values, 0 of 65 536 exact, at most 2.61 codes off (M, `ramp10`, §19.1). A display path (§2's definition), not a
  checked one; headless, in software, every drawn path kept 256 of 1 024 (M, `us-element.md` §2). Both hold: Chromium copies a
  frame backed by a GPU image into a half-float texture on the GPU, and refuses that copy for `FLOAT` on Android, so a narrow
  window would show about *w* greys, each up to 2.61 codes off, on that one path of that one phone (§21.1).

  *Corrected 2026-12-06 (the verdict's reconcile, §21.1):* this bullet ended "the phone's hardware path differs, on one phone",
  and the one paragraph above read "a narrow window shows about a quarter of its levels" for every path; both now name the path.
* **Copies.** An `RGBA` read-back of a `dbts_b1` frame is 34.1 MB against 17.0 MB for today's 10-bit luma plane (D, 4 and 2
  bytes a sample); drawing the frame without `copyTo` (the first arm `us-element.md` §2 ranks) would avoid both, and
  the check with them.

**Gains** (decode time; energy not known):

*One quantity, frames a second.* A declaration gives a rate, not a time a frame, so the gain is set on rate; latency is
named apart.

* **Software today, rate**: a `dbts_b1` view frame took D = 122–178 ms (the opens' means) on each of 3 decoders, rising from 136
  to 162 ms as the phone warmed (M, `claude/view-feel:docs/phone-rows/view-feel.md` §5.1: one Android phone, Chrome 158,
  WebCodecs, Q 8 views, 12 rounds). Three decoders give 3/D frames a second (view-feel.md §5.4), **about 17–25** (D: 16.9 warm,
  24.6 cool). The phone's decoders, not the link, bound it there.
* **Hardware at the view's size, rate: not measured.** From declarations only: the S23's performance point, 7680 × 4320 at 60,
  is 7 776 000 blocks a second, **234** `dbts_b1` frames a second (D, from the device's own list); a decoder that merely meets
  level 5.0's `MaxDecodeRate` (273 715 200 samples a second, S) does **32** (D). Either is the codec's whole rate, shared by its
  instances (T), so it stands against the three software decoders together: **×1.3 to ×14** (D: 32 ÷ 24.6 to 234 ÷ 16.9), and
  at level 5.0's floor ×1.3–1.9, barely above software. *If* the declarations hold at this size and nothing else in the path
  costs more (T).
* **Latency, decode() to output of one frame alone: not known in hardware.** Software's time a frame is D, 122–178 ms, with three
  decoders busy (M, the same rows); one frame alone was not timed. A declared rate is not a latency: if it were the codec's most, a frame alone could take no less than its inverse,
  4.3 or 31 ms (T), and how much more is what the phone cell measures.
* **At 256 × 256, hardware was not faster a frame**: 5.50–8.26 ms a decode after a 36–46 ms first one, against 1.99–7.80 ms
  in software (M, §19.1: four decodes a unit, one after another, so a time a frame, not a rate). A fixed cost a frame (the hand-off to the codec and back) would weigh less at 130 times the samples
  (T); only the phone cell shows it.
* **Energy and heat**: not measured anywhere in this repository and no source read gives a number (not known). The warm
  phone's slower software decodes (above) are the case where moving decode off the CPU would matter most (T).

*Corrected 2026-12-06 (review of this section):* the gains' bullets read "4.3 ms a frame", "31 ms a frame" and "×4 to ×40
faster than software", setting the chip's whole rate against one software decoder's time a frame; on one quantity the gain is
the ×1.3 to ×14 above (the old range is one software decoder's 5.6–8.2 frames a second against the same rates).

### 20.4 The bytes cell: `dbts_b1`'s view as 4:2:0 beside 4:0:0 (M)

*Run 2026-12-06 in one cloud container (4 cores, x86-64), `lab/av1/bytes/view-420/view420.py`; rows in
[`../../lab/av1/bytes/view-420/rows/dbts_b1-q8-2026-12-06/`](../../lab/av1/bytes/view-420/rows/dbts_b1-q8-2026-12-06/).*

**Settings, both forms alike**: aomenc 3.15.1 (`ingest/tools.sh`), the view's (`ingest.py`'s `lossy_args`): `--good
--cpu-used=6 --threads=1 --passes=1 --tune=psnr --end-usage=q --cq-level=8 --min-q=8 --max-q=8 --deltaq-mode=0 --aq-mode=0
--denoise-noise-level=0 --lag-in-frames=0 --auto-alt-ref=0 --profile=0 --bit-depth=10 --input-bit-depth=10`, groups by
`--kf-max-dist=0` (G 1) or `--kf-min-dist=8 --kf-max-dist=8` (G 8), one encoder run a group. 4:0:0 adds `--monochrome`;
4:2:0 feeds chroma planes of 512 at full range (`XCOLORRANGE=FULL`) with `--color-primaries=bt709
--transfer-characteristics=bt709 --matrix-coefficients=bt709`, as the ingest's 8-bit grey 4:2:0 form. Every unit decoded by dav1d 1.5.4;
luma against the source by `lab/av1/metrics/quality.py` (PSNR at peak 1 023, SSIM, e_N ÷ σ over every sample: no window);
the 4:2:0 chroma read back against 512.

| G | frames | bytes, 4:0:0 | bytes, 4:2:0 | 4:2:0 ÷ 4:0:0 (per frame) | PSNR dB, 4:0:0 · 4:2:0 (median) | SSIM, 4:0:0 · 4:2:0 | e_N ÷ σ, 4:0:0 · 4:2:0 | 4:2:0 chroma off 512 |
| --- | --: | --: | --: | --- | --- | --- | --- | --- |
| 1 | 50 | 23 476 974 | 23 468 320 | 0.9996 (0.9905–1.0023) | 51.94 · 51.94 | 0.99450 · 0.99450 | 1.763 · 1.762 | 0 of 50 frames |
| 8 | 50 | 23 205 924 | 23 205 772 | 1.0000 (0.9965–1.0022) | 52.05 · 52.04 | 0.99467 · 0.99466 | 1.741 · 1.740 | 0 of 50 frames |

* **A tie.** The 4:2:0 form is 0.04 % (G 1) and 0.0007 % (G 8) smaller over the series, each frame within −1 % and +0.23 %;
  per frame PSNR moves −0.040 to +0.018 dB and SSIM by under 0.00005 (M). The constant chroma planes cost almost nothing, as
  §14 expected at 8 bits (+0.20–0.23 % there, lossless).
* **The chroma stayed neutral**: every decoded chroma sample of the 100 frames is 512 (M), so a lossy 10-bit 4:2:0 view
  keeps R = G = B possible after conversion; `us-element.md` §2's risk (chroma predicted from luma leaving neutral) did not
  occur at Q 8 on this volume.
* **The luma is not the same stream**: no frame's luma is identical between the forms, largest difference 69 (G 1) and 114
  (G 8) codes on some sample (M): the encoder's choices move with the layout, at equal quality.
* **The rig**: today's form reads 52.05 dB and e_N ÷ σ 1.74 on frame 0 at G 8, the quality study's numbers for `dbts_b1` at Q 8
  (`claude/preview-vs-preview:docs/client/evidence/preview-vs-preview.md` §12, reproduced).

**Fixtures and limits.** One volume of one dataset (`dbts_b1`, system B), Q 8 only, G 1 and G 8; one encoder at one preset;
bytes and quality only, no decode timed, no phone, no hardware decoder. The chroma read back is dav1d's, the bitstream's own (S, AV1
§7.2's decoding process is exact), so a hardware decoder that conforms returns the same planes before its conversion (T).
*Mutant*: with every frame's V plane fed at 600 (`--mutate`), every one of 50 frames read chroma off 512 (largest 88): the check counts what it claims to.

### 20.5 A phone cell for the clip probe, written, not run

For `claude/us-element:lab/devices/hwclip.sh` (protocol A, `us-element.md` §5 there), on the phone that ran §19, once
protocol A has run on the clips. **Owed before it can run** (nothing built here): a form writer for 10-bit 4:2:0 neutral
views (§20.4's encoder, moved into `hwclip.py forms`), and the read's rule at 10 bits.

* **Units**: `dbts_b1`'s view in §20.4's 4:2:0 form, Q 8, G 1 and G 8, all 50 frames; its codec string with the stream's
  own level (5.0).
* **Arms**: `prefer-hardware` and `prefer-software`, a fresh decoder each run, A B B A, 8 rounds, as protocol A.
* **Each frame**: `format`; the time from `decode()` to output with one frame in flight (depth 1), the first decode apart; R against the software run's Y
  rounded to 8 bits (Y × 255 ÷ 1023, half up), as counts of |Δ| = 0, 1, ≥ 2; on one frame a round, the distinct values a
  WebGL2 `RGBA16F` texture keeps (§17's `ramp10` read); the device log's codec name per run, as protocol A; the battery's
  temperature a round. CPU time and memory as protocol A's amendment for copies adds them.
* **The depth read** (added 2026-12-06 by §21.1), on one frame a round at the view's size: the hardware frame by WebGL2 into
  `RGBA16F` (`HALF_FLOAT`) and into `RGBA32F` (`FLOAT`), and the `prefer-software` frame into `RGBA16F`; for each, the distinct
  values and |Δ| against Y at 10 bits (0, 1, ≥ 2, the largest), and the greys a window 64 levels wide at mid-range shows.
  Predictions (T, from §21.1's source and §19.1's rows): hardware `RGBA16F` more than 256 values, none exact, **refuted** if
  256 or fewer at this size; `RGBA32F` at most 256, **refuted** if more (then Android's `FLOAT` refusal is not the path that
  ran); software `RGBA16F` 256, as headless, **refuted** if more (then the cloud's 256 was SwiftShader's, not the frame's).
* **Each run, rate**: frames a second with the queue kept full, all 50 frames, for one decoder instance and for three at once
  (the product's count), the first decode apart.
* **Predictions** (T, before any run), each on its own quantity:
  * *size*: hardware decodes every frame (the size is declared, §20.2); **refuted** if the codec refuses the size or level;
  * *rate*: three hardware instances together at 32–234 frames a second against three software decoders' 17–25 (§20.3);
    **refuted** if three hardware instances give no more frames a second than three software decoders;
  * *latency*: one frame alone, decode() to output, under software's 122–178 ms; **refuted** if it is not. No declaration
    bounds it (§20.3), so this prediction is the weaker one, and a decoder can miss it and still win on rate;
  * *read-back*: R off by one on 30–75 % of samples, as at 256 × 256.

  *Corrected 2026-12-06 (review of this section):* one prediction read "a frame in 4–31 ms against software's 122–178 ms",
  refuted "if hardware is not faster": a rate's inverse taken for a latency; rate and latency are now predicted apart.
* **What it decides**: whether the hardware view decodes enough frames a second, soon enough, to be worth an unchecked 8-bit display path for DBT, which is
  the owner's call (§16); not whether it is exact, which §20.3 already answers no.

### 20.6 Sources (read 2026-12-06)

* AV1 Bitstream & Decoding Process Specification, `github.com/AOMediaCodec/av1-spec` at `5e04f3f75e73`, `annex.a.levels.md`
  (sha256 `80a54c0423ac`): the Main profile note (line 25), the level table (lines 77–92), the conformance constraints (lines
  227–244).
* Android `frameworks/base` at `1cdfff555f4a`, `media/java/android/media/MediaCodecInfo.java` (sha256 `8cf43cec28a0`):
  `AV1ProfileMain8`, `AV1ProfileMain10` (lines 4512–4528), the AV1 level map (lines 3760–3797; level 5.0 at 3781–3782), `isSizeSupported` (lines
  2559–2565).
* Repository: §19 (the S23's probe); `claude/mobile-decode:docs/decode/mobile/av1-chips.md` §1, §3; `claude/us-element:docs/design/us-element.md`
  §2, §5; `claude/view-feel:docs/phone-rows/view-feel.md` §5.1.

## 21. The verdict on the DBT view in hardware, 2026-12-06

*Docs and theory, 2026-12-06: nothing built, nothing run. Labels as §20. The owner leans to discard the phone's hardware
decoder for the DBT view and asked for the case against discarding; both sides are weighed below, and what would keep it
open is written (§21.2) before the verdict (§21.4).*

### 21.1 The reconcile: 1 024 levels on the phone, 256 in the cloud

Two measured rows seemed to disagree on how many of a 10-bit frame's 1 024 levels survive a draw:

* **1 024**: a *hardware* frame (`ramp10`, 256 × 256, `c2.qti.av1.decoder`) by WebGL2 `texImage2D` into `RGBA16F` with
  `HALF_FLOAT`, on one Galaxy S23, Chrome 157; none exact, at most 2.61 codes off. The same frame into `RGBA32F` with `FLOAT`
  kept 255, and by WebGPU 261 (M, §19.1; `claude/phone-run-2:lab/devices/hwdecode-worker.js` line 132 names the two pairs).
* **256**: *software* frames (dav1d, a ramp holding every 10-bit level) by every drawn path, the WebGL2 float textures among
  them, headless Chromium 158 on Linux with SwiftShader (M, `us-element.md` §2 on `claude/us-element`, `claude/us-element:lab/element/drawn.html`
  lines 71–72: the same two pairs).

**Both hold; they are different frames on different paths.** Chromium's WebGL upload of a `VideoFrame` (S, tag
157.0.8103.79, `third_party/blink/renderer/modules/webgl/webgl_rendering_context_base.cc`, sha256 `b89b445caeea`; the same
logic on `main` read the same day, sha256 `9ad0482949e0`):

* `CanUseTexImageViaGPU` refuses `FLOAT` on Android only: "bugs were seen on Android devices with NVIDIA GPUs when copying
  hardware-accelerated video textures to floating-point textures. Investigate the root cause of this and fix it.
  crbug.com/710874" … `if (params.type == GL_FLOAT) return false;` (lines 6235–6240), and refuses `HALF_FLOAT_OES`, WebGL1's
  enum (line 6247), not WebGL2's `HALF_FLOAT`.
* With the GPU path allowed, a frame that holds a GPU image goes "through the fast path doing a GPU-GPU textures copy without a
  readback to system memory if possible.  Otherwise, it will fall back to the normal SW path." (lines 6669–6671), by
  `CopySharedImageDirectlyToGLTexture` into the target's own internal format and type (lines 6676–6698).
* Refused, it builds an image of the frame, `CreateUnacceleratedImageFromVideoFrame` (line 6769), whose 8 bits a channel the
  255 levels show (D).

So on the S23: `RGBA16F` took the GPU copy and kept more than 8 bits; `RGBA32F` was refused it on Android and fell to 8 bits
(D from the source and the two rows: the one row that looked odd, 255 into the deeper texture, is what the source predicts).
The cloud's software frames are CPU memory; which branch they took and where the 8 bits came from (the YUV upload, or
SwiftShader's lack of the external-image extension the copy may need, lines 6579–6588) is **not traced** (D).

**Which holds where**, as of these rows:

| path | 10-bit levels kept | evidence |
| --- | --- | --- |
| `copyTo` of a hardware frame (`RGBA`) | 256, off by one on 30–75 % | M, S23, 256 × 256 |
| WebGL2 `RGBA16F` of a hardware frame, Android | all 1 024, none exact, ≤ 2.61 codes off | M, S23, one unit; S, the GPU copy |
| WebGL2 `RGBA32F` of a hardware frame, Android | 255 | M, S23; S, `FLOAT` refused the GPU copy |
| WebGPU of a hardware frame | 261 | M, S23 |
| any drawn path of a software frame | 256 | M, headless, SwiftShader; the path not traced |
| `copyTo` of a software frame (today's view) | 1 024, exact | M, every run of the product |

So "a narrow window shows about *w*/4 greys" holds for `copyTo` and for the software frames drawn; for a hardware frame drawn
by WebGL2 into `RGBA16F` on the S23 it would show about *w* greys, each up to 2.61 codes off (D, one 256 × 256 unit). §20.3,
§16 and `us-element.md` §2 are corrected in place. **What the phone cell must read** to settle it at the view's size: §20.5's
depth read (added there), the three draws of one frame a round with their predictions.

### 21.2 What would keep it open (written before the verdict)

The hardware DBT view stays open only if all of these hold, each measured on a phone, one at a time:

1. **Size**: §20.5's cell decodes every frame of `dbts_b1`'s 4:2:0 view in hardware on the S23 (the device log names the codec).
2. **Rate**: hardware gives clearly more view frames a second than the same phone's three software decoders in the same run,
   A B B A: at least twice (T, a margin set here so that level 5.0's floor, ×1.3–1.9, does not count as a win).
3. **Latency**: one frame alone, `decode()` to output, no slower than the `prefer-software` arm's at depth 1 in the same run
   (the codecs line's owed comparison).
4. **The check, or the owner's word**: either the 8-bit 4:2:0 form, which reads back R = Y and so keeps the digest, is accepted
   at 8 bits for the DBT preview, or the owner extends to DBT the approval of an unchecked view given for the ultrasound element
   (Amendment 22 approved it for ultrasound only).

And one reason to reopen it after a discard: PREVIEW-BY-LINK or the phone round finding that the AV1 view is the only usable
preview on very poor links *and* that the phone's software decode, not the link, is what bounds it there.

### 21.3 Each argument

| argument | for keeping it open | for discarding | label |
| --- | --- | --- | --- |
| the frame unchecked | the 8-bit 4:2:0 form reads back R = Y, so a checked hardware view exists, at 8 bits | at 10 bits no frame can be checked: the view's digest, a production rule (§16, amendment 1), is lost; the only exception the owner made is ultrasound's | D, M at 256 × 256 |
| depth (after §21.1) | WebGL2 `RGBA16F` kept all 1 024 levels on the S23: a narrow window need not collapse to *w*/4 | inexact (≤ 2.61 codes), one phone, one 256 × 256 unit, on a path Chromium chooses by texture type and platform; `copyTo`, `RGBA32F` and WebGPU kept 8 bits | M, S |
| the speed promised | the declared rates give ×1.3 to ×14 frames a second over three software decoders; the warm phone's slow software decodes (122–178 ms a frame, three busy) are where it would matter most | not decoded at this size; at level 5.0's floor ×1.3–1.9; latency not known; at 256 × 256 hardware was not faster a frame (5.5–8.3 ms against 2.0–7.8) | D from declarations; M at 256 × 256 |
| size support | the S23 declares 8192 × 8192 and 138 240 blocks | level 5.x, which Android does not promise (1080p; Main 10 level 4.1 for performance class V); Tensor (Pixel 6–9) refuses `dbts_b1` whole; 8 of 19 volumes need level 5 | S, D |
| coverage | — | about 10 % of Android phones had AV1 hardware (2024–25; §7), and of those only the ones taking level 5 would serve; every other phone keeps the software view, so the software path stays whole whatever is built | S, D |
| the 4:2:0 form | free in bytes and quality on one volume (−0.04 % to −0.001 %, PSNR within 0.004 dB), chroma neutral in all 100 frames | a second coded form, or today's form changed for every reader; its decode cost in software not measured; one volume at Q 8 | M, one volume |
| a second decode path's code | small in the decoder (`hardwareAcceleration` is one argument, `client/decode/av1-webcodecs.js` line 85) | the rest is not small: the codec string with the stream's level, a refusal found only at flush (§19.1: `isConfigSupported` answers yes), a fallback to software mid-series, an `RGBA` input to the painter beside `R16UI`, a 4:2:0 writer in the ingest, and the check turned off or narrowed; a second path for a minority of phones, against `CLAUDE.md`'s essentialist rule | D |
| the view's role | a preview, never exact (§20): a lower-fidelity preview is allowed in principle | a DBT preview is read under window and level; its depth and its check are what make it trustworthy until the exact frame lands, and the exact frame (HTJ2K) needs no hardware | the owner, D |

### 21.4 The verdict

**Try it, as a candidate (the owner, 2026-12-06, Amendment 24)**: the hardware DBT view is built as a lab arm and measured on
the phone (§23), beside the software view; nothing in the product changes until a phone result and a decision say so. Each
argument of §21.3, re-read:

* **The unchecked frame is no argument.** The view is a preview under window and level, never the exact form (HTJ2K, §20), and
  the owner already accepts an unchecked painted view for ultrasound (element playback, Amendment 22). What an unchecked hardware
  view gives up is a check on a preview, not on what is read as final (the owner, D).
* **"Not measured" is a reason to measure, not to drop.** The gain (rate ×1.3 to ×14, declared; latency not known, §20.3) and
  part of the cost (the 4:2:0 form's software decode, energy) are unmeasured alike; §23's cells measure rate and latency apart.
* **Depth is kept on the half-float path**: a hardware frame drawn by WebGL2 `texImage2D` into `RGBA16F` kept all 1 024 levels,
  none exact, at most 2.61 codes off (M, one S23, one 256 × 256 unit, §19.1; the path from the source, §21.1, re-read by the
  verdict's review). So the arm draws into a half-float texture and applies our window and level to it there; `copyTo`,
  `RGBA32F` and WebGPU stay 8-bit (§21.1's table). One phone and one unit: §23 reads it again at the view's size.
* **Coverage limits the benefit, not the cost**: software stays every phone's path and the fallback, so a phone without AV1
  hardware, or whose codec refuses level 5 (Tensor, §20.2), loses nothing; the hardware arm serves the phones that take it
  (T, D from §7 and §20.2).
* **Still standing**: a second decode path's code (§21.3) is a real cost, weighed only once §23 has a number to weigh it against;
  level 5.x is not promised on Android (§20.2), so §23 also decodes one size every AV1 hardware decoder must take.

§21.2's four conditions now read as what §23 measures, not as the bar for keeping the question open: size and rate and latency
are its cells; the check is answered above.

*Corrected 2026-12-06 (row DBT-HW-TRY, on the owner's word of about 22:40 UTC):* this section read "**Discard for V0,
recommended**: no hardware decode for the DBT view is built, no 4:2:0 DBT view form is written, and nothing in the product
changes (nothing was built, so nothing is removed). The case for keeping it rests on one unmeasured number, the rate at the
view's size, and even its best case serves a minority of a minority (phones with AV1 hardware that take level 5) through a
second path that gives up the view's check at 10 bits and holds its depth only on one inexact draw path of one phone. Against
that, everything the path costs is known now; everything it gains is declared." and kept §20.5's cell "as evidence, not as a
direction", to run only alongside protocol A. The owner withdrew the recommendation: speed is reason enough to try, and an
unchecked painted view is already accepted for ultrasound. The review's m1 also held: not everything the path costs was known
(the 4:2:0 form's software decode, energy, the hardware latency).

**Scope.** One phone (Galaxy S23, Chrome 157) for every measured hardware row, at 256 × 256 only; one DBT volume (`dbts_b1`,
Q 8, G 1 and G 8) for the bytes; Chromium's source at 157.0.8103.79 for the upload path; the coverage figures of §7 with
their biases. Nothing on another phone, a desktop GPU, Safari or Firefox.

## 22. A frame's cost through the hardware decoder, fixed and per pixel, 2026-12-06

*Theory from Chromium's and Android's sources, a pre-registered phone protocol and its tool; nothing run on a phone, nothing
built in the product. Labels as §20 (S, D, M, T).*

**The question.** At 256 × 256 the S23's hardware took 5.50–8.26 ms a frame against software's 1.99–7.80 ms (M, §19.1), and a
reading of that as a fixed toll a frame was given to the owner. It is too loose: of a hardware frame's way, the coded frame's
hand-over grows with its bytes, and the chip's decode, a conversion to `RGBA` and a `copyTo` grow with its pixels (an `RGBA`
2560 × 3328 frame is 34.1 MB against 17.0 MB of 10-bit luma, §20.3). Which parts are paid once a frame, and which grow?

**In one paragraph.** On paper (§22.1), the hardware frame's way to `output` holds three copies of the coded bytes and two
process hops, and no copy of a decoded pixel: the chip writes into a surface the GPU reads, and the frame handed to the page
is a handle. So `output` should be a fixed toll plus the chip's own per-pixel time, and the per-pixel costs a page sees come
after it, in whatever use it makes of the frame: a read-back for `copyTo` (4 bytes a pixel, GPU to CPU), a GPU copy for a
WebGL2 draw. The first use of each frame also waits for the surface, up to 5 ms by default, unless the frame was rendered
earlier; a decoder's first frame is rendered and waited for before its `output`. `optimizeForLatency` does not change
Android's codec at 157 (its feature is off by default). What theory cannot give is the size of each term; §22.3's protocol
fits time = a + b × megapixels for each part and each arm on one phone, latency only.

### 22.1 Each hop of a `prefer-hardware` frame, and of a software one

All Chromium at tag 157.0.8103.79 (the S23's 157.0.8103.78 is one patch below; the files read are the tag's), sha256
prefixes in §22.5; Android `frameworks/base` at `1cdfff555f4a`. "Grows with" is D from the quoted code unless marked.

| # | hop (hardware arm) | the source | paid | label |
| --- | --- | --- | --- | --- |
| 0 | `new EncodedVideoChunk` copies the coded bytes, unless `transfer` hands them over; the product does not transfer (`client/decode/av1-webcodecs.js:99`) | "Try if we can transfer `init.data` into this chunk without copying it." … `buffer = media::DecoderBuffer::CopyFrom(array_span);` (`encoded_video_chunk.cc:35–50`) | per byte, both arms | S, D |
| 1 | `prefer-hardware` leaves only the out-of-process factory: the decoder lives in the GPU process | `if (hardware_preference_ == HardwarePreference::kPreferHardware) { decoder_factory_ = std::move(external_decoder_factory); return; }`, that factory being `media::MojoDecoderFactory` (`video_decoder_broker.cc:200–215`) | once a decoder | S |
| 2 | the renderer writes the coded frame into a data pipe to the GPU process, which reads it out: two more copies and one message a frame | `mojo_decoder_buffer_writer_->WriteDecoderBuffer(std::move(buffer));` (`mojo_video_decoder.cc:249–250`); `producer_handle_->WriteData(` (`mojo_decoder_buffer_converter.cc:448–449`), `consumer_handle_->ReadData(` (`:273–276`); the pipe holds `capacity = 2 * (1024 * 1024);` for video (`:62`), so a frame up to 2 MiB goes in one write (ours: at most 455 345 B, M) | fixed (the hop) + per byte | S, D |
| 3 | the GPU process copies the coded frame into the codec's input buffer, the block model being off: `BASE_FEATURE(kMediaCodecBlockModel, base::FEATURE_DISABLED_BY_DEFAULT);` (`media_switches.cc:1300`), and on only from Android's `SDK_VERSION_FULL_CINNAMON_BUN_2` with the feature on (`media_codec_video_decoder.cc:274–277`) | `dst.first(data.size()).copy_from_nonoverlapping(data);` (`media_codec_bridge_impl.cc:902`) | per byte | S; D: no field trial read |
| 4 | the codec's callbacks drive the loop, so no polling interval sits in a frame's time | "The asynchronous API doesn't need pumping upon calls to ReleaseOutputBuffer unless we're draining or drained." (`media_codec_video_decoder.cc:57–58`); `PumpCodec` loops `QueueInput()` and `DequeueOutput()` while either works (`:909–920`) | — | S, D |
| 5 | `optimizeForLatency` reaches the decoder as `low_delay`, but picks a low-latency codec only behind a feature that is off | `return config.hasOptimizeForLatency() && config.optimizeForLatency();` (`video_decoder.cc:355`); `if (base::FeatureList::IsEnabled(kMediaCodecLowDelayMode) && low_delay_) {` (`media_codec_video_decoder.cc:719`); `BASE_FEATURE(kMediaCodecLowDelayMode, base::FEATURE_DISABLED_BY_DEFAULT);` (`media_switches.cc:1309`) | — | S, D: no field trial read |
| 6 | the chip decodes | the codec's own; declared 7 776 000 blocks a second on the S23, `MaxDecodeRate` 273 715 200 samples a second at level 5.0 (§20.3) | per pixel | S (declared), T |
| 7 | the decoded frame goes to a surface, not to memory: no decoded pixel is copied for `output` | "you should use a Surface for raw video data to improve codec performance. Surface uses native video buffers without mapping or copying them to ByteBuffers" (`MediaCodec.java:125–127`); the surface is an `AImageReader` (`video_frame_factory_impl.cc:40`) | — | S |
| 8 | the output buffer is wrapped as a shared image, `RGBA` by name, and its handle sent back to the renderer, where `output` fires | `VideoPixelFormat pixel_format = PIXEL_FORMAT_ABGR;` (`video_frame_factory_impl.cc:157`), `VideoFrame::WrapSharedImage(` (`:266`) | fixed (the hop back) | S, D |
| 8a | a decoder's first frame is rendered to the front buffer on the GPU thread, and waited for, before the frame is made, to learn its coded size: step 9's render and wait fall before that frame's `output` | "We never guess on the first frame since we can always render instead." (`frame_info_helper.cc:217`); "We have texture_owner and we don't have cached value, so we need to hop to GPU thread and render the frame to get proper size." (`:418–419`), `on_gpu_.AsyncCall(&OnGpu::GetFrameInfo)` (`:424`); there `if (buffer_renderer->RenderToTextureOwnerFrontBuffer()) {` (`:121`). A later frame of a new visible size whose coded size cannot be guessed takes the same way (`:393–424`) | once a decoder, before `output` | S, D; one helper a decoder T, not traced |
| 9 | the frame's first use renders the buffer to the surface and waits for it, unless it was rendered earlier | `output_buffer_->ReleaseToSurface()` (`codec_output_buffer_renderer.cc:57`); `codec_buffer_wait_coordinator_->WaitForFrameAvailable();` (`:107`); "5msec covers >99.9% of cases, so just wait for up to that much before giving up." and `Tuneable<base::TimeDelta> max_wait_ = { "MediaCodecOutputBufferMaxWaitTime", base::Milliseconds(0), base::Milliseconds(5), base::Milliseconds(20)};` (`codec_buffer_wait_coordinator.h:74–78`): up to 5 ms by default, a field trial may set 0–20 ms. Earlier: when the previous image is released, "\|image\| is no longer used, so try to render a new image speculatively." (`maybe_render_early_manager.cc:57`), rendered "If there's no image in the front buffer" (`maybe_render_early_manager.h:76–80`) | fixed, on the first use, not on `output`; before the first use if the release comes after the next frame's `output` | S, D; the order of release and `output` with one frame in flight T, not traced |
| 10a | `copyTo()` with no format, of a frame with no CPU memory: an asynchronous GPU read-back into the page's buffer | `auto async_promise = CopyToAsync(script_state, cropped_frame, dest_frame,` (`video_frame.cc:1504`), else `ReadbackTextureBackedFrameSync` (`:1511`) | fixed (a GPU round trip) + per pixel (4 bytes) | S, D |
| 10b | `copyTo({format: "RGBA"})`: the frame drawn by the video renderer onto a CPU canvas over the page's buffer | `ConvertAndCopyToRGB(local_frame, …)` (`video_frame.cc:1446`): with no direct CPU access, `SkCanvas::MakeRasterDirect(dst_image_info, dst, …)` and `renderer.Paint(std::move(frame), &canvas, …)` (`:1324–1350`) | fixed + per pixel | S, D |
| 10c | WebGL2 `texImage2D` into `RGBA16F`: a GPU-to-GPU copy, no read-back, which re-specifies the texture's storage itself first. Only `texImage2D` takes it: `texSubImage2D` of a hardware frame goes through an intermediate image (`image = CreateAcceleratedImageFromVideoFrame(`, `TexImageStaticBitmapImage(params, image.get(), can_upload_via_gpu);`, `:6773`, `:6782`) | `const bool use_copy_texture_chromium =` `params.function_id == kTexImage2D && source_image_rect_is_default &&` (`webgl_rendering_context_base.cc:6583–6588`); there `gl->TexImage2D(params.target, params.level, adjusted_internalformat,` … `params.format, params.type, nullptr);` then `gl->CopySharedImageDirectlyToGLTexture(` (`:6681–6687`); §21.1 (`:6669–6698`) | fixed + per pixel, on the GPU, the storage's re-specification included | S, D |

The software arm (`prefer-software`): dav1d in the renderer, with up to 15 threads at 700 rows or more and one frame of delay
under `low_delay` (`dav1d_video_decoder.cc:39–48`, `*tile_threads =` … `4;` and `*frame_threads = 3;`, `:302–303`
`GetRecommendedThreadCount(frame_threads * (tile_threads + 1))`, `:307–308` `s.max_frame_delay = 1;`); its frame wraps dav1d's
own picture, `VideoFrame::WrapExternalYuvData(` (`:577`), so `output` copies no pixel either (S, D). A native `copyTo` is a plane
copy, `BackgroundReadback::CopyMappablePlanes` (`video_frame.cc:1466`), 3 bytes a pixel for `I420P10` (D); `RGBA` is a CPU
conversion by the same renderer (10b); a WebGL2 draw uploads the CPU planes (D, not traced).

**So** (D, from the table): before `output` the hardware arm pays a fixed toll (steps 1–2 and 8, two process hops and a shared
image) and copies only coded bytes (steps 0, 2, 3: three to four copies of about 0.055 bytes a pixel), then the chip's time; the
software arm pays one coded copy and dav1d's time. After `output`, the hardware arm's first use adds up to 5 ms by default (step 9,
unless rendered earlier) and its own per-pixel work. A decoder's first frame pays step 9 before `output` (8a), so the hardware arm's
`first` holds it beside the decoder's start, which §19.1's 36.09–45.51 ms first decode would allow (T). §19.1's 5.50–8.26 ms at 256 × 256 is `output` alone (the probe's decode timed to the callback), so it is
mostly the fixed toll there (T: the chip's share at 0.066 MP is under 0.3 ms if its declared rate holds).

### 22.2 What theory predicts, before any run (T)

Each as time = a + b × megapixels over 0.066–8.52 MP, one frame in flight, on the S23.

| part | hardware arm | software arm | refuted if |
| --- | --- | --- | --- |
| `output` | a 3–8 ms (§19.1's times, less the chip's small share); b 0.5–3.7 ms/MP: no faster than the declared 7 776 000 blocks a second (0.50 ms/MP), and a frame alone no slower than level 5.0's floor rate (3.65 ms/MP) | a under 2 ms; b 10–21 ms/MP (§20.3's 122–178 ms a `dbts_b1` frame with three decoders busy, an upper bound for one alone) | hardware a under 1 ms or over 15 ms; hardware b under 0.5 ms/MP (the declared rate is not the codec's most) or over 3.65 ms/MP (the weaker prediction: a codec may reach its rate only with frames in flight) |
| coded bytes inside `output` | three to four copies of at most 455 345 B (M) at a phone's memory speed of gigabytes a second: under 2 ms at 8.52 MP, inside b | one copy | not separable here (bytes a pixel held near 0.055 at every size: §22.3) |
| `native` copy | the read-back of 4 bytes a pixel, plus a GPU round trip and step 9's wait: a 1–10 ms, b 0.5–4 ms/MP | a plane copy of 3 bytes a pixel: a under 1 ms, b 0.3–1.5 ms/MP | hardware b under software's (then a read-back costs less than a CPU copy) |
| `rgba` copy | as `native`, through the video renderer: b at least `native`'s | a CPU conversion: b above its `native` | either b under its `native`'s |
| `draw` (WebGL2 `RGBA16F`) | a GPU copy: b under 1 ms/MP; a step 9's wait plus one 1-pixel read: 1–8 ms | an upload of CPU planes: b above the hardware arm's | hardware `draw` b over its `native` b (then the GPU copy is not the cheap path) |

**What follows** (D, if the predictions hold): hardware `output` beats software's above (a_hw − a_sw) ÷ (b_sw − b_hw)
megapixels, anywhere from 0.05 to 1.3 MP over the ranges above (0.34 MP at their midpoints), so the ranges alone do not place
256 × 256 (0.066 MP) on either side; §19.1 measured it below (M). A `dbts_b1` frame (8.52 MP) is above every value of the span; the hardware frame's cost after `output` is then its use's, a read-back of 34.1 MB or a GPU copy.

### 22.3 The protocol (pre-registered 2026-12-06 by row HW-COST-SPLIT; run by a local session with the phone)

* **Phone and browser**: the Galaxy S23 of §19, Chrome as installed (its version recorded by the page), screen on, the page in
  front, on battery, after five minutes idle; the battery's temperature read before and after (`adb shell dumpsys battery`).
* **Units** (`lab/devices/make_cost_units.py`): one form, the §20.4 view form (10-bit 4:2:0, neutral chroma, full range, Q 8, G 1,
  aomenc 3.15.1, decoded back by dav1d 1.5.4), at 256 × 256, 512 × 512, 1024 × 1024, 1280 × 1664, 1920 × 2496 and 2560 × 3328
  (0.066 to 8.52 MP; the S23's codec declares 96 × 96 to 8192 × 8192), two key frames a size, codec string with the stream's own
  level (2.0, 2.1, 3.1, 4.0, 5.0, 5.0). Synthetic samples: a smooth field and seeded noise, 0.053–0.059 bytes a pixel (M), set
  near `dbts_b1`'s 4:2:0 view at G 1 (0.055, §20.4), so bytes grow with pixels and b holds both.
* **Arms and order**: `prefer-hardware` and `prefer-software`, `optimizeForLatency` on as the product; 8 rounds; each round every
  size, its order rotated by the round, A B B A, A the hardware arm in even rounds and software in odd; a fresh decoder a run.
* **Each run**: the first decode apart (a decoder's start); then six decodes, one in flight, each timed from `new
  EncodedVideoChunk` to the `output` callback; after each exactly one use of that frame, its own time: `native` (`copyTo` with no
  format), `rgba` (`copyTo` to `RGBA`) or `draw` (WebGL2 `texImage2D` into an `RGBA16F` texture, `HALF_FLOAT`, then a 1-pixel `readPixels` so the time ends when the
  copy has), in that cycle, so every use is its frame's first and each (frame, use) pair occurs once a run. `texImage2D`, not
  `texSubImage2D`, because only it takes Chromium's direct GPU-to-GPU copy of a `VideoFrame` (§22.1 step 10c), the path §22.2's `draw`
  prediction describes. The page keeps one WebGL2 context and one texture object a size, made and drawn once from each arm's decoder
  before any timed decode, so no timed `draw` holds a context's or a texture object's making; the time does include the storage's
  re-specification that Chromium's copy makes itself on every `texImage2D` (`gl->TexImage2D(` … `nullptr)`, step 10c), which is part
  of that path, not of the tool. The texture is mutable: an immutable one, made by `texStorage2D`, refuses `texImage2D`. The product's
  painter keeps one context too but makes a `texStorage2D` texture for each new frame and uploads from its own buffer, not from a
  `VideoFrame` (`client/paint/paint-worker.js`, `upload`): `draw` here is the path a `VideoFrame` would take, not the product's (D,
  from the code).
* **Checks**: every software `native` copy's luma against dav1d's XXH3-64 (a run with one inexact is void); each row's `format` is the per-run check of which decoder ran: the summary counts each arm's
  decodes by format (`formats`), and a hardware run whose frames come out `I420P10`, dav1d's (§19.1), is reported as not hardware;
  the device log is the session's check (`adb logcat -d | grep -c c2.qti.av1.decoder`, counted once for the whole run).
* **Reading**: per arm and part, each size's median and quartiles and the least-squares line through the six medians (a ms, b
  ms/MP, r²); per size and part, hardware minus software within each round (each arm's two runs' medians averaged), its median over
  rounds. Latency only: no rate is read here (§20.5 owns rate). The hardware arm's `first` holds a decoder's start and step 8a.
* **The interval** (pre-registered with this fix, 2026-12-06, before any phone row): each a and b is read with the lowest and highest
  of the eight rounds' own lines (each round's six size medians fitted alone; `interval` in the summary). If the rounds' fits are
  independent draws, the median of their distribution lies between the lowest and the highest with probability 1 − 2 × 0.5⁸ = 99.2 %
  (D, order statistics); that median is the true line's value only if a round's fit is median-unbiased, which is assumed, not shown. A §22.2 prediction is read **held** when the interval lies inside its band, **refuted** only when the interval lies
  wholly past its "refuted if" bound, and **undecided** otherwise; a refuted one is reported as refuted, not refitted. Why: in the
  first dry run the software arm's `draw` a read −1.62 to 6.25 ms and `output` a 0.96–2.45 ms over four runs (M), as wide as the
  1–8 ms and 3–8 ms bands they would be read against.
* **Commands** (the owner's machine, the phone on USB, `BUILD` from `ingest/tools.sh`):

  ```bash
  python3 lab/devices/make_cost_units.py "$BUILD"
  export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
  mkdir -p /tmp/hwcost && python3 lab/devices/collector.py --studies /tmp/hwcost --wt /tmp/hwcost --out /tmp/hwcost/rows --host 127.0.0.1 --port 8765 &
  adb reverse tcp:8765 tcp:8765 && adb logcat -c && adb shell dumpsys battery | grep temperature
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
  # the runner page opens and sets the cookie; touch nothing on it, then:
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwcost.html?rounds=8" com.android.chrome
  # wait for "done" on the page (theory: 5-10 min), then:
  adb logcat -d | grep -c c2.qti.av1.decoder; adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765
  ```

  The rows land in `/tmp/hwcost/rows/rows-DATE.jsonl`: a `start` row, one `round` row a round, and the `summary`.
* **What it decides**: which of the hardware path's costs are a toll a frame and which grow with it, for the owner's reading of
  §19.1 and for any later weighing of a hardware view. It does not reopen §21's verdict alone: §21.2's conditions stand.

### 22.4 The tool and its dry run (M, headless, software only)

`lab/devices/hwcost.html` and `hwcost.js` run the protocol in the page; `hwcost.mjs` holds the order, the fit, its interval over
rounds and the pairing; `hwcost.test.mjs` checks them on known inputs and runs the page through the kit's host (`collector.py`) in
headless Chromium, as written and under four mutants, each an arm interleaved with the one it mutates: `fixed` holds every `output`
20 ms, `pixels` holds it 4 ms a megapixel, `use` holds every `native` copy 10 ms inside its timed span, `plane` flips one luma byte
of every `native` copy.

*Run 2026-12-06 after the second review's finding (`draw` by `texImage2D` into one texture object a size, kept for the page), in
one cloud container (4 cores, Xeon 2.10 GHz, x86-64, no GPU), headless Chromium 158.0.8127.88 with SwiftShader, 3 rounds, units
rebuilt from `ingest/tools.sh` equal to the earlier runs' (every frame's bytes and luma digest); rows in
[`hardware-cost/dry-run-2026-12-06-teximage/`](hardware-cost/dry-run-2026-12-06-teximage/), the test's output beside them.*
It shows the tool works and what its numbers look like; it says nothing about a phone or a hardware decoder.

| software arm, ms (M) | 256 × 256 | 512 × 512 | 1024 × 1024 | 1280 × 1664 | 1920 × 2496 | 2560 × 3328 | a ms | b ms/MP | r² | rounds' a | rounds' b |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| first decode (a decoder's start) | 2.8 | 5.3 | 16.5 | 33.1 | 74.0 | 122.0 | 2.27 | 14.28 | 0.999 | 1.53–2.91 | 13.87–14.59 |
| `output` | 1.6 | 4.2 | 15.1 | 30.6 | 65.7 | 114.8 | 1.12 | 13.39 | 1.000 | 0.49–1.94 | 12.82–13.84 |
| `native` copy (`I420P10`) | 0.1 | 0.4 | 1.6 | 3.7 | 7.9 | 13.5 | 0.06 | 1.60 | 0.999 | −0.01–0.12 | 1.58–1.63 |
| `rgba` copy | 0.3 | 1.0 | 4.3 | 8.3 | 18.0 | 32.4 | 0.13 | 3.77 | 1.000 | 0.07–0.26 | 3.71–3.93 |
| `draw` (WebGL2 `texImage2D` into `RGBA16F`, texture object kept, SwiftShader) | 1.7 | 5.3 | 18.6 | 34.8 | 77.9 | 142.8 | 0.36 | 16.58 | 1.000 | −0.23–0.69 | 16.21–17.22 |

Medians of 6 (first) to 36 (`output`) and 12 (each use) decodes a cell: 3 rounds, two runs a round, each use on two of a run's six
decodes. The hardware arm: `isConfigSupported` false at every size and `configure` refused with `OperationError` (no hardware
decoder here), recorded, and the runs go on (36 errors, one a run). Every software `native` copy's luma equalled dav1d's (72 of 72);
every software decode came out `I420P10` (252 of 252, `formats`).

**What this run can and cannot say about `draw`.** These are software frames, which take neither of the hardware paths of §22.1
step 10c; on them `texImage2D` and `texSubImage2D` cost alike (b 16.18 against 16.72 ms/MP, the second review's interleaved probe,
8 rounds, M). So this table does not tell the two calls apart, and is not compared with the superseded one (another container, no
interleaving between them); only the source does, and the phone run will. The kept texture object keeps the context's and the
object's making out of `draw` (the code, `surface` and `warm`; the first review's probe: b 31.00 ms/MP with a fresh context a run
against 18.42 with one kept, 4 rounds, A B B A, M, at `fa4718ce7` on `claude/work-ledger`).

**The mutants**, each an arm interleaved A B B A with the unmutated arm in the same run (difference of their lines):

| mutant | put | moved | killed |
| --- | --- | --- | --- |
| `fixed` | 20 ms in every `output` | `output` a +19.1 ms, b +0.59 ms/MP | yes |
| `pixels` | 4 ms a megapixel in every `output` | `output` b +4.00 ms/MP, a +0.7 ms | yes |
| `use` | 10 ms inside every `native` copy | `native` a +10.1 ms; `output` a +0.2 ms | yes: the time lands in the use that holds it, not in `output` |
| `plane` | one luma byte flipped in every `native` copy | — | yes: 0 of 72 exact, the other arm 72 of 72 |

The test was itself mutated (2 rounds, on the texture-kept tool): with the `use` mutant's hold set to 0, its claim failed (`native` a
+0.1 ms); with `interval` returning the first and last rounds' values instead of the extremes, its unit claim failed. On this tool's
first run its draw claim failed on its own: the texture object was attached to its framebuffer before it had ever been bound, which
WebGL refuses, and every `draw` recorded `0x506` (the claim "output, native copy and draw are fitted over all six sizes" read FAIL);
the tool now binds it first.

**Fixtures and limits.** Synthetic units, one form, six sizes, two frames each; one container's CPU, a software GL; 3 rounds.
Nothing here is a phone's number; the protocol's reading (§22.3) is for the S23.

#### Superseded: the second dry run, `texSubImage2D` into a `texStorage2D` texture (kept for its record)

The second version drew by `texSubImage2D` into one immutable texture a size, which Chromium does not copy directly from a
`VideoFrame` but through an intermediate image (§22.1 step 10c): on a phone its `draw` would have timed a path §22.2 does not predict. Its rows, in another run of the
same container kind, 3 rounds, are in
[`hardware-cost/dry-run-2026-12-06-texture-kept/`](hardware-cost/dry-run-2026-12-06-texture-kept/); its other rows stand for their
run. Its mutants moved `output` a +19.1 ms (`fixed`), b +4.38 ms/MP (`pixels`), `native` a +10.0 ms (`use`), all killed.

| software arm, ms (M) | 256 × 256 | 512 × 512 | 1024 × 1024 | 1280 × 1664 | 1920 × 2496 | 2560 × 3328 | a ms | b ms/MP | r² | rounds' a | rounds' b |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| first decode (a decoder's start) | 2.8 | 5.3 | 16.6 | 35.3 | 73.8 | 130.8 | 1.58 | 15.16 | 1.000 | 0.98–2.72 | 14.77–16.06 |
| `output` | 1.3 | 4.0 | 16.7 | 31.8 | 71.9 | 127.8 | 0.36 | 14.95 | 1.000 | 0.14–0.74 | 14.25–15.73 |
| `native` copy (`I420P10`) | 0.1 | 0.3 | 1.8 | 3.6 | 8.8 | 15.6 | −0.13 | 1.85 | 1.000 | −0.28–0.01 | 1.73–1.91 |
| `rgba` copy | 0.3 | 0.9 | 3.8 | 7.7 | 16.1 | 28.2 | 0.23 | 3.30 | 1.000 | −0.32–0.61 | 2.90–3.45 |
| `draw` (WebGL2 `RGBA16F`, texture kept, SwiftShader) | 1.3 | 4.9 | 19.1 | 34.3 | 80.7 | 143.1 | 0.32 | 16.74 | 1.000 | −0.89–1.68 | 15.88–17.86 |

#### Superseded: the first dry run, a fresh WebGL2 context a run (kept for its record)

The first version of the tool made a new WebGL2 context and texture for each run, and `texImage2D` allocated the texture's storage
inside each timed `draw`; the review measured that at +68 % of `draw`'s b on SwiftShader. Its `draw` row below
holds that allocation; its other rows stand for their container.

*Run 2026-12-06 in one cloud container (4 cores, x86-64, no GPU), headless Chromium 158.0.8127.88 with SwiftShader, 3 rounds; rows in
[`hardware-cost/dry-run-2026-12-06/`](hardware-cost/dry-run-2026-12-06/), the test's output beside them.* It shows the tool works and
what its numbers look like; it says nothing about a phone or a hardware decoder.

| software arm, ms (M) | 256 × 256 | 512 × 512 | 1024 × 1024 | 1280 × 1664 | 1920 × 2496 | 2560 × 3328 | a ms | b ms/MP | r² |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| first decode (a decoder's start) | 5.2 | 9.4 | 25.0 | 49.8 | 104.9 | 185.7 | 3.53 | 21.34 | 1.000 |
| `output` | 2.2 | 6.0 | 21.1 | 43.6 | 97.5 | 169.5 | 0.96 | 19.87 | 1.000 |
| `native` copy (`I420P10`) | 0.2 | 0.9 | 2.5 | 5.3 | 14.8 | 21.9 | 0.16 | 2.66 | 0.987 |
| `rgba` copy | 0.6 | 2.6 | 6.9 | 12.4 | 37.8 | 56.3 | 0.37 | 6.81 | 0.987 |
| `draw` (WebGL2 `RGBA16F`, SwiftShader) | 5.2 | 19.2 | 56.2 | 108.9 | 267.3 | 421.2 | 6.25 | 49.97 | 0.995 |

Medians of 6 to 12 decodes a cell (3 rounds, two runs a round, each use on two of a run's six decodes). The hardware arm: Chromium
answers `isConfigSupported` false at every size and `configure` throws `OperationError` (no hardware decoder here), recorded, and the
runs go on. Every software `native` copy's luma equalled dav1d's (72 of 72).

**The mutants**, each an arm interleaved A B B A with the unmutated arm in the same run (difference of their `output` lines):

| mutant | put | a moved | b moved | killed |
| --- | --- | --: | --: | --- |
| `fixed` | 20 ms in every `output` | +20.6 ms | +0.08 ms/MP | yes |
| `pixels` | 4 ms a megapixel in every `output` | −0.4 ms | +4.55 ms/MP | yes |
| `plane` | one luma byte flipped in every `native` copy | — | — | yes: 0 of 72 exact, the other arm 72 of 72 |

The `plane` run is an A/A pair for time (its mutant changes only the check): `output` b 18.70 against 19.73 ms/MP, a 2.38 against
1.42 ms; across the four runs the unmutated arm's b read 18.70–20.00 ms/MP (M). So the test asks each mutant's shift to sit within
half of what it put (a within 10 ms of 20, b within 2 of 4): at 2 rounds an earlier dry run read `pixels` at +5.74 ms/MP, and the
first version, which set each mutant against a separate unmutated run, missed both by the run-to-run drift (b moved 2–3 ms/MP
between runs); hence the interleaved arms (`CLAUDE.md` §Measurement, the first rule).

**Fixtures and limits.** Synthetic units, one form, six sizes, two frames each; one container's CPU, a software GL; 3 rounds.
Nothing here is a phone's number; the protocol's reading (§22.3) is for the S23.

### 22.5 Sources (read 2026-12-06)

Chromium at tag 157.0.8103.79, each file's sha256 prefix: `third_party/blink/renderer/modules/webcodecs/encoded_video_chunk.cc`
(`76127576def1`), `video_decoder.cc` (`ac73aca73b90`), `video_decoder_broker.cc` (`88b37012a004`), `video_frame.cc`
(`28e41e741719`); `media/mojo/clients/mojo_video_decoder.cc` (`55d1b3e11043`); `media/mojo/common/mojo_decoder_buffer_converter.cc`
(`7564f0509f7b`); `media/base/android/media_codec_bridge_impl.cc` (`bcb724c3daa7`); `media/gpu/android/media_codec_video_decoder.cc`
(`55fb0c80da25`), `video_frame_factory_impl.cc` (`fb4bc6c5fb50`), `codec_output_buffer_renderer.cc` (`5c5896ff6496`),
`codec_buffer_wait_coordinator.h` (`7c6fe1b84160`), `frame_info_helper.cc` (`3197a8eb1503`), `maybe_render_early_manager.cc`
(`42ce4b58fdae`) and `.h` (`d3f9239fcdb5`, these three read 2026-12-06 for the review's findings); `media/base/media_switches.cc` (`08f2faab9844`); `media/filters/dav1d_video_decoder.cc`
(`15616209a729`); `third_party/blink/renderer/modules/webgl/webgl_rendering_context_base.cc` as §21.1. Android `frameworks/base`
at `1cdfff555f4a`, `media/java/android/media/MediaCodec.java` (`c050d29a2ad4`).

## 23. The DBT view through the phone's hardware decoder, tried, 2026-12-06

*A lab arm, its pre-registered phone cells and a headless dry run (software only); nothing run on a phone, nothing in the
product. Labels as §20 (S, D, M, T). Row DBT-HW-TRY, on the owner's word that the hardware view is tried (§21.4).*

**The question.** On the Galaxy S23, does `dbts_b1`'s view, coded as the hardware takes it, decode in hardware, how fast a
slice alone (latency) and how many slices a second with the queue full (rate), and how many of its 1 024 levels does our
window and level keep when the frame is drawn into a half-float texture? Latency and rate are quoted apart (`CLAUDE.md`
§Measurement).

**The arm** (`lab/devices/`): `make_dbt_units.py` writes the view's 10-bit 4:2:0 neutral-chroma form (§20.4's settings: Q 8,
G 1, aomenc 3.15.1, chroma 512 at full range, each slice decoded back by dav1d 1.5.4 and refused unless its chroma is all
512): `full`, the view's own 2560 × 3328 (level 5.0, codec `av01.0.12M.10.0.110.01.01.01.1`), and `crop`, a centre
1920 × 1080 of each slice (level 4.0, `av01.0.08M.10…`), the 1080p every Android AV1 hardware decoder must take (§20.2). The
codec string is the stream's own (`client/decode/av1-payload.js`). `hwdbt.html` and `hwdbt.js` decode under
`prefer-hardware` and `prefer-software`; each frame is drawn by WebGL2 `texImage2D` into an `RGBA16F` texture (`HALF_FLOAT`,
the path that kept 1 024 levels, §21.1, §22.1 step 10c), and our window is read from that texture: R × 1 023 rounded to a
code, looked up in the painter's own table (`client/paint/voi.js` `windowTable`). `hwdbt.mjs` holds the order and the
arithmetic; `hwdbt_log.py` attributes the device log's decoder names to runs.

### 23.1 What theory predicts, before any run (T)

| quantity | hardware | software | refuted if |
| --- | --- | --- | --- |
| size | every slice of both sizes decodes, `format` `RGBA` (§19.1) | every slice, `I420P10`, luma equal to dav1d's | hardware refuses `full` (then level 5.0 is declared, not served) or `crop` (then not even 1080p); a hardware run's frames come out `I420P10` (then it was not hardware) |
| latency, `output` at depth 1, `full` | 7–39 ms (§22.2's a 3–8 ms, b 0.5–3.65 ms/MP at 8.52 MP) | 85–181 ms (§22.2: a under 2 ms, b 10–21 ms/MP) | hardware's paired difference to software is not below 0 in every round (the weaker prediction: §20.5) |
| latency, `output`, `crop` | 4–16 ms (the same lines at 2.07 MP) | 21–45 ms | as `full` |
| `draw` into `RGBA16F` | a GPU copy: under 1 ms/MP, so under about 10 ms at `full` (§22.2) | an upload of CPU planes: above hardware's | hardware `draw` above software's at the same size |
| rate, `fill3`, `full` | 32–234 slices a second, the codec's declared rate shared by its instances (§20.3) | 17–25 (§20.3, three decoders) | three hardware instances give under twice three software decoders (§21.2's margin) |
| rate, `fill1` against `fill3` | about equal: one codec's rate, shared (T) | `fill3` above `fill1` | hardware `fill3` above 1.5 × its `fill1` (then instances add rate) |
| depth, hardware frame | more than 256 distinct levels in the texture, none rounding off by 3 codes or more against the view's luma (§19.1: at most 2.61) | 256 or fewer (as headless, §21.1) | hardware 256 or fewer at either size; software more than 256 (then the cloud's 256 were SwiftShader's) |
| the narrow window's greys | more than half the greys the exact slice shows in it | about a quarter (8 bits, §20.3) | hardware a quarter or fewer |

### 23.2 The protocol (pre-registered 2026-12-06 by row DBT-HW-TRY; run by a local session with the phone)

* **Phone and browser**: the Galaxy S23 of §19, Chrome as installed (the page records its user agent), screen on, the page in
  front, on battery, after five minutes idle; the battery's temperature before and after.
* **Units**: all 50 slices of `dbts_b1` at both sizes (`make_dbt_units.py BUILD SETDIR`, no `--slices`); the depth slice is
  slice 25, its exact samples and its view's luma shipped with the units.
* **Arms and order**: `prefer-hardware` and `prefer-software`, `optimizeForLatency` on as the product; 8 rounds; each round
  visits every (size, kind) cell, rotated by the round, A B B A, A the hardware arm in even rounds; a fresh decoder (or three)
  a run. Kinds: **latency** (one slice in flight: each `decode()` to its `output` timed, then the frame's `draw` timed, then
  for the software frame its luma checked against dav1d's; slice 0's output kept apart as the decoder's first), **fill1** and
  **fill3** (all 50 slices queued at once on one decoder, or dealt in turn over three; frames closed at `output`; slices a
  second from the first `decode()` to the last `output`; *corrected 2026-12-07*: a fill is **decode only**, its frames never
  drawn, so a hardware frame's wait for its surface, paid at first use (§22 step 9), is outside it and read from the latency
  runs' `draw`). Before any timed run each size is decoded and drawn once from each
  arm (texture and context made).
* **Each latency run's depth read**, after slice 25's timed draw: the texture read back as floats (× 1 023), its distinct
  levels and its |Δ| against the exact slice and the view's luma (bins: rounds to the same code, one off, more; the largest;
  the mean signed Δ); then two windows of the painter's table drawn from the texture and read as bytes against the same table
  applied to the exact slice: `wide` (centre 512, width 1 024) and `narrow` (width 64 at the median of the exact slice's samples above 0, the tissue's; the background is 0), their
  distinct greys against the exact slice's.
* **Checks**: every software slice's luma against dav1d's XXH3-64 (a mismatch voids the run); each row's `format` per run;
  the device log per run (`hwdbt_log.py`: a line belongs to the run whose [start, end) holds its epoch time, both clocks the
  phone's, and the run's decoder is the name on most of its lines; *corrected 2026-12-07*: it read inclusive bounds and every
  name, so a line on a shared bound, or a release logged after `close()`, named two runs or the next one, and two rows files
  were read as rows and log; `hwdbt_log_test.py` holds both on a synthetic log).
* **Reading**: per arm and size the median and quartiles of `output`, `draw` and the first decode, and of each fill; per
  round, hardware minus software (each arm's two runs averaged), its median and its range over the 8 rounds. A prediction is
  **held** when the range over rounds lies inside its band, **refuted** when it lies wholly past its bound, **undecided**
  otherwise. Latency and rate are read apart and never divided into each other.
* **Commands** (the owner's machine, the phone on USB; `BUILD` from `ingest/tools.sh`, the set from `lab/av1/fetch_data.sh dbts_b1`):

  ```bash
  python3 lab/devices/make_dbt_units.py ingest/.build lab/av1/data/dbts_b1
  export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
  mkdir -p /tmp/hwdbt && python3 lab/devices/collector.py --studies /tmp/hwdbt --wt /tmp/hwdbt --out /tmp/hwdbt/rows --host 127.0.0.1 --port 8765 &
  adb reverse tcp:8765 tcp:8765 && adb logcat -c && adb shell dumpsys battery | grep temperature
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
  # the runner page opens and sets the cookie; touch nothing on it, then:
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwdbt.html?rounds=8" com.android.chrome
  # wait for "done" on the page (theory: 15-30 min), then:
  adb logcat -v epoch -d > /tmp/hwdbt/logcat.txt && python3 lab/devices/hwdbt_log.py /tmp/hwdbt/rows/*.jsonl /tmp/hwdbt/logcat.txt
  adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765
  ```

  The rows land in `/tmp/hwdbt/rows/rows-DATE.jsonl` (two files if the date turns during the run; the tool reads every rows
  file given before the log): a `start` row, one `round` row a round, and the `summary`. If the
  logcat buffer is too small for the run, `adb logcat -G 16M` before `adb logcat -c`.
* **What it decides**: whether the hardware view is fast enough at the view's size, and deep enough in our window, to build
  as the DBT view's path on the phones that take it, with software kept as every phone's fallback. The build is the owner's
  call on this evidence (Amendment 23).

### 23.3 The tool and its dry run (M, headless, software only)

*Run 2026-12-06 in one cloud container (4 cores, x86-64, no GPU), headless Chromium 158.0.8127.88 with SwiftShader, 3 rounds,
the first 12 slices of `dbts_b1` (`--slices 12`, depth slice 6), units from `ingest/tools.sh`'s aomenc 3.15.1 and dav1d 1.5.4
(0.0551 bytes a pixel at `full`, as §20.4's 0.055; 0.107 at `crop`, all tissue); rows and the test's output in
[`hardware-dbt/dry-run-2026-12-06/`](hardware-dbt/dry-run-2026-12-06/).* It shows the tool works and what its numbers look
like; it says nothing about a phone or a hardware decoder.

| software arm (M) | `output` ms, median (quartiles) | `draw` ms | first decode ms | `fill1` slices/s | `fill3` slices/s |
| --- | --- | --- | --- | --- | --- |
| `full`, 2560 × 3328 | 84.1 (81.4–89.3), n 66 | 131.8 (128.4–141.5) | 92.8 | 11.2 (11.0–11.6), n 6 | 30.4 (30.0–32.1), n 6 |
| `crop`, 1920 × 1080 | 37.2 (36.0–40.6), n 66 | 37.6 (33.2–39.4) | 44.0 | 25.4 (24.9–26.3) | 70.7 (68.3–71.2) |

* **The hardware arm**: `isConfigSupported` false at both sizes and `configure` refused with `OperationError`, recorded in all
  36 hardware runs; the runs go on. Every software slice's luma equalled dav1d's (144 of 144); every software frame came out
  `I420P10` (432).
* **The depth read, software frames on SwiftShader** (one read a latency run, identical across runs): `full` kept **254**
  distinct levels in the `RGBA16F` texture, `crop` 160 (its tissue spans fewer); against the view's luma 74 % and 52 % round to
  the same code, at most 2.19 codes off: the 8-bit path §21.1 names for software frames. The `narrow` window (width 64 at 368
  and 381) showed **18 and 17 greys** where the exact slice shows 64: about a quarter, as §20.3 derives for 8 bits.
* **Two rates and a latency, read apart.** `fill3` is 2.7–2.8 × `fill1` on four cores (M). The `full` latency run's `output`
  is 84 ms a slice and its `fill1` 11.2 slices a second (M), two facts; *corrected 2026-12-07*: this line divided the rate into
  a latency ("1 000 / 11.2 = 89 ms") a page after §23.2 says the two are never divided.

**The mutants**, each an arm interleaved A B B A with the unmutated arm in the same page (`hwdbt.test.mjs`, 3 rounds):

| mutant | put | moved | killed |
| --- | --- | --- | --- |
| `fixed` | 20 ms held in every `output` callback | latency `output` +19.9 ms (`full`), +20.5 ms (`crop`); every mutated fill at most 37.8 slices a second, and the one fill above 50 unmutated (`crop` `fill3`) fell | yes |
| `grey` | one grey added after our window | the wide window's mean Δ against the exact slice +1.00 | yes |
| scale (2026-12-07) | `* 1024` for `* 1023` in the depth read | against the view's luma: mean signed Δ −0.06 → +0.06 (`full`), −0.13 → +0.11 (`crop`); largest 2.19 → 3.00 | yes, since 2026-12-07 |

The `fixed` mutant's first claim on the fill read "one decoder's fill gives fewer slices a second" and failed in the first dry
run (`full` `fill1` +0.18 slices a second, M): a rate is its slowest stage's, and 20 ms held on the page thread caps a fill at
50 slices a second, above `full` `fill1`'s 11.2, so it hides (worded rate against rate 2026-12-07); the claim now reads the cap of 50 slices a second it sets. The test was itself mutated: with the
`grey` nudge ignored in the window pass (the uniform set to 0), its claim failed: "the wide window's mean Δ against the exact
slice moves 0.00" (2 rounds, M; `hwdbt.js` restored after).

*Added 2026-12-07 (row DBT-HW-TRY-FIX, the review's blocker):* the scale mutant passed all 14 claims, so nothing held the depth
read that §23.1's depth row is judged on. A 15th claim reads each software latency run's texture against the view's luma: mean
signed Δ under 0.15 and largest under 2.5 codes, half the 8-bit path's step (1 023 / 255 / 2 = 2.0, T) and half a code. Its first
bound, largest under 3, killed the mutant at 3.00 exactly, too thin, and was tightened before the as-written run. As written
(same units, rebuilt byte for byte, 2 rounds, M): 15 of 15 pass, mean signed Δ −0.06 and −0.13, largest 2.19; the mutant, twice:
the claim fails, everything else passes. Outputs in [`hardware-dbt/fix-2026-12-07/`](hardware-dbt/fix-2026-12-07/). The bound
is the software path's on SwiftShader; it holds no hardware frame, whose depth the phone run reads.

**Fixtures and limits.** One DBT volume of one dataset (`dbts_b1`, system B), 12 of its 50 slices, Q 8, G 1 only (the
product's view also runs G 8: §23.4 since 2026-12-07); one container's CPU, a software GL; 3 rounds. Nothing here is a phone's number.

### 23.4 Group length 8, amended 2026-12-07 before any phone row (row DBT-HW-G8)

*Theory and the changed protocol written before the dry run and before any phone row; the dry run below it.* §23.3's units were
G 1 only; the product's view also runs G 8 (`ingest/coded-frames/ingest.py` `lossy`, one encoder run a group). The protocol
of §23.2 holds with these changes:

* **Units**: `make_dbt_units.py` writes four sets, `full` and `crop` at G 1 and at G 8 (`full G 8`, `crop G 8`), the same
  10-bit 4:2:0 neutral-chroma form. At G 8 each group of 8 slices is one aomenc run (`--kf-min-dist=8 --kf-max-dist=8`,
  `--lag-in-frames=0`: one shown frame a unit, in order), the stream decoded back by dav1d, every frame's chroma all 512, a
  sequence header in each group's key unit and in no other (the product's decoder configures from it). The depth slice is the
  middle one (25 of 50; 6 of 12 in a dry run), a delta frame at G 8.
* **A slice's latency at G 8 is what showing it alone costs**: its group's units from the key frame through it, sent one at
  a time, each once the frame before it is out, as `client/decode/av1-webcodecs.js` sends a group. The latency run sends the
  volume in order, one unit in flight (the same run as G 1); each row keeps `own`, its unit's `decode()` to `output`, and
  `output`, the sum of `own` from its group's key through it. At G 1 the two are equal. The sum leaves out the page's work
  between two units (the draw and the software luma check), which the product overlaps with the next unit's decode, and
  each intermediate frame's read-back (§The read-back's share in `README.md`): a lower bound on the product's jump, by the
  read of one frame at most (D). `draw` and the depth read are per frame, as at G 1.
* **Fills at G 8** queue every unit at once, as at G 1; a decoder takes whole groups, dealt in turn (group *k* to decoder
  *k* mod 3 in `fill3`), as the downloader gives a group to the decoder that took its key. 50 slices are 7 groups, so
  `fill3`'s decoders hold 18, 16 and 16 slices (D).
* **Order and length**: the four sets in every round, A B B A, as §23.2. The phone run doubles: theory 30–60 min for 8
  rounds. `hwdbt.html?rounds=8&g=1` or `&g=8` runs one group length alone, in two sittings if needed.

**What theory predicts at G 8** (T, before any run; the G 1 rows of §23.1 stand):

| quantity | hardware | software | refuted if |
| --- | --- | --- | --- |
| delta units | every delta unit decodes, `RGBA`, each frame out before the next unit is sent (a decoder must take inter frames: AV1 Main) | every unit `I420P10`, luma equal to dav1d's | a hardware run times out on a delta unit with one in flight (then the decoder holds a frame back, and the product's 2 s stall guard would flush every unit of a group) |
| `own` of a delta unit against a key unit, same size | about equal: a hardware decoder's time is per pixel, not per frame type (§22.2's b) | 0.8–1.1 × a key's: §The read-back's share measured 76–85 ms to the output for G 8's mixed units at `full` on this host against §23.3's 84 ms for G 1's keys (M, cloud) | hardware delta `own` above 1.5 × key `own`; software outside 0.6–1.3 × |
| `output` at G 8 against G 1, same size | about the mean units a slice needs: positions 0–7 equally likely, (1 + 8) / 2 = 4.5 ×, so `full` 32–176 ms, `crop` 18–72 ms (from §23.1's G 1 bands) | 4.5 ×: `full` 380–815 ms, `crop` 95–200 ms | the median ratio over rounds below 3 × or above 6 × (then a unit's cost depends on its position, and the per-position rows say how) |
| `fill1`, `fill3` at G 8 against G 1 | about equal (the same pixels a second; T) | `fill1` about equal; `fill3` lower by up to 1.2 ×, three decoders holding 18, 16, 16 slices against 17, 17, 16 (D) | hardware G 8 `fill3` below 0.7 × its G 1 (then whole groups do not spread over instances as single slices do) |
| depth, delta frame | as §23.1's G 1 row: the depth read does not depend on how the frame was predicted | 256 or fewer, as G 1 | a G 8 frame's distinct levels outside ±10 % of the G 1 frame's at the same size and arm |

A latency claim at G 8 is a jump's, and says nothing of a fill's rate: the two are read apart (§23.2).

**The dry run** (M, headless, software only; run 2026-12-07 in one cloud container, 4 cores, x86-64, no GPU, headless Chromium
with SwiftShader, 2 rounds, the first 12 slices of `dbts_b1`, depth slice 6; units from `ingest/tools.sh`'s aomenc 3.15.1 and
dav1d 1.5.4, the G 1 sets byte for byte §23.3's sizes; rows and the test's output in
[`hardware-dbt/g8-2026-12-07/`](hardware-dbt/g8-2026-12-07/)). It shows the tool counts what §23.4 defines; it says nothing about
a phone or a hardware decoder.

| software arm (M) | bytes, 12 slices | `own` ms, key / delta, median | `output` ms, median (quartiles) | `output` by position 0 … 7, median | `fill1` / `fill3` slices/s |
| --- | --- | --- | --- | --- | --- |
| `full G 1` | 5 636 600 | 98.2 / — | 98.2 (91.0–103.5) | — | 10.5 / 25.5 |
| `full G 8` | 5 518 965 (−2.1 %) | 98.2 / 105.3 | 400.9 (225.7–630.5) | 98, 209, 310, 415, 529, 635, 749, 853 | 9.3 / 13.4 |
| `crop G 1` | 2 656 487 | 40.8 / — | 40.8 (38.9–44.6) | — | 21.6 / 58.1 |
| `crop G 8` | 2 600 633 (−2.1 %) | 42.0 / 46.2 | 176.4 (107.8–275.2) | 42, 96, 140, 186, 245, 294, 343, 389 | 22.6 / 32.6 |

* A delta unit costs 1.07–1.10 × a key unit here (M, software), so a slice's latency grows by about one unit a position, and
  the G 8 median over slices 1 to 11 is 4.1 × (`full`) and 4.3 × (`crop`) G 1's: inside §23.4's 3–6 × band, on software.
  The 12 slices are positions 0–7 and 0–3, so the dry run's mix is not the phone's 50 slices' (D).
* `fill3` at G 8 is about half G 1's because 12 slices are two groups, so only two of the three decoders work (8 and 4
  slices, D); 50 slices are 7 groups and keep all three busy. Not a prediction tested.
* Every software slice's luma equalled dav1d's, G 8's delta frames included (192 of 192), all `I420P10`; the depth slice, a
  delta frame at G 8, kept 255 levels at `full` and 161 at `crop` (G 1: 254 and 160), largest 2.19 codes off the view's luma,
  18 and 17 greys in the narrow window: the 8-bit path of §23.3, as the prediction's last row says.
* The hardware arm: refused at every set (`OperationError`, 48 runs recorded), as §23.3.

**The mutants at G 8** (`hwdbt.test.mjs`, interleaved A B B A with the arm they mutate; 24 of 24 claims pass as written):

| mutant | put | moved | killed |
| --- | --- | --- | --- |
| `nochain` (new) | a slice's own unit alone as its latency | the check that each G 8 slice's `output` is its group's `own` from the key through it fails on the mutant's runs and holds on the base arm's | yes |
| `fixed` | 20 ms held in every `output` | `own` +17.5 to +23.8 ms at every set; G 1's latency +17.5, +19.2; G 8's latency moves 26.7 and 17.4 ms a unit of its group through it (the per-slice move over position + 1, median) | yes |

The `fixed` mutant's first G 8 claim compared the paired median of `output` with 20 × the median slice's units (80 ms) and
failed at 92.0 and 85.7 ms: a median of sums is not the sum of medians, since the base chain grows with position too. It was
rewritten as the move a unit, slice by slice, and the whole test run again; the first run's rows are kept in
[`first/`](hardware-dbt/g8-2026-12-07/first/). The claim "G 8's slice latency is above G 1's" is a sanity check only: the
`nochain` mutant (101 ms against 89) would pass it. The `nochain` and `fixed` claims are what hold the count.

**Fixtures and limits.** One DBT volume of one dataset (`dbts_b1`, system B), 12 of its 50 slices (positions 0–7 and 0–3), Q 8,
G 1 and G 8; one container's CPU, a software GL; 2 rounds. The latency is the units' decode to output summed, without the
product's read-back of each intermediate frame. Nothing here is a phone's number; the phone run is §23.2's command, both group
lengths in one page.

## 24. What the hardware decoder saves in energy, and whether a sitting can tell, 2026-12-07

*Theory from Android's and the kernel's sources, a pre-registered phone cell and its reader, dry-run on a modelled battery and
in headless Chromium; nothing run on a phone, nothing in the product. Labels as §20 (S, D, M, T); a number with no source is
marked **assumed**. Row HW-ENERGY-PROTOCOL.*

**The question.** At ultrasound's 552 × 421 (0.23 MP) the hardware decoder is not predicted faster than software: §22.2's
crossover is anywhere from 0.05 to 1.3 MP. Its likeliest gain there is energy, and no cell reads energy: the protocols read
the battery's temperature only. What can Android tell a laptop about the phone's power without root, how large is the
difference between the arms likely to be, and can one sitting resolve it?

**In one paragraph.** The shell can read the battery's charge counter and instantaneous current (sysfs or the health HAL's
dump), with a resolution and update rate that no source gives for the S23: a short probe on the phone measures them. Theory
puts the software decode of an ultrasound cine at 22–330 mW and the hardware path's at 3–122 mW, so the difference could be
either sign; for the DBT view at two slices a second it puts software 35–1 200 mW above hardware. On a modelled battery
(its noise assumed), six interleaved rounds of three-minute blocks resolve a difference of 100 mW or more in 17 to 20 seeds of 20,
about a third of the time at 50 mW (the pair's one verdict, both readings combined as §24.4 registers; corrected 2026-12-07 from
"18 to 20" and "half", which counted each reading alone), and call equal arms a tie only when the phone's own draw varies by about 1 % a block. So a cell is
pre-registered (§24.4): DBT, which theory says resolves, runnable now; ultrasound once its arms take a duration. A result under
about 100 mW reads *undecided* or *tie*, which bounds the gain without measuring it.

### 24.1 What Android gives a laptop without root (S)

| reading | where | its meaning, verbatim | resolution, update |
| --- | --- | --- | --- |
| charge counter | `BatteryManager.BATTERY_PROPERTY_CHARGE_COUNTER` (an app's API) | "Battery capacity in microampere-hours, as an integer." | not stated: "the exact properties, resolution of property values, and update frequency available for a specific device depend on: Fuel gauge hardware [...]" (AOSP, *Measure device power*) |
| current | `BATTERY_PROPERTY_CURRENT_NOW` | "Instantaneous battery current in microamperes, as an integer. Positive values indicate net current entering the battery from a charge source, negative values indicate net current discharging from the battery." | the same |
| average current | `BATTERY_PROPERTY_CURRENT_AVERAGE` | "The time period over which the average is computed may depend on the fuel gauge hardware and its configuration." | not used: its window is unknown |
| energy counter | `BATTERY_PROPERTY_ENERGY_COUNTER` | "Battery remaining energy in nanowatt-hours, as a long integer."; `getLongProperty`: "the property value, or Long.MIN_VALUE if not supported." | needs an app; not used |
| the same from the shell, fresh | `dumpsys android.hardware.health.IHealth/default`: `Health::dump` calls `battery_monitor_.dumpState(fd)` (`health/aidl/default/Health.cpp:236–237`) | `v = getIntField(mHealthdConfig->batteryChargeCounterPath);` `snprintf(vs, sizeof(vs), "charge counter: %d\n", v);`, and `"current now: %d\n"` from its path; `"level: %d voltage: %d temp: %d\n"` from the cached state (`healthd/BatteryMonitor.cpp:713–762`, AOSP main) | the counter and current read from sysfs at each call (D, from the code) |
| the same, sysfs | `/sys/class/power_supply/battery/{charge_counter,current_now,voltage_now,temp,status}` | `current_now`: "Reports an instant, single IBAT current reading for the battery. This value is not averaged/smoothed." "Valid values: Represented in microamps. Negative values are used for discharging batteries, positive values for charging batteries"; `voltage_now`: "Reports an instant, single VBAT voltage reading for the battery." (kernel, `Documentation/ABI/testing/sysfs-class-power`) | whether the shell may read it is the vendor's SELinux policy: not documented (T); some kernels report mA where the ABI says µA (T): the reader decides by magnitude |
| `dumpsys battery` | `BatteryService.java` | `pw.println("  Charge counter: " + mHealthInfo.batteryChargeCounterUah);`, `voltage:`, `temperature:`; no current | the framework's cached copy: healthd polls "periodic_chores_interval_fast [...] The default value is 60 (1 minute)" (`healthd.h`), so a reading may be a minute old unless a uevent refreshed it (T) |
| `cmd battery get -f counter` | the same service | "-f: force to get the latest property value." `current_now` only behind `batteryServiceSupportCurrentAdbCommand()` | forces a HAL update each call; not used (its broadcast would be load in the block) |
| batterystats | `dumpsys batterystats` | "The Android framework multiplies the current by the time for which the subsystem was active and computes the mAh value, which is then used to estimate the amount of battery drained" (AOSP, *Measure power values*) | a model from the maker's `power_profile.xml`, not a measurement: not used |
| power rails | Perfetto `android.power` | battery counters "require[...] the presence of power-management hardware on the device. This is available on most Google Pixel smartphones."; ODPM: "This hardware is not yet available on most production phones." | not assumed on the S23 |

**What a gauge resolves** (S, AOSP *Measure device power*, a Nexus 6's MAX17050, the only gauge it details): "CURRENT_NOW
resolution 156.25 uA, update period is 175.8 ms." "CHARGE_COUNTER (accumulated current, nonextended precision) resolution is 500
uAh". "the offset current should be better than 1.5 mA"; "For best results, we recommend measuring greater than 20 mA."; "Ensure the
starting battery charge is the same for each device to avoid differing fuel gauge behavior at different points in the battery
discharge curve." "most inaccuracies specific to the fuel gauge and sense resistor are consistent between test runs, making
comparisons between identical devices useful." The S23's gauge is in none of these: §24.4's probe measures its step and update.

**The charger.** "If the device is plugged to a USB cable, you will likely observe a positive instantaneous current and an
increase of the total charge" (Perfetto); "Disconnect your device from your computer so that you are only drawing current from
the device's battery." (Android, *Profile battery usage with Batterystats*). So the cable is out and adb runs over Wi-Fi:
"Android 11 (API level 30) and higher support deploying and debugging your app wirelessly from your workstation using Android
Debug Bridge (adb)." `dumpsys battery unplug` is no substitute: "Force battery unplugged, freezing battery state." freezes the
framework's view while the battery still charges (D, from the help text). Every other cell of the round runs with the cable in,
so "on battery" there meant the framework's state, not the charge (D).

### 24.2 The expected difference (T)

| load | software arm | hardware arm (W) | software minus hardware |
| --- | --- | --- | --- |
| ultrasound cine, 552 × 421 at 32 a second (7.4 MP/s) | 2.3–6.9 ms of CPU a frame (§22.2: a under 2 ms, b 10–21 ms/MP at 0.23 MP; CPU taken as latency at a size where dav1d runs few threads, T) → 74–221 ms a second; at 0.3–1.5 W a busy core (**assumed**): 22–330 mW | the hops and the shared image (§22.1 steps 0–3, 8) at 0.3–1.5 ms of CPU a frame (**assumed**: §22.1 names the hops, not their CPU) → 3–72 mW; the chip at 7.4 MP/s, a small share of its declared rate, ≤ 50 mW (**assumed**): 3–122 mW | −100 to +327 mW; at the bands' midpoints +114 mW. Theory does not give the sign |
| the element (E), the same cine | — | no script and no WebGL a frame; Chrome's media pipeline into the compositor | E at or below W (T), by an unknown amount |
| DBT view, `full` 2560 × 3328, two slices a second (paced, §24.4) | 0.1–0.4 s of CPU a slice (**assumed**; the cloud's `fill3`, 30.4 slices a second on 4 cores, bounds a slice at **at most** 4 / 30.4 = 0.13 core-seconds, §23.3, M, x86, its cores not shown saturated; corrected
2026-12-07 from "at least": the band rests on a phone's slower cores, assumed) → 0.2–0.8 of a core: 60–1 200 mW | the chip 4–31 ms a slice (§22.2's b at 8.52 MP) at ≤ 0.3 W (**assumed**) and the hops: ≤ 25 mW | +35 to +1 200 mW: hardware cheaper |

The phone's own draw beside it, screen on with the page open: 0.8–1.5 W (**assumed**; the probe reads it). Each arm's draw also
moves the screen's refresh and the GPU's clocks, which are part of the path and not separated here.

### 24.3 What a sitting can resolve (D, on a modelled battery)

A difference of 100 mW at 3.9 V is 25.6 mA, so 1.28 mAh over a three-minute block: about one step of a counter that counts in
1 mAh (the Nexus 6's 500 µAh, §24.1, is the only step a source gives). Reading the counter at the block's edges is then mostly
quantisation; `energy.py` reads it by the least-squares slope of every second's reading over the block, and the current as the
mean of every second's |I| × V. A modelled battery (`energy.py synthetic`: a counter in 1 000 µAh steps refreshed every 10 s,
the gauge's sample noise 1.5 mA as the MAX17050's, and the phone's own draw varying by 1 % or 3 % from block to block,
**assumed**) reads a steady 1 W by the slope within 10.3 mW in every block at a 1 s refresh, 12.2 mW at 10 s, 33.8 mW at 20 s and
91.4 mW at 30 s; edge reads are 68.0 mW off at a 1 s refresh, and as good as the slope only where the refresh divides the block
exactly, which the model's exact timer makes common and a phone need not (M on the model, 12 blocks a refresh;
[`hardware-energy/slope-vs-edges-2026-12-07.txt`](hardware-energy/slope-vs-edges-2026-12-07.txt), its script beside it).

Over 20 seeds a cell, 6 rounds of 180 s blocks, the verdict rule of §24.4 (threshold 50 mW), raw rows in
[`hardware-energy/sweep-2026-12-07.txt`](hardware-energy/sweep-2026-12-07.txt), `lab/devices/energy_sweep.sh` (D):

| true difference | load spread a block | counter: verdicts in 20 | current: verdicts in 20 | **the pair (§24.4)**: verdicts in 20 |
| --- | --- | --- | --- | --- |
| 0 mW | 1 % | tie 19, undecided 1 | tie 20 | tie 19, undecided 1 |
| 0 mW | 3 % | tie 1, undecided 19 | tie 4, undecided 16 | undecided 20 |
| 50 mW | 1 % | right arm 11, undecided 8, tie 1 | right arm 10, undecided 9, tie 1 | right arm 7, undecided 13 |
| 50 mW | 3 % | right arm 6, undecided 13, tie 1 | right arm 7, undecided 12, tie 1 | right arm 6, undecided 13, tie 1 |
| 100 mW | 1 % | right arm 20 | right arm 20 | right arm 20 |
| 100 mW | 3 % | right arm 18, undecided 2 | right arm 19, undecided 1 | right arm 17, undecided 3 |
| 200 mW | 1 % and 3 % | right arm 20 | right arm 20 | right arm 20 |

The last column is the one §24.4 reads (added 2026-12-07 by HW-ENERGY-PROTOCOL-FIX, the review's B1: the reader printed a
verdict per reading and left the pair's rule to the hand; rerun at the fixed reader,
[`hardware-energy/reader-fix-2026-12-07/sweep.txt`](hardware-energy/reader-fix-2026-12-07/sweep.txt), its `verdict` rows, where *the readings disagree* is the undecided kind; the same counts as the review's). No seed called the wrong arm. **So**: the DBT cell resolves over nearly all of theory's band (35 mW, its floor, would not);
the ultrasound cell resolves |Δ| ≥ 100 mW, about the upper half of theory's band, and otherwise bounds the gain below about
100 mW, under a tenth of the phone's assumed screen-on draw. The model leaves out drift that runs across blocks (heat, the
battery's voltage over two hours), which the Williams order balances to first order only, adb's own draw over Wi-Fi (the same
every block), and the refresh rate. If the probe finds the phone's spread above 3 %, the 50–100 mW region reads undecided. The model's per-sample current noise is
the gauge's 1.5 mA, but `current_now` is "an instant, single IBAT current reading" (§24.1), so one sample a second under a load
that decodes in bursts spreads by the load (T): at 100 mA a sample, **assumed**, the pair resolves 100 mW in 18 and 12 seeds of
20 (1 %, 3 %) and 50 mW in 3 (D, the review's sweep, `claude/work-ledger:docs/queue/HW-ENERGY-PROTOCOL-REVIEW/sweep-combined.txt`):
resolution lost, no wrong arm. The run's own samples show the spread; a probe under load is not registered.

### 24.4 The cell (pre-registered 2026-12-07 by row HW-ENERGY-PROTOCOL; run by a local session with the phone)

* **Phone**: the Galaxy S23 of §19, Chrome as installed (the arms' rows record the user agent); **the cable out, adb over
  Wi-Fi**; the battery between 80 % and 40 % (a block that starts under 40 % ends the cell: the gauge's discharge curve, §24.1);
  screen on at a fixed manual brightness, Do Not Disturb, power saving off, Bluetooth and mobile data off, Wi-Fi on; the
  battery ≤ 33 °C before the probe (`claude/view-feel:docs/phone-rows/view-feel.md` §5's cool rule).
* **Stage 0, the probe** (10 min, the floor page `lab/devices/energy-idle.html` open): `energy.py probe` records which source
  answers (sysfs first, then the health HAL's dump), the counter's step and update interval, the current's unit, the status of
  every sample and the two five-minute halves' power: the floor, and a first look at the spread. It stops if no source answers;
  a status other than *Discharging* stops the session (the cable is in). Nothing below changes on its numbers but one rule:
  a counter refreshed every 20 s or less often is not read (§24.3: the slope's error passes 30 mW there), the current alone
  gives the verdict, said so. It also records adb's median and highest read latency and the source's raw text once.
* **Cell D, DBT** (runnable now): arms `prefer-hardware` and `prefer-software` on `hwdbt.html?pace=2&g=1&size=0`, two slices of
  `dbts_b1` `full` G 1 a second, each decoded and drawn into its `RGBA16F` texture off screen, round-robin over the 50 slices;
  `lab/devices/energy-arms-dbt.json`. 6 rounds, the order a Williams design (A B, B A), 12 blocks.
* **Cell U, ultrasound** (runnable once its arms take a duration): arms W (`prefer-hardware`, drawn as §5.1's *frame*), S (the same with
  `prefer-software`: SW-ARM-COSTS's arm) and E (the element looping, cell M's arm, ELEMENT-PLAY-PROBE), on `uscine_crc1`'s V
  form, each looping at 32 frames a second until the block ends, the clip at the same size and place on the same dark page in every
  arm (OLED power follows what is shown, T). Its arms file is written by PHONE-CARD-COMPLETE from those rows' pages. 6 rounds,
  Williams for three arms (every order once), 18 blocks. The floor is stage 0's.
* **A block**: Chrome stopped, the arm's URL opened, 30 s to load and settle, **180 s read**, Chrome stopped, 30 s rest; the
  reader samples on a fixed 1 s grid from the laptop's clock, which also marks the blocks: a read slower than a second skips a
  tick and never shifts the grid.
* **Reading** (`energy.py read`): each block's power two ways, the counter's slope × the mean voltage and the mean |I| × V; per
  round, each pair of arms' difference; over rounds, the median and the lowest and highest. **First (or second) costs more**:
  every round on one side of 0 and the median at least 50 mW past it; **tie**: every round within ±50 mW; else **undecided**.
  The two readings must give the same verdict, or the pair reads *undecided: the readings disagree*; `read` prints that one
  verdict a pair and writes it to `report.json`'s `verdicts`. The counter's update interval is the median spacing of its
  changes over the run's own samples; at 20 s or more the counter is dropped and the current alone gives the pair's verdict,
  said so on its line. With 6 rounds the lowest and
  highest hold the median of the rounds' distribution with probability 1 − 2 × 0.5⁶ = 96.9 % (D; the assumptions of §22.3's
  interval). 50 mW is about 5 % of the assumed screen-on draw: a smaller difference is not worth a path.
* **Void**: a block with any sample not *Discharging* (charging), or a counter that steps up anywhere in it (a gauge's
  recalibration while *Discharging*), or with under 80 % of its grid's ticks sampled (adb lost or slow); a void block takes its
  round out of every pair it is in.
* *Amended 2026-12-07 by HW-ENERGY-PROTOCOL-FIX, before any phone row, where the review's B1 and B2 touch the protocol*: the
  pair's one verdict coded and the counter's 20 s rule applied by `read` (B1); the 1 s grid, the floor counted against it, and
  adb's latency in the probe (B2); a rising counter voids on any step, not on the block's slope (N4). Nothing else changed.
* **Recorded, not judged**: the battery's temperature at each block's start and end; the arm pages' rows (DBT: slices fed,
  decoded, late and their `format`, so a hardware block that came out `I420P10` was not hardware, §23.2); the device log's
  decoder names per block, as §23.2 reads them.
* **Confounds** named: the charger (the cable out, every sample's status); heat (start ≤ 33 °C, the Williams order, temperatures
  recorded); the discharge curve (80–40 %); the screen (one brightness, the same picture in each arm); the refresh rate and the
  GPU's clocks (part of each path; not separated); background work (its spread is what the rounds measure).
* **Time**: probe 10 min, D 48 min, U 72 min (blocks of 4 min with settle and rest), about 2 h 10 min with a rest between: a
  sitting of its own, on battery. Its use about 2.6 Wh of the battery (D, at an assumed 1.2 W), about a sixth of a full charge.
* **Commands** (the laptop; the phone paired once for wireless debugging, Settings › Developer options):

  ```bash
  adb pair PHONE_IP:PAIR_PORT && adb connect PHONE_IP:PORT && export ANDROID_SERIAL=PHONE_IP:PORT   # then the cable out
  export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=') E=$ROWS/energy
  mkdir -p $E && python3 lab/devices/collector.py --studies $E --wt $E --out $E/page --host 127.0.0.1 --port 8765 &
  adb reverse tcp:8765 tcp:8765
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
  # the runner page sets the cookie; if it does not open, adb reverse is not served over Wi-Fi: stop here
  adb shell 'settings put system screen_brightness_mode 0; settings put system screen_brightness 128; settings put system screen_off_timeout 1800000'
  adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/energy-idle.html" com.android.chrome
  python3 lab/devices/energy.py probe $E/probe --seconds 600
  python3 lab/devices/energy.py run $E/dbt --arms lab/devices/energy-arms-dbt.json --rounds 6 && python3 lab/devices/energy.py read $E/dbt
  # cell U, once its arms file exists:
  python3 lab/devices/energy.py run $E/us --arms $E/energy-arms-us.json --rounds 6 && python3 lab/devices/energy.py read $E/us
  adb logcat -v epoch -d > $E/logcat.txt; adb reverse --remove tcp:8765
  ```

* **What it decides**: whether, on this phone, the hardware decoder spends at least 50 mW less than software on the DBT view at
  two slices a second and on an ultrasound cine, and where the element sits; beside the latency cells it lets the owner weigh W
  against S and E (the choice is the owner's). Nothing past this phone, these fixtures, this brightness and the 80–40 % band.

### 24.5 The reader and its dry runs (M, a modelled battery and headless Chromium; no phone)

`lab/devices/energy.py` (`probe`, `run`, `read`, `synthetic`) and `energy_test.py`, 2026-12-07 in one cloud container. The
test's claims, all passing: the Williams order puts every arm once in a round and each ordered pair adjacent equally often
(2, 3 and 4 arms); a planted 150 mW reads 159.1 mW on the counter and 153.7 mW on the current, *second costs more*; equal arms
read *tie* on both; 30 mW under 8 % load noise reads *undecided*; a median past 50 mW with one round across 0 reads *undecided*,
either arm; a current in mA reads the same power as in µA; a charging block is void and its round leaves the pair; a counter in
1 000 µAh steps every 10 s reads within 30 mW of each block's 1 000 mW (7.9 mW, 6 blocks); a minute's gap in the samples voids the block. Nine
mutants of `energy.py`, each killed by a claim: the order made naive (4 arms: each pair adjacent 3 times, not once), the unit's
detection removed, the charging void removed, the slope replaced by the counter's first and last changes, the samples' floor
removed, the tie rule removed, and each sign rule reduced to its median (three mutants).

The DBT arm's page (`hwdbt.html?pace=`) in headless Chromium 158 with SwiftShader, `dbts_b1` `full` G 1, 12 slices (§23.3's
units, rebuilt at G 1 and G 8 by `make_dbt_units.py --slices 12`; raw in
[`hardware-energy/paced-dry-run-2026-12-07/`](hardware-energy/paced-dry-run-2026-12-07/)): the software arm at two slices a
second for 6 s fed 12, decoded and drew 12, none late, all `I420P10`; the hardware arm's `configure` was refused
(`OperationError`, no hardware decoder here) and recorded in its row. Mutants: a pace of 40 a second, above this decoder's
rate, read 115 of 120 slices late (killed: the late count sees an arm that cannot keep the pace); the first version closed the
decoder without waiting for its last output and read 11 of 12 (the test's claim failed, the arm now flushes first). On a phone,
a hardware block whose rows show a refusal or `I420P10` frames is not a hardware block.

**The reader's fix** (2026-12-07, HW-ENERGY-PROTOCOL-FIX, the review's B1 and B2; raw in
[`hardware-energy/reader-fix-2026-12-07/`](hardware-energy/reader-fix-2026-12-07/)). Six claims written first, all failing on the
old reader (`before-fix.txt`): one verdict a pair, printed once; the readings made to disagree read *undecided: the readings
disagree*; a counter changing every 30 s, made to read the arms alike, is dropped and the current gives the verdict; a counter
stepped up 5 mAh inside a *Discharging* block voids it; with adb stubbed at 0.5 s a read, an 8 s block keeps 8 samples (the old
sampler: 5, void) and `probe` takes 6 in 6 s and reports the latency. 20 of 20 claims pass (`after-fix.txt`). Six mutants of
the fix, each killed (`mutants.py`, `mutants.txt`): the disagreement ignored, the 20 s rule removed, the sampler back to 1 s
after each read, the rising step not voided, the latency not reported, the pair's line not printed. The review's own check
(`sampler_latency.py`, 30 s blocks) at the fixed reader: 0.3 s and 0.5 s a read keep 30 samples in every block, none
void (the old sampler: 23 and 20, void; `sampler-latency.txt`). The earlier nine mutants were not scripted and
were not re-run; the fourteen earlier claims still pass.

**Fixtures and limits.** A modelled battery whose noise is assumed, not measured; a stubbed adb with a fixed latency; one
container's software decode and a software GL. Nothing here is a phone's number.
