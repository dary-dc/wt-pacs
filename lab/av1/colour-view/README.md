# colour-view — a colour AV1 view: forms a (4:2:0) and b (4:4:4) measured

Today's view (the AV1 picture a reader sees first) is made only for grey series. A colour series gets no view, so it opens on its
exact frames alone (`docs/queue/COLOUR-VIEW-OPTIONS.md` on `claude/work-ledger`, item 1). This folder checks whether a colour view
is worth building. It measures two forms: a, YCbCr 4:2:0 (the form every decoder takes), and b, 4:4:4. The protocol and its
rule were pushed before any row ([`protocol.md`](protocol.md), `76d68256d`), and the two changes made since are dated there.

```bash
BUILD=$PWD/lab/.av1-build ingest/tools.sh                     # pip: meson ninja scipy xxhash
PYTHON=python3 OUT=lab/av1/data lab/av1/fetch_data.sh usrgb_apollo usrgb_crc usrgb_aml usrgb_mel usrgb_lca usrgb_stad us_liver
python3 lab/av1/colour-view/forms.py lab/.av1-build lab/av1/data/SET WORK ROWS.jsonl          # us_liver: --g 8
python3 lab/av1/tools/ingest_coded.py lab/.av1-build lab/av1/data/SET EXACT --codec htj2k     # the exact series' bytes
PLAYWRIGHT_BROWSERS_PATH=DIR NODE_PATH=/opt/node-tools/node_modules node lab/av1/colour-view/decode.mjs WORK ROWS.jsonl 6 usrgb_mel usrgb_crc
python3 lab/av1/colour-view/summary.py rows/forms-2026-12-06.jsonl rows/exact-2026-12-06.jsonl rows/decode-2026-12-06.jsonl
python3 lab/av1/colour-view/recheck.py lab/av1/data/usrgb_*                                  # post hoc: the upsampling
```

Firefox is Playwright's own build, installed into `DIR` next to links to the preinstalled Chromium (see `lab/element/README.md` at `95d3f2973`
on `claude/us-element`).

## Results, 2026-12-06 (*measured*; every table is in [`rows/summary-2026-12-06.md`](rows/summary-2026-12-06.md))

**Fixtures and limits.** The verdict rests on six sets of `usrgb_*` stills, 8 stills each, 960 × 720 to 1552 × 970, stored
uncompressed (*sound*). They come from six collections, none of them breast, and they are stills, not a cine. `us_liver` (70
frames, coded at G 8) checks only that the path works, because it is lossy-sourced. `usb_cine_rgb` is owed: its host answered
504. Each set ran once, on one 4-core x86-64 cloud host. The encoder was aomenc 3.15.1 with the view's settings; the reference
decoder was dav1d 1.5.4. Decode was timed with WebCodecs in headless Chromium 158 and Firefox 155, software only, one cell at a
time, 6 interleaved rounds. The host did not saturate: each decode ran on one thread while the other cores idled.

| at Q 8, the six sound sets | form a (4:2:0) | form b (4:4:4) | grey view g of the same luma |
| --- | --- | --- | --- |
| bytes / exact HTJ2K | 0.158–0.293 | 0.231–0.319 | 0.132–0.292 |
| bytes against g | 1.00–1.20× | 1.01–1.75× | 1 |
| PSNR inside the colour region, R / G / B, median set | 36.3 / 42.8 / 32.3 dB | 46.3 / 47.3 / 45.2 dB | luma, whole frame: 51.2 dB |
| thin coloured marks (1–2 px): p99 error, set medians | 49–75 levels | 8–12 levels | — |
| decode, ms a frame (1024 × 768 · 1400 × 1050) | Chromium 8.2 · 13.4; Firefox 7.0 · 12.0 | Chromium 12.1 · 16.3; Firefox refused | — |

* **Bytes: colour costs little.** At Q 8, form a costs 0–20 % more than the grey view of the same pictures. The most coloured
  set, `usrgb_crc`, is the 20 %; `usrgb_mel` and `usrgb_lca`, which are nearly grey, cost 0–2 %. Q 16 and Q 24 give the same
  ratios. Form b costs a further 0–46 % over a.
- **Picture: 4:2:0 itself is the loss, not the quantizer.** Form a's subsampling with no coding at all (`a-uncoded`) keeps
  only 0–2 dB more inside the colour region than form a coded at Q 8, and 1–5 levels less error on thin marks. Coloured marks one or two pixels wide come
  back 49–75 levels off at p99, against 8–12 for form b. Inside the colour region, form a is 7–29 dB below the grey view's luma.
  The largest drops are on `usrgb_mel` and `usrgb_lca`, whose "region" is only coloured labels and icons (0.1 % and 2.5 % of
  the frame).
* **Decode: both forms are cheap.** Form a decodes in both browsers, as `I420` in Chromium and `BGRX` in Firefox, in 7–13 ms a
  frame. Firefox 155 refuses form b. `isConfigSupported` answers false for `av01.1`, and decoding anyway throws
  `NotSupportedError`.
* **Re-checked once for losing to its implementation** (*post hoc*, [`recheck.py`](recheck.py)). Upsampling the chroma
  bilinearly instead of by nearest neighbour moves the region's PSNR by −0.8 to +1.1 dB and the thin marks' p99 by −2 to +7
  levels (worse with bilinear on three sets). The verdict does not depend on it.

**Verdict, by the pre-registered rule: not worth building as written.** Rule 1 (bytes) holds on 6 of 6 sets, and rule 4 (form a
decodes in both browsers) holds. Rule 2 fails on 6 of 6: the colour region keeps less than the grey view's bar. Rule 3 says thin
marks fail in a on 6 of 6, and form b cannot replace a while Firefox refuses it. Form b also misses rule 2's bar, by 3.7–8.1 dB on
the six sets (its worst channel), even though it is far closer than a. The bar compares the region's PSNR with the whole frame's luma PSNR.
Coloured areas are the busiest part of the frame, so this bar is strict for any form (*derived*). The verdict covers only these
stills, this encoder at Q 8 to 24, and these two engines. Nothing changes in the product.
