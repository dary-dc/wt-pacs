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
sequence headers). **Quality** per frame on Y: PSNR, SSIM (8 × 8 windows as `ffmpeg`'s `ssim` filter), and the noise ratio
e_N ÷ σ, both through the 3 × 3 Laplacian ÷ 6 of [`../../av1/noise-ratio.md`](../../av1/noise-ratio.md), σ by Immerkær's
mean-absolute estimator (√(π/2) · mean |L| ÷ 6) on the source frame.

**Comparison.** Per clip, bytes against mean PSNR for each arm, interpolated linearly in log bytes; HEVC's and H.264's bytes
at the PSNR AV1 reaches at Q 8 (the view's provisional Q) and at Q 16 and 24, as a ratio to AV1's; SSIM and the noise ratio
beside, read at the same points. Encoding is deterministic: one run, no run-to-run noise; the uncertainty is the fixtures and
the settings, said with the verdict. Timed nothing; decoded by FFmpeg (`libdav1d`, its own HEVC and H.264 decoders).

Rows and script: `lab/element/codecs/` (`bytes.py`, `rows/`).
