# HEVC and H.264 beside AV1 for the ultrasound view

The question: AV1 has no DICOM transfer syntax, HEVC and H.264 have, and both reach more hardware decoders. What would
each give the ultrasound clip's view at equal quality, how far does its hardware decode reach on phones, what licence does
it carry, and what does DICOM require of it? **The direction is AV1** (the product owner, 2026-12-05,
[`../../design/us-element.md`](../../design/us-element.md)): this page informs it and does not reopen it. Every line is
labelled **source** (quoted verbatim, opened 2026-12-06), **measured** (with its fixture), **derived** or **theory**.

## 1. Protocol of the bytes cell (pre-registered 2026-12-06, before any encode)

**Fixtures.** `uscine_crc1`–`3` ([`../../FIXTURES.md`](../../FIXTURES.md)): sound, grey, 8-bit, 552 × 421, 21, 25 and 28
frames, 32 a second; one series of one scanner, B-mode liver, not breast. The only sound clips the lab has; no sound breast
cine exists here. A result claims these three clips and nothing past them.

**One input form for all three codecs**: 8-bit 4:2:0, Y the sample, U = V = 128, full range signalled, the height padded
421 → 422 by repeating the last row (4:2:0 needs an even height in all three). This is the form both hardware paths need
(`us-element.md` §2). Quality is measured on the 552 × 421 crop of Y; the decoded chroma's largest distance from 128 is
recorded.

**The cell: G 8, low delay** (the view's provisional group; no lookahead, no reordered frames, a key frame every 8, as the
product's lossy settings), each encoder at a fixed quantizer swept over its range:

| arm | encoder | settings | sweep |
| --- | --- | --- | --- |
| AV1 | `aomenc` 3.15.1 (`ingest/tools.sh`'s pin) | `ingest/coded-frames/ingest.py` `lossy_args` without `--monochrome`; Y4M input whose `XCOLORRANGE=FULL` sets the full-range flag (`aomenc.c` reads the range from the Y4M header) | `--cq-level` = min = max q in 2, 4, 6, 8, 12, 16, 24, 32, 40, 48 |
| HEVC | FFmpeg 6.1.1's `libx265` 3.5 | `--preset medium --tune psnr --qp N --keyint 8 --min-keyint 8 --no-scenecut --bframes 0 --rc-lookahead 0 --aq-mode 0 --range full --frame-threads 1`, Main profile | QP 4 … 40 by 4, and 2 |
| H.264 | FFmpeg 6.1.1's `libx264` (core 164) | `--preset medium --tune psnr --qp N --keyint 8 --min-keyint 8 --scenecut 0 --bframes 0 --rc-lookahead 0 --aq-mode 0 --range pc --threads 1`, High profile | QP 4 … 40 by 4, and 2 |

A secondary arm per encoder at a slower effort (`--cpu-used=3`; `--preset slower`; `--preset slower`) shows how much of a
gap is the effort setting, so no codec loses to its encoder's speed.

**Bytes**: the coded frames' payload (IVF headers removed; Annex B start codes and the parameter sets kept, as AV1 keeps its
sequence headers). **Quality** per frame on Y: PSNR, SSIM (8 × 8 windows at stride 4, K1 0.01, K2 0.03; *corrected after the run*: the protocol said "as `ffmpeg`'s `ssim` filter", which reads 0.0015 lower on the one cell checked, so the windows are ours), and the noise ratio
e_N ÷ σ, both through the 3 × 3 Laplacian ÷ 6 of [`../../av1/noise-ratio.md`](../../av1/noise-ratio.md), σ by Immerkær's
mean-absolute estimator (√(π/2) · mean |L| ÷ 6) on the source frame.

**Comparison.** Per clip, bytes against mean PSNR for each arm, interpolated linearly in log bytes; HEVC's and H.264's bytes
at the PSNR AV1 reaches at Q 8 (the view's provisional Q) and at Q 16 and 24, as a ratio to AV1's; SSIM and the noise ratio
beside, read at the same points. Encoding is deterministic: one run, no run-to-run noise; the uncertainty is the fixtures and
the settings, said with the verdict. Timed nothing; decoded by FFmpeg (`libdav1d`, its own HEVC and H.264 decoders).

Rows and script: `lab/element/codecs/` (`bytes.py`, `compare.py`, `rows/`).

## 2. The bytes cell: results (measured, 2026-12-06)

The three clips, 74 frames, every arm and quantizer: [`bytes-2026-12-06.jsonl`](../../../lab/element/codecs/rows/bytes-2026-12-06.jsonl)
(192 rows), the per-clip table [`compare-2026-12-06.md`](../../../lab/element/codecs/rows/compare-2026-12-06.md). The decoded
chroma never left 128 in any arm (largest distance 0). Bytes at the PSNR AV1 reaches, the three clips pooled:

| effort | AV1 Q | PSNR (dB, the three clips) | AV1 bytes a frame | HEVC ÷ AV1 | H.264 ÷ AV1 |
| --- | --- | --- | --- | --- | --- |
| default (`cpu-used` 6, `medium`) | 8 | 48.8 | 13 800–14 500 | 1.06 | 1.10 |
| default | 16 | 44.5 | 7 700–8 300 | 1.03 | 1.15 |
| default | 24 | 41.8 | 5 000–5 400 | 1.04 | 1.16 |
| slow (`cpu-used` 3, `slower`) | 8 | 49.1 | 13 600–14 400 | 1.01 | 1.11 |
| slow | 16 | 44.8 | 7 600–8 200 | 1.02 | 1.18 |
| slow | 24 | 42.2 | 5 000–5 400 | 1.04 | 1.20 |

Each clip alone lands within 0.04 of the pooled ratio. At those points SSIM orders the same way and by little (AV1 Q 8:
0.9960, HEVC 0.9955, H.264 0.9955), and the noise ratio sits within 0.05 of AV1's for all three (0.62–0.67 at Q 8, below 1:
the coding error is under the clip's own noise in the Laplacian's band).

**Verdict, scoped.** On three short grey liver clips of one scanner, 552 × 421, 8-bit 4:2:0 at G 8 with low delay and a
fixed quantizer: **HEVC needs 1–6 % more bytes than AV1 at equal PSNR, H.264 10–21 % more**; the slower effort does not
close either gap. Not measured: breast clips (none sound here), longer groups or lookahead, rate control, decode time, and
any hardware encoder. Encoding is deterministic, so the spread is the clips' and the settings', not run noise.

## 3. Hardware decode on phones (source)

* Android, every handheld: "Handheld device implementations MUST support the following video decoding formats and make them
  available to third-party applications: [5.3/H-0-1] H.264 AVC [5.3/H-0-2] H.265 HEVC [...] [5.3/H-0-6] AV1"
  (https://source.android.com/docs/compatibility/android-cdd, Android 17). That MUST does not say hardware; hardware appears
  only in conditions ("if there is a hardware decoder"), and AV1 in hardware is required only of a device declaring a Media
  Performance Class: "[5.1/H-1-14] MUST support AV1 hardware decoder profile, feature and display method corresponding to the
  device's declared Media Performance Class Level." So a new Android phone decodes all three; which in hardware the CDD does
  not say (**derived**).
* Chrome: "Enables support for decoding HEVC video on platforms where hardware (e.g., GPU, media accelerator, etc) for
  decoding HEVC is available (Android 5.0+, macOS 11+, with supported hardware on Windows 8+ and ChromeOS)", from Chrome 107
  (https://chromestatus.com/feature/5186511939567616); Chromium lists "H.265 / HEVC (Proprietary, limited to Google Chrome,
  requires hardware support)" (https://www.chromium.org/audio-video/). So HEVC in Chrome is hardware or nothing; AV1 has
  dav1d in software everywhere (**derived**).
* iPhone: "A17 Pro includes a dedicated AV1 decoder"
  (https://www.apple.com/newsroom/2023/09/apple-unveils-iphone-15-pro-and-iphone-15-pro-max/); "Safari 17.0 adds support for
  AV1 video on devices with hardware decoding support, like iPhone 15 Pro and iPhone 15 Pro Max"
  (https://webkit.org/blog/14445/webkit-features-in-safari-17-0/). HEVC: "on our newest iOS devices with A9 and later [...] we
  have support for HEVC built into the hardware" (WWDC17 session 504 transcript, https://developer.apple.com/videos/play/wwdc2017/504/,
  2017, spoken, not a written list; Apple's current HEIF/HEVC article lists no hardware). So on an iPhone older than the
  15 Pro, AV1 does not play in Safari and HEVC does (**derived**); H.264's reach is wider still and was not sourced here.

## 4. Licensing as published (source; a risk note, not legal advice)

* AV1: "[...] grants Licensee a non-sublicensable, perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable
  (except as expressly stated in this License) patent license to its Necessary Claims [...]"
  (https://aomedia.org/license/patent-license/). It binds the alliance's licensors; claims from outside it were not searched.
* HEVC: two pool programmes, both now under one licensor: "as of December 15, 2025, Access Advance has acquired this HEVC/VVC
  program" (https://www.via-la.com/licensing-programs/hevc-vvc/, $0.30 or $0.20 a unit after 100 000, capped at $30 000 000 a
  year), and HEVC Advance, whose rates are per device or software copy, its categories naming "Mobile Phones" and "medical
  imaging devices" (https://accessadvance.com/topic-what-do-we-license/). Decoders in a phone or a browser are the device's or
  the browser's licence, not ours (**theory**, unverified); an HEVC encoder at our ingest would be ours.
* H.264: "For units 100,001 to 5,000,000 | $ 0.20 ea. | For units 5,000,001 and more | $ 0.10 ea." with the first 100 000
  free (https://www.via-la.com/licensing-programs/avc-h-264/); a free-internet-video exemption was **not found** on today's page.

## 5. What DICOM requires (source)

PS3.6 2026e lists H.264 (`1.2.840.10008.1.2.4.102`–`.106`, each with a "Fragmentable" `.1` form) and HEVC
(".107 | HEVC/H.265 Main Profile / Level 5.1", ".108 | HEVC/H.265 Main 10 Profile / Level 5.1"); "AV1" appears nowhere in
it, and no supplement adding it was found (CP lists not searched one by one). For 8-bit HEVC, PS3.5 §8.2.10: "Photometric
Interpretation (0028,0004) shall be YBR_PARTIAL_420 / Bits Allocated (0028,0100) shall be 8 / Bits Stored (0028,0101) shall be 8"
and "The value of chroma_format_idc for this profile and level is equal to 1, indicating the usage of 4:2:0 content"
(https://dicom.nema.org/medical/dicom/current/output/chtml/part05/sect_8.2.10.html); H.264 §8.2.7 the same photometric and
depth, "MPEG-4 AVC/H.264 compression / High Profile compression is inherently lossy. The context where the usage of lossy
compression of medical images is clinically acceptable is beyond the scope of the DICOM Standard."
(https://dicom.nema.org/medical/dicom/current/output/chtml/part05/sect_8.2.7.html). Neither section mentions monochrome: a grey
clip is stored as 4:2:0 YBR with neutral chroma, the form this cell coded, but **limited range** (`YBR_PARTIAL`), where the
cell signalled full range (**derived**; at limited range 256 grey levels become 220, a loss the view would carry).

So a DICOM transfer syntax would let the view's bytes be stored and exchanged as a standard object; our view is a
derived, labelled preview served beside the exact frame, which no standard asks to be DICOM-encoded (**theory**).

## 6. What this tells the direction

AV1 stays: at equal PSNR it is the smallest of the three on these clips, the only one with a software decoder in every
browser, and royalty-free as published. HEVC would buy the standard transfer syntax and the hardware decoders of older
iPhones, for 1–6 % more bytes, a per-unit licence on any encoder we ship, and Chrome's hardware-only decode; H.264 adds
10–21 % more bytes. If an iPhone without an AV1 decoder must play the clip in the video element, HEVC is the one candidate
measured here that would; that need is the owner's to state, not this page's.

Sources as fetched: [`sources-2026-12-06.md`](../../../lab/element/codecs/rows/sources-2026-12-06.md).
