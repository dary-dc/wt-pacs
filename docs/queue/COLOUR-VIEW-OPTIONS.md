state: done
started: 2026-12-03 13:36 UTC
heartbeat: 2026-12-03 13:39 UTC
by: Mx5zvdn2
outputs: findings in this file (`claude/work-ledger`); `docs/lines/codecs.md` §Open on this branch; no code, no build, no PR

## Resume

Done. Read at `claude/eval-release` `c5b811b9b`: `ingest/coded-frames/ingest.py` (`lossy_header`, `lossy_args`),
`ingest/from-parser/src/optimal.rs` (`form`), `client/decode/av1-frame.js`, `av1-webcodecs.js`, `av1-dav1d.js`,
`client/paint/paint-worker.js`; `docs/FIXTURES.md` (§AV1 data, §The ultrasound data search), `docs/av1/series.md` §1 and
note 2, `docs/av1/payload-format.md` (§Representation at ingest, §Optimal quality, §8-bit grey as 4:2:0),
`docs/decode/README.md` §Why, and what would make it exact, `docs/decode/hardware.md` §3–4,
`lab/av1/bytes/colour-transform/README.md`, `docs/av1/noise-point.md`, `docs/client/evidence/non-cine-series.md`.
Nothing run. The measurement that decides is item 7.

## Result

Labels: *source* (quoted from the repository or a standard it quotes), *measured* (a row of ours), *derived*, *theory*.

1. **Why colour clips have no view.** Both writers refuse by one check: `if s.ch != 1: raise Refused("optimal quality
   is grey only")` (`ingest.py` `lossy_header`) and `ensure!(f.comps == 1, "optimal quality is grey only")`
   (`optimal.rs` `form`); the encoder line carries `--monochrome` (`lossy_args`). The client follows: `av1-frame.js`
   refuses three planes unless they are the reversible transform or plain 8-bit GBR (`refuse("three planes without
   rct")`). AV1 itself codes colour; the lossless series already do (`payload-format.md`: "RGB 8-bit | RCT ... one
   10-bit 4:4:4 stream"). In the demo set, `usb_cine_rgb`'s view is refused and it opens on its exact series alone
   (`docs/lines/client.md`, 12-03).

2. **How many series are colour (source: the repository's header counts; labels, not pixels).** IDC v25, every US
   instance outside the prostate and brain volumes, 3 233 headers read 2026-11-04 (`FIXTURES.md` §The ultrasound data
   search). Multi-frame (clips): `b_mode_and_ceus_liver` 917 "RGB or `YBR_FULL`", `cmb_crc` 56 "RGB" (echo), `cptac_ucec`
   6 "`YBR_FULL`" against `cmb_mel` 18 and `cmb_crc` 3 "`MONOCHROME2`": **979 of 1 000 clips labelled colour, 21 grey**
   (derived from that table). Every labelled-colour clip there is flagged lossy (`01`); not one is breast. The scanners'
   statements agree that colour is a common export: Siemens S2000 "RGB, or MONOCHROME2 if configured"; Philips
   EPIQ/Affiniti "Uncompressed: MONOCHROME2 or RGB. Lossy: YBR_FULL_422" (`series.md` §1b). And breast exams ask for it:
   "One or more color or power Doppler images" recommended (ACR, quoted in `non-cine-series.md`, S6).

3. **How many are colour in truth, and how many grey stored as colour (measured, few fixtures).** No pixel count over
   the 979 exists. What is measured: the 48 sound colour stills (`usrgb_*`, six CC BY collections): "colour pixels (R,
   G, B not all equal) a median 0.1–5.9 % a set, 51 % on `usrgb_crc`", 42 of 48 typed "2-D with colour flow" — grey
   B-mode with a colour box. The clips: `usb_cine`'s chroma "neutral (every chroma sample within ±1 of 128 on 40
   frames)", grey in a colour container; `usb_cine_rgb`'s "departs from neutral on 59 % of samples" (a tinted B-mode with
   colour marks). Both clips are lossy MPEG-4 at 512² (`FIXTURES.md`). So: the labels say colour almost always; the
   pixels we have say mostly grey with a small colour part, and sometimes no colour at all. The share of each is
   **not known**.

4. **The forms, each with what it loses, its bytes and its decoders.**

   | form | loses on a colour-flow box and thin marks | bytes | decoders (the client asks for software) |
   | --- | --- | --- | --- |
   | a. YCbCr 4:2:0, 8-bit, full range (Main) | colour at half resolution both ways: a 1-pixel coloured line or caliper keeps its brightness sharp, its colour spread over 2×2 (*theory*); the box's inside is smooth colour, little lost (*theory*) | grey content costs +0.20–0.23 % as 4:2:0 over 4:0:0 (*measured*, GREY420, 8-bit grey); the colour part's cost **not measured** | Chromium WebCodecs `I420` (*measured* for grey as 4:2:0); Firefox `BGRX`, converted by the engine (*measured*, exact only at full range for grey); Safari "8-bit 4:2:0 only", off by default (*source*); dav1d-WASM; the one layout every hardware AV1 decoder takes (`hardware.md`, *source*) |
   | b. YCbCr 4:4:4, 8-bit (High) | nothing beyond the quantizer's loss (*theory*) | not measured | Chromium WebCodecs `I444` (*measured* lossless); Firefox `BGRX` (*measured* for GBR); WebKit refused (`av01.1`, *measured*); dav1d-WASM; hardware rare (`hardware.md` §3) |
   | c. the reversible transform (RCT), lossy | as b, but its colour planes are 9-bit and coded at 10 bits | lossless: 0.54–0.66 of GBR, 0.65–0.94 of HTJ2K (*measured*, RGBNATIVE); lossy not measured | Firefox returns "8 of 10 bits" (*measured*), which turns the colour planes to wrong colours, not a softer picture (*derived*): **refused** |
   | d. GBR 4:4:4 lossy (identity matrix) | as b | lossless GBR is 1.5–1.9× the RCT's bytes (*measured*); lossy assumed as bad (*theory*) | as b: dominated by b |
   | e. grey view plus a colour part (luma as today's 4:0:0 view; the colour box sent apart, or only with the exact frame) | nothing if the part is sent; **the Doppler colour missing from the view** if not, which a reader may take as no flow (*theory*) | not measured | today's grey path; a new stream kind or mask, a new merge in the client and the painter |

   A grey stored as colour (item 3) needs none of these: an ingest check that R = G = B on every frame lets the view be
   coded as today's grey (4:0:0) and painted as grey (*theory*; the check is the one `av1-webcodecs.js` already makes for
   Firefox's grey, `grey()`).

5. **What each part would change (theory, read from the code).**
   * **Ingest** (`ingest.py`, `optimal.rs`): for form a, the RGB → YCbCr equations at full range, one matrix named in
     the stream (`--color-primaries`, `--matrix-coefficients`; the lossless RGB line already sets them), `--monochrome`
     dropped, profile 0; the achromatic check before it. Both writers, held byte-identical as today (`same_test.py`).
   * **Metadata**: the view's `lossy` gains the colour form (e.g. `"chroma": "420"`); the payload header's `flags` has
     no bit for it, and `payload-format.md` says "Other bits must be 0; a reader refuses unknown bits".
   * **Client decode**: one branch in `av1-frame.js`/`av1-webcodecs.js`: 4:2:0 planes to RGB with the stream's matrix
     (Chromium and dav1d-WASM), Firefox's `BGRX` taken as it comes. The engines may differ by a level or two in
     colour (*theory*: Firefox converts in its own code); a view is not exact, the exact frame on request is.
   * **Painter**: none, if the decoder hands it the RGB 8-bit frame it already paints (`paint-worker.js`: "RGB is
     painted only as unsigned 8-bit"). Window and level on colour stays as today.
   * **The quality point**: the noise rule (`noise-point.md`) is defined on grey and "gives no Q at all on lossy-sourced
     input"; every colour clip we hold is lossy-sourced. A colour view would start at the grey rule's Q on luma and
     report PSNR and SSIM on R, G, B and inside the colour box (the standing rules ask for PSNR and SSIM).

6. **Recommendation (provisional, theory on few fixtures).** Worth a measurement, not a build yet. If built: **form a**
   (4:2:0, Main), with **grey stored as colour coded as grey**; refuse c; keep b as the fallback only if the measurement
   shows thin coloured marks unreadable in a. Why a: it is the one form every engine and every hardware decoder takes,
   it is what scanners' own lossy exports already do to colour ("YBR_FULL_422 for JPEG lossy", "YBR_PARTIAL_420 for
   MPEG-2, H.264 and HEVC", DICOM C.8.5.6.1.2 as `series.md` quotes it), and on mostly-grey frames its colour planes cost
   about nothing (+0.2 %, measured on grey). Its other side: half-resolution colour on thin marks, engines differing
   slightly in colour, and a fourth payload kind in a client the release just simplified. Not for this release.

7. **The measurement that decides.** (i) Pixels: over IDC's colour-labelled US clips (the 979) and stills, the share
   whose frames are achromatic within the lossy coding's spread (a tolerance, as they are JPEG), and the colour pixels'
   share on the rest; headers already listed, so only pixel reads. (ii) Bytes and picture: forms a and b at the view's Q
   ladder (Q 8 first) on the six sound `usrgb_*` sets and on `usb_cine_rgb` and `us_liver` (lossy-sourced: no verdict on
   them alone), each against its exact series' bytes: PSNR and SSIM on R, G, B and inside the colour box, the largest
   colour error on 1–2-pixel marks, and decode time a frame in Chromium and Firefox, interleaved. The view is worth
   building if form a's view on the sound stills keeps a byte ratio to its exact series near the grey views' at the same
   Q with the box's colour within the error the owner accepts for the view; b replaces a only if thin marks fail in a.

8. **Fixtures and limits.** No sound colour clip exists here: the 48 sound colour stills are stills from six non-breast
   collections; the two breast clips and `us_liver` are lossy-sourced (MPEG-4 at 512², or flagged `01`). The 979 are
   labels, all flagged lossy, none breast. Nothing here was run; every byte number is a row of an earlier measurement.

**In plain words.** The fast preview we send first (the AV1 view) is only made for grey pictures, so a colour ultrasound
clip opens by downloading its exact frames, which is slower. In the public archive we searched, almost every ultrasound
clip is *labelled* colour, but the colour stills we have checked are mostly grey with a small coloured Doppler box, and
one of our two breast clips is grey stored in a colour container. Two cheap fixes follow: a clip that is grey in truth
can get today's grey preview; a clip with real colour can get a preview in the most common video form (colour kept at
half resolution, the form every decoder and every phone chip reads, and the form scanners already use when they compress).
Thin coloured marks would look softer in the preview, never in the exact frame. Nothing is measured for colour previews
yet; one measurement on our sound colour stills (and a pixel count over the archive) decides whether it pays.
Owner decision: whether to queue that measurement for later (recommended yes).
