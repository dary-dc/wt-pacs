# Codecs and lab

Last verified 2026-11-09, the element's move into the release 2026-12-12 (reviewed), the two ultrasound paths' seam 2026-12-10 (reviewed), element scroll survey 2026-12-09, Candidates and discarded 2026-12-07, Open 8 2026-12-06 (its review), Open 9 2026-12-06, Open 10 2026-12-06, Open 9's measurement reviewed 2026-12-07, DBT hardware G 8 reviewed 2026-12-07, Decisions 2026-12-07 (ultrasound: the paused exact frame accepted, US C discarded, hardware's gain unverified), the phone's view rows 2026-12-08 (`docs/design/view-decision-2026-12.md`) (AV1 state of 2026-11-07, the design decision and the noise-point result of 2026-11-09).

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
* **Ultrasound, element scroll without a seek a step** (ELEMENT-SCROLL-SEARCH, 2026-12-09, sources only): no engine plays
  backwards (negative rates refused in Chromium 158 and Firefox 155); forward, a run at a rate then a pause decodes in order;
  the cheapest lever is a G 1 view (one decode a seek), decided by protocol B's cell S and the view's bytes at G 1
  (`docs/queue/ELEMENT-SCROLL-SEARCH.md`).
* **Ultrasound, the element in the release** (ELEMENT-LAYOUT-BUILD, reviewed 2026-12-12, no blocker): `client/view-element/`, the dev
  image alone, merged into `claude/release-v0` at `ec48c80dd`; the worker path's opening equal on 7 link forms, prod's policy
  unchanged (`docs/queue/ELEMENT-LAYOUT-BUILD-REVIEW.md`).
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

## Candidates and discarded: the view's forms and decoders (2026-12-07)

Kept current in place: a row that moves a candidate corrects its line here. Reviewed 2026-12-07 ([CANDIDATES-STATE-REVIEW](../queue/CANDIDATES-STATE-REVIEW.md)); *Decoded frames handed back*, (d)'s costs and US D's labels corrected in place the same day ([CANDIDATES-STATE-FIX](../queue/CANDIDATES-STATE-FIX.md)), the fix re-reviewed with no blocker ([-FIX-REVIEW](../queue/CANDIDATES-STATE-FIX-REVIEW.md)). One line of why and the evidence each; labels as
the rows': *source*, *measured* (headless and cloud unless a phone is named), *derived*, *theory*. Paths, previews, the swap and
the cache are [`client.md`](client.md)'s table. The exact frame is HTJ2K in every line (Amendment 24).

**In consideration**

| candidate | where it stands | evidence |
| --- | --- | --- |
| **US ours**: our decoder (WebCodecs, software today; W is its `prefer-hardware` hint), the window, our painter | the incumbent the element is measured against (the owner, 2026-12-07; *was* "recommended, provisional" for W alone): keeps every exact rule, 0 decodes a step from the window; W is not one word of code (the 16 x 16 probe is under the S23's 96 x 96 floor, an `RGBA` read owed); decided by protocol A on the phone | `claude/us-element:docs/design/us-element-exact.md` §5.5; [EXACT-SWAP-COMPARE](../queue/EXACT-SWAP-COMPARE.md), [-FIX](../queue/EXACT-SWAP-COMPARE-FIX.md) |
| **US A**: the video element plays, our canvas covers it while paused (E1-E7, the colour condition) | a candidate, investigated and built like any other, measured against ours on the same metrics; neither the target nor a fallback (the owner, 2026-12-07; *was* "the element's form if W fails on the phone"); its exact frame shown only while paused, so Amendment 13 bends while the clip plays: accepted (the owner, 2026-12-07) | `us-element-exact.md` §4, §5.5; [EXACT-SWAP-DESIGN-FIX-4-REVIEW](../queue/EXACT-SWAP-DESIGN-FIX-4-REVIEW.md) |
| **US D**: the element seeked frame by frame by our clock | behind A provisionally: a step is 1 to 6 decodes' time on the S23 (*derived*, a 256² decode time borrowed); 13.4 decodes on average a forward step at G 16 in Chromium (*measured*, a headless count, software); cell S decides | `us-element-exact.md` §5.3; [ELEMENT-SEEK-DECODES](../queue/ELEMENT-SEEK-DECODES.md), [ELEMENT-STEP-PHONE](../queue/ELEMENT-STEP-PHONE.md) |
| **US draw: `texImage2D` of the `VideoFrame`** beside today's `copyTo` | first phone arm: 8-bit grey exact on every browser-drawn path (*measured*, 16 frames); cell C times both | `claude/us-element:docs/design/us-element.md` §1; [BROWSER-DRAWN](../queue/BROWSER-DRAWN.md), [US-PROTOCOL-COPIES](../queue/US-PROTOCOL-COPIES.md) |
| **WebGPU external texture** for a 10-bit view | a phone probe on the 10-bit ramp: the one drawn path that might keep 1 024 levels; not measured (SwiftShader refused) | [BROWSER-DRAWN](../queue/BROWSER-DRAWN.md) item 3 |
| **DBT view, software WebCodecs + our painter** | today's; 1 024 levels kept; dav1d-WASM the fall-back | §Decisions 2026-11-10 |
| **DBT view, the phone's hardware decoder** into `RGBA16F` | tried, not dropped (the owner, Amendment 24): 1 024 levels kept, inexact by up to 2.61 codes (*measured*, one S23, 256 x 256); the arm built, phone cells pre-registered, a software dry run only | `claude/hardware-table:docs/decode/hardware.md` §21.4, §22, §23; [DBT-HW-TRY](../queue/DBT-HW-TRY.md), [-FIX](../queue/DBT-HW-TRY-FIX.md), [HW-COST-SPLIT](../queue/HW-COST-SPLIT.md); G 8 units and a slice's latency through its group added (§23.4), reviewed 2026-12-07 with no blocker: 24 of 24 re-run, a jump's cost, a forward scroll pays `own` ([DBT-HW-G8](../queue/DBT-HW-G8.md), [-REVIEW](../queue/DBT-HW-G8-REVIEW.md)) |
| **The view's Q by the noise rule** against today's Q 8 | rule Q 7, 11, 7 on the three volumes (*measured*, step 4 run): 0.80 of Q 8's bytes together, `dbts_b1` 23.2 to 12.5 MB; one Q a series, judged at full size because a zoom shows the view; a screen-scale Q needs a per-screen search (*theory*) | `claude/noise-q-preview:docs/av1/noise-point.md`; [NOISE-Q-PREVIEW](../queue/NOISE-Q-PREVIEW.md), [-FIX](../queue/NOISE-Q-PREVIEW-FIX.md) |
| **The view's G and Q by modality** | ultrasound Q 8 G 8, no noise rule and no fidelity anchor; G 16 fails only the element's stepping (34-57 % late callbacks) and saves 2.2-15.0 % at Q 12, so it stays open for our path; DBT 10-bit Q 12 G 8 proposed on one volume (*measured*, headless, software) | [QG-MODALITY-MEASURE](../queue/QG-MODALITY-MEASURE.md) |
| **The element's grey form**: (a) 8-bit limited, (b) full with a description, (c) 4:0:0 with a `colr` box, (d) 10-bit limited | the owner's choice, none forced. (a) merges 36 of 256 levels (*derived*); (d) keeps them only through our own read, costs +3.3 % bytes, twice the decoded memory, +87 % copy and +38 % upload (*measured*, Chromium software); its decode cost not shown, about 0 to +20 % (*likely*) (corrected 2026-12-07: it read "+13 % decode, +88 % copy", the source's *Was*) | `claude/us-element:docs/video-containers/evidence/element-colour-match.md` §5, §6; [COLOUR-RANGE-ENGINES](../queue/COLOUR-RANGE-ENGINES.md), [RANGE-10BIT-COSTS](../queue/RANGE-10BIT-COSTS.md) |
| **4:2:0 neutral-chroma grey** (`--grey8 420`) for a hardware route | needed by W and the element (the S23 refused 4:0:0 at flush, *measured*); an ingest option, 4:0:0 the default | `us-element.md` §1; [HW-CLIP-KIT-FIX-REVIEW](../queue/HW-CLIP-KIT-FIX-REVIEW.md) |

**Discarded or parked**

| candidate | why | evidence |
| --- | --- | --- |
| AV1 as the exact form | the exact frame is HTJ2K; AV1 questions are about the view (the owner, Amendment 24); lossless AV1 stays outside the top (2026-11-05) | `docs/queue-2026-11-30.md` Amendment 24 |
| The element for DBT | a 10-bit view drawn by the engine keeps 256 of 1 024 levels on every path measured; a step decodes from the key frame, 0.22-1.51 s a step at a DBT size in most cells (*derived*) | [BROWSER-DRAWN](../queue/BROWSER-DRAWN.md); `claude/us-element:docs/video-containers/evidence/element-step.md` §3 |
| US C: A until a frame is asked exact, then the clip moves to W | discarded (the owner, 2026-12-07): two implementations of one modality's view to keep, for the Amendment 13 point A's acceptance already settles | `us-element-exact.md` §4, §5.5 |
| US B: cover each exact frame during play by its callback | cannot keep the rule: missed callbacks and `mediaTime` naming another frame (*measured*, ELEMENT-STEP cell L, headless) | `us-element-exact.md` §4 |
| The decoder copy's pack in WASM SIMD | **parked**, not discarded (the owner, Amendment 24): a few ms a slice at most (*theory*); reopened if a phone shows the pack in the fill's time | §Decisions this week in [`coordination.md`](coordination.md) |
| Decoded frames handed back to a decoder | no API takes them (WebCodecs, dav1d; *source*). The window does hold frames a miss needs wherever its budget is not a whole number of groups: 2 to 84 held frames decoded on the way to a miss, none while the reader waited, 8 across a visit at W 15 G 8 (*measured*, a headless count, §4.3.1; corrected 2026-12-07: it read "the window never holds the frames a miss would need", a retracted claim); the lever left is stopping a group's decode once the asked frames are out | `claude/revisit-cost:docs/client/evidence/revisit-cost.md` §4; [DECODER-STATE-REUSE](../queue/DECODER-STATE-REUSE.md) |
| The colour view as written (4:2:0; 4:4:4) | 4:2:0 loses the colour region and thin marks; 4:4:4 keeps them but Firefox 155 refuses it (*measured*, six still sets) | §Open 8; [COLOUR-VIEW-REVIEW](../queue/COLOUR-VIEW-REVIEW.md) |
| Earlier discards (11-05 to 11-10) | a layered carrier, preview and view as quality layers, top-first, "HTJ2K resolution ladder and quality layers" (as §State now words it; the level path in [`client.md`](client.md) is a separate candidate), lossless G > 1, a lossy top plus low stream, key parsing, LCEVC, the residual | §State now, §Decisions |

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
   on `claude/work-ledger`. Fixture search (2026-12-07, metadata and three headers): no open, sound breast ultrasound
   cine, ABUS or colour cine anywhere; no third DBT vendor; VICTRE (CC BY 3.0, simulated DBT, uncompressed) usable,
   OMAMA-DB (MIT, clinical DBT) behind a guestbook. `docs/queue/FIXTURE-SEARCH.md` on `claude/work-ledger`.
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
   Measured (row QG-MODALITY-MEASURE, 2026-12-07, *measured*, one cloud host, software decode, three DBT volumes, liver and
   prostate B-mode, no breast cine): the noise rule keeps Q 8 G 1 on the two 12-bit volumes and picks Q 12 G 8 on the 10-bit one
   (x0.435 bytes, its LTE cold fill x0.466): proposed as a bit-depth reading, 12-bit Q 8 and 10-bit Q 12 G 8. Ultrasound's sigma
   fails the gate (neighbour rho 0.51-0.87), so Q 8 G 8 stays with no fidelity anchor; G 16 saves 2-15 % and makes the element
   late on 34-57 % of steps, and G 8 itself is late on 12-35 % on these clips. `lab/av1/qg-modality/` on `claude/qg-modality`
   `8c6821be6`; `docs/queue/QG-MODALITY-MEASURE.md` on `claude/work-ledger`.
   Reviewed 2026-12-07 (QG-MODALITY-MEASURE-REVIEW, no blocker): the picks re-derive from the rows; G 8 on the 10-bit volume buys
   6 % of bytes for a jump that decodes its group (346 against 65 ms, WebCodecs, this host), so Q 12 G 1 is the cleaner proposal;
   on Chromium the synthetic clip's G 8 is late on 0.3 % (2.7 % is Firefox's), and Q 8 G 8 here on 15.6-34.9 %.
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
* 2026-12-07: for ultrasound, the element's exact frame shown only while paused is accepted; US C (the element, then
  WebCodecs once a frame is asked exact) discarded for carrying both implementations. That the phone's hardware decoder
  beats software is **unverified for either modality**: no faster at 256² (`claude/hardware-table:docs/decode/hardware.md`
  §19, one S23), and an ultrasound frame (0.23 MP) sits inside §22.2's predicted crossover of 0.1–0.6 MP (*theory*).
  Later the same day: element playback is a candidate for ultrasound, investigated and built like any other, not the
  target; our path (decoder, window, painter; software or the hardware hint) is the incumbent it is measured against.

## Pointers

**The phone's view rows of 2026-12-08** (sittings 1 and 2, one S23): [`docs/design/view-decision-2026-12.md`](../design/view-decision-2026-12.md)
(VIEW-DECISION-PAGE). Ultrasound: W exact and on time, but the costliest on CPU and memory on `uscine_crc1`; the rule names A over W;
A against our path is protocol C's. DBT: the hardware view holds every registered prediction at G 1 and G 8 but G 1's rate (undecided).
Reviewed 2026-12-08 (VIEW-DECISION-PAGE-REVIEW, no blocker): M's memory figures are growth over a run (peaks 366, 415, 434 MiB for E, S, W); G 8 over G 1 held round by round.
Updated 2026-12-09 (VIEW-DECISION-UPDATE, at `92373f3d2`): cell 5 on `uscine_crc2` and `uscine_crc3` repeats the order (software 5.1, frame 12.4, copy 18.2 ms a frame, derived), so the cost verdict against W holds on three clips; the player (cell M) stays one clip; the review's F1-F4 folded in; colour cells C1-C3 out (the flag stays off).
Reviewed 2026-12-09 (VIEW-DECISION-UPDATE-REVIEW, blind, no blocker): every new number re-read from the rows; `uscine_crc3`'s software total is 5.0, not 5.1; three more minor wording findings in its status file.

**The two ultrasound paths' seam** (US-PATHS-SEAM, 2026-12-10, an inventory, nothing moved): [`docs/queue/US-PATHS-SEAM.md`](../queue/US-PATHS-SEAM.md).
The element branch shares the server, the bytes, the page and the exact frame with our path and owns ≈ 415 lines; ours owns ≈ 500 lines of AV1 decode and the window;
the element is carried inside our view's code (≈ 80 lines), and the three branches conflict with the release today. Reviewed 2026-12-10
([`docs/queue/US-PATHS-SEAM-REVIEW.md`](../queue/US-PATHS-SEAM-REVIEW.md)): sizes right, no blocker; three corrections: the page ↔ path seam must hold
the dial before the metadata (the element forgoes it today), the WASM carrier was left out, and the metadata's `sequenceHeader` is written by a lab tool, read by the element only.

`docs/av1/` (`payload-format.md`, `MAINBASE.md`, `queue.md`), `docs/decode/README.md`, `docs/FIXTURES.md`,
`docs/transport/`, `docs/adr/disk-access.md`, `lab/`; branches `claude/av1-unified-mainbase`,
`claude/av1-quality-metrics:lab/av1/metrics/README.md`, `claude/av1-quality-profiles:lab/av1/profiles/README.md`,
`claude/av1-noise-point:docs/av1/noise-point.md`, `claude/av1-svc-preview`, `claude/line-server`.
