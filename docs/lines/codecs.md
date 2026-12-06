# Codecs and lab

Last verified 2026-11-09, Open 8 2026-12-06 (its review), Open 9 2026-12-06, Open 10 2026-12-06, Decisions 2026-12-06 (ultrasound's element playback; its exact frame) (AV1 state of 2026-11-07, the design decision and the noise-point result of 2026-11-09).

## Goal

HTJ2K and AV1, the server, the transport and the disk, investigated and measured to `CLAUDE.md` §Measurement. The PCS
encodes, so a codec finding is a recommendation to the PCS team and an input to the PACS line. Structural theory (what
follows from a format's definition or arithmetic) discards cheaply and names candidates; sizes and times are always
measured, and every result names its fixtures.

## State now

**Fixtures.** Every AV1 timing rests on three EA1141 breast tomosynthesis volumes, `dbts_a1`, `dbts_b1`, `dbts_c1`
(systems A and C 12-bit, noise σ 13–18; B 10-bit, σ 4.4–6.7); the quality study covers 20 series, 14 of them DBT. No
breast ultrasound cine or ABUS exists among the fixtures ([`../FIXTURES.md`](../FIXTURES.md)).

* **Design chosen (2026-11-09):** every viewer sees the series' **optimal quality**, a visually lossless AV1 view
  (also for diagnosis, not a preview); a reader's explicit request fetches the **exact** HTJ2K frame whole. The
  residual design (view + HTJ2K residual) is dropped. Its build is [`optimal-quality.md`](optimal-quality.md).
* **Measured, Q 8, G 1, on the three volumes:** the view is 0.07–0.22 of HTJ2K's bytes; view plus the whole exact
  frame 1.07–1.22×; the exact ask decodes in 1.01–1.03 HTJ2K frames. The lossy view decodes in 1.05–2.04 HTJ2K frames
  through WebCodecs and 1.9–4.7 through dav1d-WASM: AV1 saves bytes, not decode time.
* **Quality** (`claude/av1-quality-metrics`, 20 series, one shard missing): the coding error reaches the noise at
  Q 8 (system A: Q 4); no Q keeps every displayed level within 1; visual losslessness needs readers, not run.
* **Noise point** (`claude/av1-noise-point`, #317, 2026-11-09): a candidate Q per series from one number, the series'
  lowest frame noise σ_min. Valid for the DBT fixtures only; not for TRUS or MR. Held-out test (2026-11-09): the rule
  picked the predicted Q on 10 of 10 (series, G) cells of five unseen DBT series, worst frame 0.89–0.97 of σ; σ costs
  0.05–0.09 CPU s/Mpx at ingest and must be taken on every frame (every fourth moved one cell by a rung).
* **Q against window width** (`claude/av1-window-q`, 2026-11-09): a window scales coding error and noise alike, so
  "coding error within the noise" holds at every width once it holds: Q 8 meets it on DBT, a higher Q does not. "Error
  under one display level at the header windows" would need Q 1–2 on 12-bit DBT (0.64 of HTJ2K's bytes against about
  0.10 at Q 8), Q 4 on 10-bit DBT and TRUS. Which reading is visually lossless needs readers.
* **Depth and decode route:** WebCodecs decodes the OQ view; dav1d-WASM is a fallback only. D ≤ 10 is coded at its
  own depth; D > 10 by the depth cut to 10 bits, because WebCodecs gives no 12-bit samples in any engine
  (`claude/av1-webcodecs-profiles`). At Q 8 the cut costs about 0.3 dB and saves 6–7 % of the bytes at equal Q
  (`dbts_a1`, `dbts_c1`), i.e. no real gain at equal quality: it is there for the decode route.
* **Out of the top, not discarded:** a two-layer SVC preview; lossless AV1 as the exact form.
* **Discarded:** a layered three-layer carrier; preview and view as quality layers of one stream; top-first; HTJ2K
  resolution ladder and quality layers; lossless G > 1; a lossy top plus low stream; key parsing in place of
  WebCodecs' flush (tag `archive/av1-keyparse`); LCEVC.
* **Server and transport:** `claude/line-server` (#254) holds 13 results (congestion and disk designs, PGO, tail
  ping, GSO, and others); no default changed.
* **Ultrasound, element playback** (2026-12-06): the direction and two phone protocols on `claude/us-element` (`9b910f552`),
  reviewed with four protocol blockers (`docs/queue/US-ELEMENT-DIRECTION-REVIEW.md`), amended before any run at `78ba55ed7`;
  the amendment's blind review found no blocker open, three minor notes (`docs/queue/US-ELEMENT-DIRECTION-FIX-REVIEW.md`).
  Protocol A's tools (HW-CLIP-KIT, 12-06, `claude/us-element` `2b42b84f8`): `--lossy` honours `--grey8 420`; `lab/devices/hwclip.sh
  phone|dry`, its dry run green in headless Chromium, software only (`prefer-hardware` refused there). Its blind review
  (`docs/queue/HW-CLIP-KIT-REVIEW.md`, 12-06): the protocol's rules hold; B1 (a fresh checkout's build) fixed on `claude/us-element`;
  B2 open: an RGB readback takes the full-range grey as limited range (0 of 148 frames exact, 42 of 42 with BT.709 written in the
  stream, headless, software frames). HW-CLIP-KIT-FIX (12-06, `claude/us-element` from `d6597f2d0`): ingest's 4:2:0 grey writes
  BT.709 beside full range (lossless and lossy, every caller; nothing removed, the product's 4:0:0 untouched); the phone runs a
  `readback=rgba` control first (42 of 42 exact; 0 of 42 without the description, all off by the range expansion, now reported
  apart); M1-M4 closed, every mutant killed. Its blind review (`docs/queue/HW-CLIP-KIT-FIX-REVIEW.md`, 12-06): no blocker; the
  `readback=rgba` control on `uscine_crc1`-3 read 148 of 148 L frames exact with the fix and 0 of 148 with it reverted, all 148 off by
  the range expansion (headless, software frames); +3 bytes a sequence header measured; HW-WEBCODECS-CLIP may run on the phone.
  Nothing measured on a phone.
  The exact frame on the element (EXACT-SWAP-DESIGN, 2026-12-06, `claude/us-element` `4f01cdfef`,
  `docs/design/us-element-exact.md`): options, nothing built; recommended, provisional, exact while paused by four rules and the
  view during play, which changes Amendment 13 for the element (the owner's).
  Its blind review (`docs/queue/EXACT-SWAP-DESIGN-REVIEW.md`, 12-06): A stands; two blockers, the video leaving the page's box
  (full screen, picture-in-picture) and E4 resting on a frame map measured wrong while playing; EXACT-SWAP-DESIGN-FIX carries them.
  Its fix (`docs/queue/EXACT-SWAP-DESIGN-FIX.md`, 12-06, `claude/us-element` `8da0c7bb1`, text only): E5 keeps the video in the page's
  box and ends the claim on picture-in-picture or the video's own full screen; E4 pauses and seeks before asking; A's colour
  condition named.
  Its fix's blind review (`docs/queue/EXACT-SWAP-DESIGN-FIX-REVIEW.md`, 12-06): B1, B2, M1-M6, N1, N2 closed, the quotes verbatim;
  one new blocker, a pause or a seek the page did not start (the cine's stop, a media key) can leave the view of an exact frame up
  while paused; EXACT-SWAP-DESIGN-FIX-2 carries it.
  Its second fix (`docs/queue/EXACT-SWAP-DESIGN-FIX-2.md`, 12-06, `claude/us-element` `419c88f01`, text only): E6 settles every pause
  and seek the page did not start like a press (cover, name the frame, keep the exact picture or seek and uncover); the window before
  the page's handler is theory, a probe check. EXACT-SWAP-DESIGN-FIX-2-REVIEW next.
  Its second fix's blind review (`docs/queue/EXACT-SWAP-DESIGN-FIX-2-REVIEW.md`, 12-06): B3, M7 and the nit closed, the quotes
  verbatim; one new blocker, the page's own load resets the video to frame 0 with no pause or seek event; a loop's wrap should not
  trigger E6 while playing; EXACT-SWAP-DESIGN-FIX-3 carries them.
  Its third fix (`docs/queue/EXACT-SWAP-DESIGN-FIX-3.md`, 12-06, `claude/us-element` `9680dcee0`, text only): E7 covers the page's
  own load before it starts and opens on the frame under the hand; the element path loads at an open, a reopen and after a decode
  error, never on a reconnect; E6 acts on a seek only while paused; the end names the last frame. EXACT-SWAP-DESIGN-FIX-3-REVIEW next.
  Its third fix's blind review (`docs/queue/EXACT-SWAP-DESIGN-FIX-3-REVIEW.md`, 12-06): B4, M8, M9, M11 closed, the quotes verbatim;
  M10 not: a seek from outside the page while paused can show the cover with the slice from before a play (blocker B5, one draw and
  one guard); endOfStream, a removed buffer and a hidden tab open no hole; EXACT-SWAP-DESIGN-FIX-4 carries it.
  Its fourth fix (`docs/queue/EXACT-SWAP-DESIGN-FIX-4.md`, 12-06, `claude/us-element` `e89077a66`, text only): the cover is redrawn
  at every paused callback that names the slice under the hand and records what it holds; a seek from outside the page shows it only
  if it holds that slice as shown now, else blank; a seek onto the presented frame settles at `seeked`; the draw is a `VideoFrame`
  uploaded by the WebGL2 paint. EXACT-SWAP-DESIGN-FIX-4-REVIEW next.
  Its fourth fix's blind review (`docs/queue/EXACT-SWAP-DESIGN-FIX-4-REVIEW.md`, 12-06): B5, M12, N1, N2 closed, the quotes verbatim;
  no blocker. Minor: the cover's record should name the clip (a second clip in the same element); the page's own paused seeks onto
  the presented frame may bring no callback (a press that does nothing), a check for the element probe. A stands, provisional.
  Who writes the fragments (FMP4-WT, `claude/us-element` `bb5c22ce0`, headless, one clip): the client, provisional; its blind review
  found no blocker, three corrections owed to the evidence (`docs/queue/FMP4-WT-REVIEW.md`).

## Open (ordered)

0. **G at equal quality** (`claude/av1-groups`, protocol then measurement): G has only been compared at equal Q. Open:
   why G saves almost nothing at Q 8 on DBT, whether a lower Q at a larger G wins at equal fidelity, and whether our
   low-delay encoder settings (no lookahead, no alt-ref frames, whose temporal filtering partly averages out noise)
   suppress inter coding. Decode time in order matters more than jumps (sequential reading). No G is decided for DBT.
1. Harvest and review the AV1 result chain into `av1-unified-mainbase`: #290 → #305 → #317, #312; #283 → #306 → #314
   → #316; #288, #315 (residual exactness across decoders, browser cells partial), #318 (WebCodecs profiles).
2. Explore noise detection at ingest (σ_min, its estimator's timing on the three volumes), then hand it to the PCS team.
3. Running (2026-11-10): every encoder setting the line used, sourced and explained, with what it may have biased
   (`claude/av1-encoder-settings`); independent audits of the quality/bytes results (`claude/av1-audit-quality`) and
   of the decode/timing results (`claude/av1-audit-decode`); the theory of coding error against the image's noise as
   the visually-lossless criterion, with model observers (`claude/av1-noise-ratio`); how VL is established in
   radiology (`claude/av1-vl-metrics`, landed); HTJ2K with resolution levels and tiles, a separate approach outside
   the demo (`claude/htj2k-tiles`, protocol landed).
4. Owed to a GPU machine or a phone: hardware decoders' exactness, reduced-depth paint timing, group arms.
5. A note to the PCS team on G for AV1 cine; keep or remove the client's G > 1 path.
6. Held server defaults awaiting a yes or no, listed in `line-server`'s index (#254).
7. Larger fixtures (row LARGE-SERIES-FIND, 2026-12-02, metadata only): EA1141 in IDC holds a DBT volume of 1.44 GB
   (53 × 4096×3328, 1.7× `dbts_b1`), one of 97 frames, and studies of 8.45 GB, all CC BY 4.0; the longest open breast
   clips are BUVFM's full videos (1 109 frames, MJPEG, lossy). None fetched; `docs/queue/LARGE-SERIES-FIND/findings.md`
   on `claude/work-ledger`.
8. A colour AV1 view (row COLOUR-VIEW-OPTIONS, 2026-12-03, survey, nothing run): both writers refuse colour ("optimal
   quality is grey only"), so colour clips open exact alone. 979 of 1 000 IDC US clips are labelled colour, all lossy,
   none breast; the sound colour stills are mostly grey with a colour box. Recommended, provisional: an achromatic check
   (grey stored as colour gets today's grey view) and 4:2:0 for real colour, after one measurement (forms 4:2:0 and
   4:4:4 on `usrgb_*`, and a pixel count over the archive). `docs/queue/COLOUR-VIEW-OPTIONS.md` on `claude/work-ledger`.
   The pixel count (row COLOUR-PIXELS, 2026-12-05, *measured*, 182 sampled clips of the 979): **none grey in truth**; 7 % of
   the GE clips grey but for coloured marks; the rest carry colour, mostly a contrast study's gold map, a faint tint on
   B-mode, or Doppler. The header's mode bits do not predict it, so a grey check must read pixels; the achromatic shortcut
   applies to no clip sampled. `docs/queue/COLOUR-PIXELS.md` on `claude/work-ledger`.
   The forms (row COLOUR-VIEW-MEASURE, 2026-12-06, *measured*, six `usrgb_*` still sets, Q 8 to 24, one host):
   **not worth building as written**. Colour costs few bytes (4:2:0 1.00-1.20x the grey view of the same luma), but
   4:2:0 itself loses the colour region (7-29 dB under the grey view's luma) and thin coloured marks (p99 49-75 levels;
   uncoded 4:2:0 nearly the same); 4:4:4 keeps marks (p99 8-12) but Firefox 155 refuses it. `lab/av1/colour-view/` on
   `claude/colour-view` `4ed06626f`.
   Reviewed blind (row COLOUR-VIEW-REVIEW, 2026-12-06, from the rows): every ratio and the verdict re-derive, no blocker;
   the verdict rests on 4:2:0's subsampling, not on the region bar, which cannot judge 4:4:4 (its whole frame is within
   0-3.8 dB of the grey view's luma). It reaches Doppler and annotation colour on stills, not contrast maps, cines or breast.
   `docs/queue/COLOUR-VIEW-REVIEW.md` on `claude/work-ledger`.
9. The view's Q and G by modality (row QG-MODALITY-SURVEY, 2026-12-06, survey, nothing run): DBT's faithful view is the
   noise rule's (Q 8 on 12-bit, Q 12-16 on 10-bit at the 1.03 bar); no source gives a lossy threshold for DBT and the US
   rule forbids lossy for interpretation, so the view's Q is a product choice. Ultrasound has no noise rule and no quality
   metric on its sound cines; advisory ratios (8-12:1, JPEG stills) are a reference, not a rule; no sound breast cine.
   QG-MODALITY-MEASURE's protocol, its cells and rule: `docs/queue/QG-MODALITY-SURVEY.md` §5 on `claude/work-ledger`.
10. Coded sets the same on two hosts (row DIGEST-TWO-HOSTS, 2026-12-06, *measured*, three DBT volumes, x86 cloud containers of one
   CPU model): `scripts/demo-series.sh` gives the same 24 files on two containers; with the CPU's dispatch masked below AVX2, the
   exact, level and G 1 files stay equal and the G 8 views change (0.007-0.021 % bytes), through libaom's float SIMD helpers that its
   `CONFIG_EXCLUDE_SIMD_MISMATCH` build switch removes; built with it, every level tested agrees. Recommended, not built: the switch
   in `ingest/tools.sh` before any hub pin. `docs/queue/DIGEST-TWO-HOSTS.md` on `claude/work-ledger`.
   Reviewed 2026-12-06 (DIGEST-TWO-HOSTS-REVIEW, no blocker): with the flag, libaom at SSE2 and glibc's FMA ifuncs off, 24 of 24
   equal (*measured*, one run); the flag's PSNR and SSIM on the three G 8 views is owed before the owner is asked.

## Decisions (the owner's)

* 2026-10-12: XXH3 replaces SHA-256; DBT in scope. 2026-10-13: GPU decoding not pursued for now.
* 2026-10-10: frames of 12 bits or fewer are filled, deeper ones fit plus tiles; never a reduced-resolution preview.
* 2026-10-24: tiles delayed, not closed; AV1 types without open data parked until a dataset exists.
* 2026-10-26: no end-to-end G > 1 build. 2026-10-30: AV1 scope = cine-like series (one consecutive dimension), breast
  first, ≤ 12 bits; late frames appended only.
* 2026-11-02: hardware decode only through WebCodecs; VVC parked. *Corrected 2026-12-05 (the owner, `docs/queue-2026-11-30.md`
  Amendment 22):* it holds for DBT; for ultrasound, AV1 is to reach the phone's hardware decoder, and **element playback**
  (the browser's `<video>` decoding and drawing the view) is explored beside WebCodecs `prefer-hardware`, approved by the
  product owner although the painted frame cannot be checked (`claude/us-element:docs/design/us-element.md`).
* 2026-11-04: no per-browser-version defaults; every decision states its fixtures' limits.
* 2026-11-05: full depth on the client; one noise point per candidate; lossless AV1 and SVC kept outside the top.
* 2026-11-06: a preview, if any, is the small full-size stream only; reduced-resolution previews not considered now.
* 2026-11-09: optimal quality plus the exact HTJ2K frame on request; the residual dropped. G fixed per modality by
  measurement (no adaptive detector); Q per series by the noise rule; the PCS chooses both, and our side handles any
  Q, G and depth. Splitting the OQ view's decoded samples into top and low streams: discarded (it needs a second
  encode, a lossy top cannot be completed by low bits, and what the screen shows could no longer be controlled).
* 2026-11-10: the browser decodes the OQ view through WebCodecs; dav1d only as a fallback when there is no choice.
  D ≤ 10 at its own depth, the depth cut only for D > 10; no reduced-depth (8-bit) preview. Every encoder setting
  used must be known, sourced and backed by theory before its results count; results are audited for confounds of
  that kind (the low-delay settings without lookahead or alt-ref frames, used in every G result so far).
  *Corrected 2026-12-05 (the same amendment), its first sentence only:* for DBT; an ultrasound view may be decoded and
  drawn by the video element instead, measured beside WebCodecs `prefer-hardware` (8-bit 4:2:0) on a phone first
  (`us-element.md` §5 and §6).

## Pointers

`docs/av1/` (`payload-format.md`, `MAINBASE.md`, `queue.md`), `docs/decode/README.md`, `docs/FIXTURES.md`,
`docs/transport/`, `docs/adr/disk-access.md`, `lab/`; branches `claude/av1-unified-mainbase`,
`claude/av1-quality-metrics:lab/av1/metrics/README.md`, `claude/av1-quality-profiles:lab/av1/profiles/README.md`,
`claude/av1-noise-point:docs/av1/noise-point.md`, `claude/av1-svc-preview`, `claude/line-server`.
