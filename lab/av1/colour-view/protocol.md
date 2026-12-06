# The colour view's forms: protocol (pre-registered)

Written 2026-12-06 by the session that runs it (queue row in `docs/lines/codecs.md`), pushed before any row was made. The
question, from `docs/queue/COLOUR-VIEW-OPTIONS.md` item 7 (ii) on `claude/work-ledger` at `f123608a8`: do forms a (YCbCr 4:2:0) and b
(4:4:4) make a colour AV1 view worth building, by bytes against the exact series, picture error on R, G, B, inside
the colour region and on thin coloured marks, and decode time in Chromium and Firefox? Nothing in the product changes.

## Fixtures

* **Sound**: the six `usrgb_*` sets, 8 colour stills each, stored natively uncompressed (`docs/FIXTURES.md`). Each still is
  coded alone (G 1), as a still series' view would be. The verdict rests on these alone.
* **Path check only**: `us_liver` (70 frames, 760 × 421, lossy-sourced), at G 8, the ultrasound group. No verdict on it.
* `usb_cine_rgb` is owed: its host answered 504 on 2026-12-06 12:3x UTC, twice.

## Forms and settings

The encoder line is `ingest/coded-frames/ingest.py` `lossy_args(q, g, 8)` (aomenc 3.15.1, built by `ingest/tools.sh`)
with only the colour arguments changed:

| form | input | arguments replacing `--monochrome --profile=0` |
| --- | --- | --- |
| a | Y4M `420jpeg`, 8-bit | `--profile=0 --color-primaries=bt601 --transfer-characteristics=bt601 --matrix-coefficients=bt601 --color-range=1`... |
| b | Y4M `444`, 8-bit | the same with `--profile=1` |
| g (comparator) | Y4M `420jpeg`, Y only, neutral chroma | today's `--monochrome --profile=0` (the grey view these pictures' luma would get) |

RGB to YCbCr is DICOM's `YBR_FULL` (BT.601, full range: Y = .299 R + .587 G + .114 B, Cb = 128 − .168736 R − .331264 G +
.5 B, Cr = 128 + .5 R − .418688 G − .081312 B), rounded, clipped to 0…255. Form a's chroma is the mean of each 2 × 2 block
(centred siting, Y4M `420jpeg`). Back to RGB with the exact inverse in floating point, chroma upsampled by nearest
neighbour (the cheapest a client does), rounded and clipped. The reference decoder is dav1d 1.5.4 (`ingest/tools.sh`).
Form b at Q 0 is not run: it is lossless only up to the YCbCr rounding, which the exact series already covers.

Q ladder: **8, 16, 24** (`docs/queue-2026-12-05.md` at `f47e4791b`, QG-MODALITY-SURVEY's span), every form, every set.

## Measures, each a frame, then the median over a set's frames

* **Bytes**: the sum of the stream's frame sizes (the IVF payloads), against the exact series: the set coded by the
  product's ingest as HTJ2K (`lab/av1/tools/ingest_coded.py --codec htj2k`), the sum of its frames.
* **PSNR and SSIM on R, G, B**, whole frame. SSIM: Gaussian window σ 1.5, K1 0.01, K2 0.03, L 255, on each channel.
* **The colour region**: a pixel is *coloured* when its chroma distance exceeds 2 (COLOUR-PIXELS's definition,
  `max(|Cb − 128|, |Cr − 128|)` from the original RGB). Coloured pixels in 8-connected components of at least 256 pixels;
  the region is the union of those components' bounding boxes. PSNR on R, G, B inside it; a frame with no region reports
  none.
* **Thin marks**: coloured pixels a 3 × 3 binary opening removes (structures one or two pixels wide). On them: the
  largest and the 99th percentile of the absolute error over R, G, B, and the share of their pixels whose largest
  channel error exceeds 16.
* **Decode time**: headless Chromium (the preinstalled build) and Playwright's Firefox, WebCodecs `VideoDecoder`,
  `hardwareAcceleration: "prefer-software"` as the client asks, each frame decoded alone (keyframes) and flushed, the
  frame's time from `decode()` to its output; forms a and b at Q 8 on `usrgb_mel` (the largest frames but `usrgb_stad`)
  and `usrgb_crc`. Interleaved: 6 rounds, each round runs every (browser, form, set) cell once in an order rotated by
  one each round; 5 warm-up frames discarded a cell. One cell at a time on a 4-core host. A form a browser refuses is
  recorded as refused, with its error.

## The rule, fixed before any row

On the six sound sets at **Q 8**, set by set (a set's median frame):

1. **Bytes**: form a is *near the grey view* when a's bytes ≤ 1.25 × g's bytes, on at least five of six sets.
2. **The colour region**: a's PSNR inside the region, on each of R, G, B, ≥ g's PSNR on luma over the whole frame
   minus 1 dB (colour no worse than the grey view's loss, which is already the view's bar), on at least five of six
   sets that have a region.
3. **Thin marks fail in a** when a's 99th-percentile error on thin marks exceeds both 16 levels and twice b's.
4. **Decode**: a decodes in both browsers.

**Verdict**: *worth building, form a* when 1, 2 and 4 hold and 3 fails on at most one set; *form b instead* when 3
holds on two or more sets and b decodes in both browsers, else *a, with thin marks soft, named*; *not worth building*
when 1 or 2 fails. Q 16 and Q 24 are reported, not judged. A verdict reaches only these stills: six non-breast
collections, stills not a cine, one host.

## Changes after the protocol was pushed, before the verdict

* *2026-12-06, before any row*: aomenc 3.15.1 has no `--color-range`; full range is signalled by the Y4M header's
  `XCOLORRANGE=FULL`, as `ingest.py` already does for grey as 4:2:0. The table above says so.
* *2026-12-06, after the first test frame (post hoc, labelled)*: a row `a-uncoded`, form a's subsampling and
  upsampling with no coding, to separate the 4:2:0 loss from the quantizer's. It enters no rule.
