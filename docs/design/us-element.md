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

## 2. What each path gives and loses

| | today (`prefer-software`) | neighbour (`prefer-hardware`, 8-bit 4:2:0) | element playback |
| --- | --- | --- | --- |
| decoder | dav1d in the browser | the phone's, if the engine agrees: one Galaxy S23 named `c2.qti.av1.decoder` (**measured**, 256², `docs/decode/hardware.md` §19 on `claude/hardware-table`) | the engine's choice; only the device log proves hardware |
| samples back | planes, exact | `RGBA` after the engine's conversion; exact for full-range grey with neutral chroma at 256² (**measured**, 65 536 of 65 536) | none: "The video element never hands back samples" ([`hardware-decode.md`](../video-containers/hardware-decode.md) §1) |
| a check of what is painted | the digest, every frame | grey only, R = G = B = Y (**derived**); none for colour | none |
| window and level | full depth, ours | 8 bits, ours | an 8-bit filter on converted RGB; 483 grey levels arrived as 187 in Chrome (**measured**, [`guide.md`](../video-containers/guide.md) §8) |
| colour | no view (the ingest refuses colour) | the engine's conversion | the engine's conversion |
| cine clock | the view worker's | the view worker's | the element's own |
| a step | one decode from the group's key frame | the same | `currentTime` decodes from the key frame (**theory**: the cost grows with G) |
| the exact frame on request | replaces the view's frame | the same | replaces the video only while paused (**theory**) |
| browsers | every Chromium | Chrome on Android with an AV1 decoder | Chrome plays monochrome in software; Firefox's dav1d wrapper skips monochrome; Safari plays AV1 only with a hardware decoder ([`hardware-decode.md`](../video-containers/hardware-decode.md) §4) |

The neighbour reaches the same hardware and keeps our paint and the grey check; it is measured **beside** the element, not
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
* DICOM: PS3.6 2026e lists no AV1 transfer syntax; its video syntaxes end at "1.2.840.10008.1.2.4.108 HEVC/H.265 Main 10
  Profile / Level 5.1" (JPEG XL and HTJ2K follow, still images)
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part06/chapter_A.html). For it PS3.5 §8.2.11 requires
  "Photometric Interpretation (0028,0004) shall be YBR_PARTIAL_420"
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part05/sect_8.2.11.html).
* Display: "PS3.14 does not specify functions for display of color images"
  (https://dicom.nema.org/medical/dicom/current/output/chtml/part14/chapter_1.html); the FDA's display guidance "also does
  not apply to displays in handheld or mobile devices" (https://www.fda.gov/media/95527/download).
* Lossy pictures: the rules quoted in [`rules-for-showing-lossy-pictures.md`](../client/evidence/rules-for-showing-lossy-pictures.md)
  (ACR: only DICOM's algorithms; MQSA binds DBT, nothing found for breast ultrasound).

So no standard forbids the element for a clip on a phone, and none blesses it: the view stays a labelled preview, the
exact frame the one quality claim.

## 4. Open

| question | what theory predicts | what decides it | evidence so far |
| --- | --- | --- | --- |
| does `prefer-hardware` decode a whole clip, exact, at its rate? | yes for lossless 8-bit 4:2:0 grey; the lossy form at risk (§2) | protocol A | 256² units only, one phone |
| does the element play an AV1 fMP4 clip in hardware without dropped frames? | 4:2:0 Main in hardware where the phone has an AV1 decoder; monochrome in software (**theory**, Chrome's Android path not read) | protocol B | none |
| which shows the first picture sooner? | WebCodecs: the element adds an init segment, MSE's buffering and the compositor (**theory**, unmeasured) | protocol B, cell F | none |

## 5. Protocol A: WebCodecs `prefer-hardware` on a clip (pre-registered 2026-12-06)

**Fixtures.** `uscine_crc1`–`3` (sound, grey, 552 × 421, 21, 25 and 28 frames, 32 a second), each in two forms: **L**,
lossless 8-bit 4:2:0 with neutral chroma at full range; **V**, Q 8 G 8 in the same form. `usb_cine_long` (515 × 512², lossy-
sourced) as a function check only. One phone, its model and Chrome version in the rows; nothing claimed past it.

**Arms.** `prefer-hardware` and `prefer-software`, a fresh decoder each, in ABBA order per round, 8 rounds a clip and form.

**Each frame records** its output `format`, exactness (L: the R plane against the source samples; V: against the luma of the same
frame decoded by the round's software arm, since a view carries no frame digests), and the time from `decode()` to its output. The first decode is
reported apart (a start-up cost: 36–46 ms at 256², **measured**). Then a paced run: the clip three times at 32 a second
from a timer; a frame whose output comes after its due time is **late**.

**The device log** (`adb logcat`) is kept for each round; a round is *hardware* only if it names a hardware decoder
(`c2.qti.*` or the phone's equivalent) and no software one.

**Verdict.** *Yes* for a form: every frame exact in every hardware round and at most 1 % late after the first frame.
*Exact but slow*: exact, more late. *Not exact*: any frame off, with the count. Latency only, as medians with their range
and n. Where it saturates: the warm phone (`claude/view-feel:docs/phone-rows/view-feel.md` §5); the battery's
temperature is logged each round and the rounds interleave so heat falls on both arms. `?mutate` must read every frame not
exact before the run counts.

**Commands.** The forms: L by `lab/av1/tools/ingest_coded.py BUILD DATA/uscine_crc1 OUT --grey8 420` (exists); V needs
`--lossy 8 8` to honour `--grey8 420`, which it ignores today (`ingest.py`'s `lossy` writes 4:0:0; owed). The run: the hardware probe of `lab/devices/` (`hwdecode.js`, on
`claude/phone-tour`) decodes single units today; a clip mode, a paced run and the log capture are owed, written before the phone
with this entry:

```text
lab/devices/hwclip.sh phone CLIP...   the phone over adb: each clip's rounds, its log and temperatures, the rows
lab/devices/hwclip.sh dry             headless Chromium, software only: the page, the rows and ?mutate checked
```

## 6. Protocol B: the element on the phone (pre-registered 2026-12-06)

**Fixtures.** `uscine_crc1`, Q 8 G 8, as a fragmented MP4 (one `moof` + `mdat` a frame), in two forms: **E420**, 8-bit
4:2:0 neutral chroma; **E400**, the product's monochrome. `usb_cine_long` as a function check. The bytes come from the
page's memory, so the network is not measured here.

**Cells.** **P**, playback: each form played three loops at rate 1. **F**, the first picture: E420 against protocol A's
`prefer-hardware` on the same frames, from the first byte handed over to the first frame on screen (`requestVideoFrameCallback`
for the element, the paint's callback for WebCodecs). Order E, W, W, E for 10 rounds, the page reloaded each open; the two
W opens give the A/A spread.

**Each run records** the device log's decoder lines, `getVideoPlaybackQuality()`'s `droppedVideoFrames` and
`totalVideoFrames` after the loops, every `presentedFrames` gap, and the battery's temperature.

**Verdict.** *Hardware*: a hardware decoder named in the log while the clip plays. *Without dropped frames*: no dropped
frame and no `presentedFrames` gap in at least 9 of 10 rounds. First picture: the median paired difference with its range
and n; inside the A/A spread it is a tie.

**Commands.** The fragmenting and the element's page belong to the element probe, owed by its own work, with this entry
and the device log captured as protocol A does:

```text
lab/element/phone.sh play CLIP        cell P on the phone over adb
lab/element/phone.sh first CLIP       cell F, E W W E for 10 rounds
lab/element/phone.sh dry              headless Chromium, software only
```
