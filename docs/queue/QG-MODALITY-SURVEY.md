state: done
started: 2026-12-06 12:37 UTC
heartbeat: 2026-12-06 12:47 UTC
by: EGstDiiE
outputs: this file (§1–§5: known and not known by modality, sources quoted, settings worth timing, QG-MODALITY-MEASURE's protocol); docs/lines/codecs.md one entry; nothing coded, timed or merged
## Resume
Done. Next by the 12-05 queue: QG-MODALITY-MEASURE, which needs this survey reviewed by the coordinator.
## Result (2026-12-06 12:47 UTC)
1. DBT: the noise rule (worst frame e_N/σ <= 1.03) sets the faithful view at Q 8 on 12-bit volumes and Q 12-16 on 10-bit; G 1 costs <= x1.02 bytes up to Q 8 and x1.07-1.29 at Q 12 (M). No source gives a lossy threshold for DBT. The US rule (S1, S3) forbids lossy for interpretation, storage and transfer, so the view's Q is a product choice; the exact frame stays the reading.
2. Ultrasound: no noise rule (the DBT x* is one rung high on TRUS); no quality metric on the sound cines; G 8 beats G 1 by x2-2.9 (M). Advisory ratios of 8-12:1 come from JPEG stills (S4-S6), about 2.6-5.2x of lossless (D). They are a reference line, not a rule.
3. No sound breast cine or ABUS exists among the fixtures; every ultrasound verdict is liver and prostate B-mode, provisional for breast.
4. Worth timing: DBT (8,1) (10,1) (12,1) (12,8) (16,8) (24,16); ultrasound (8,8) (12,8) (16,8) (24,8) (12,16), in 4:2:0 too once HW-CLIP-KIT's form lands. The coarse cells are reported as the cost of a second view, not adopted (Amendment 23).
5. Protocol in §5: the rule written before any row, the predictions, and what disproves each. Element constraints included: 4:2:0 Main, and G 16 gated by late callbacks <= 5 % (16-21 % measured at G 16 on a synthetic clip).
6. Found: view-feel.md §5.8 on claude/view-feel says Q 24's SSIM is not in the repository; curves.tsv has it (dbts_b1 Q 24 G 16: SSIM 0.9753, 45.21 dB).
7. Fixtures and limits: 3 timed DBT volumes of one public collection (19 in the quality rows); 3 liver cines of 21-28 frames and 2 prostate sweeps; no reader study; host numbers headless and in software.

For the owner: the picture shown first is a compressed copy, and the exact frame replaces it on request. For breast tomosynthesis, US rules forbid reading from a compressed image at all, and no published body names a "safe" amount of compression. So how coarse the first picture can be is our choice: it is about how fast it arrives and how faithful it looks while scrolling. Our own yardstick says today's setting (Q 8) changes the picture by less than its natural noise on the 12-bit scanners; the 10-bit scanner could go a step coarser for free. Coarser settings (Q 16-24) are 6-60 times smaller and scroll faster on your phone, but visibly alter the noise, so they would be a second, fast view, not a replacement. For ultrasound we have no such yardstick yet. Published guidance (8-12:1 for still JPEG images) does not carry over to video, and we have no breast clip that was never compressed. The next row measures the listed settings and writes down beforehand what would make us change anything.

## 1 · The question, and what this row does not do

The view's quantizer (Q 8) and group length (G 1 for DBT, G 8 for ultrasound) are provisional. For each modality, this row
states what is measured, what is not, and which settings between Q 8 and Q 24 are worth timing. It also says what would
decide between them without a reader study. It ends with QG-MODALITY-MEASURE's protocol. Nothing was coded or timed here.

Labels: (S) source quoted, (M) measured in the row named, (D) derived from measured numbers, (T) theory.

Read 2026-12-06 at:

* `main` `ab2cc0fb0`: `docs/av1/noise-point.md`, `groups.md`, `corrections.md`, `lab/av1/metrics/rows/curves.tsv`,
  `docs/client/evidence/rules-for-showing-lossy-pictures.md`;
* `claude/work-ledger`: `docs/queue/WINDOW-V1-GROUPS/answer.md`, `VIEW-FEEL.md`, `V0-INVENTORY.md` §3;
* `claude/view-feel`: `docs/phone-rows/view-feel.md` §5;
* `claude/us-element` `419c88f01`: `docs/design/us-element.md` §2, §5, §6 and `docs/video-containers/evidence/element-step.md`.

**Where the defaults live** (S, code at `main`):

* `ingest/from-parser/src/optimal.rs` sets `DEFAULT_Q = "8"` and `DEFAULT_G = 8`.
* `ingest/coded-frames/ingest.py` `lossy_args` sets cpu-used 6, lag 0, no alt-ref, `--monochrome`, and min-q = max-q.
* `scripts/demo-series.sh` gives `dbts_*` "1 8" and every other series "8".

**What binds the choice first.** The view is never the final image. The exact frame comes on request, and the label
*Lossless* appears only after its check. So the view's quality bar is a product choice for looking and navigating, not
a diagnostic threshold.

For DBT, the US rule rules out lossy for interpretation, storage and transfer (§3, S1, S3). A Q past the noise rule
therefore changes how the view looks, not what a reader is allowed to diagnose from. For breast ultrasound, no binding
rule was found. The advisory ratios (§3, S4 to S6) were set by reader studies on still images coded with JPEG or
JPEG 2000. Those numbers do not carry over to AV1 cine, and this row does not carry them over.

## 2 · What is known, by modality

### DBT

**Fixtures.** 19 volumes from three systems, all in one public collection: A and C are 12-bit, B is 10-bit, and content 2
adds four. Three are timed:

* `dbts_a1`: 56 × 1142 × 1785;
* `dbts_b1`: 50 × 2560 × 3328;
* `dbts_c1`: 69 × 976 × 2513.

**Fixture limits.** There is no other collection and no other vendor. No DBT reader study was run.

**The noise rule** (S, `noise-point.md` §Verdict, verbatim): "The candidate Q is the **highest Q at which AV1's AC quantizer
step, in sample units, is less than x\* · σ_min**, where x\* = **4.7584 at G 1 and 4.6359 at G 8 and 16**". Its scope and
limits:

* The bar is a worst frame at e_N/σ ≤ **1.03**.
* "Valid for: the DBT fixtures only".
* "It does not make that Q visually lossless".
* At bar 1.03, "every 12-bit volume sits at Q 8 and the 10-bit ones move to Q 12–16" (S, `corrections.md` §2).

**Bytes and quality** (M, `curves.tsv`, 15 volumes; the ÷ exact figures are D, `curves.tsv` bytes ÷ the HTJ2K controls):

| family | Q 8 G 1: ÷ exact · PSNR · SSIM · e_N/σ (median) | Q 12 G 1 | Q 16 G 1 | Q 24 G 1 · G 8 |
| --- | --- | --- | --- | --- |
| A, 12-bit | 0.074–0.101 · 49.3–50.5 dB · 0.988–0.991 · 0.95–1.00 | 0.023–0.031 · 46.0–47.6 dB · e_N/σ 1.02–1.06 | 0.011–0.015 | 0.005–0.007 · 0.002–0.003 |
| B, 10-bit | 0.143–0.237 · 49.7–51.9 dB · 0.990–0.994 · 0.75–0.96 | 0.073–0.120 · e_N/σ 0.95–1.01 | 0.041–0.065 | 0.019–0.026 · 0.010–0.016 |
| C, 12-bit | 0.096–0.124 · SSIM 0.990–0.993 · 0.89–0.98 | 0.031–0.047 | 0.014–0.022 | 0.006–0.010 · 0.003–0.004 |

Correction to `claude/view-feel:docs/phone-rows/view-feel.md` §5.8, which says Q 24's SSIM "is not in the repository". It
is in `curves.tsv`: `dbts_b1` at Q 24, G 16 has SSIM 0.9753, PSNR 45.21 dB and JOD 9.24 (M). That branch's owner corrects
it in place.

**G at the same Q** (M, WINDOW-V1-GROUPS §3, the product's ingest): G 1 ÷ G 8 is ×1.00–1.02 at Q 8 and ×1.07–1.29 at
Q 12, rising to ×1.58–2.09 at Q 24 on the three timed volumes. It turns between Q 8 and Q 12, because at Q 8 the coder
keeps each slice's own noise, which neighbouring slices do not share (T, the same §2).

**G at equal quality** (M, `groups.md` §Groups shard 1, `dbts_b1` slices 9–40 only): G 8 is −4.70 % by BD-rate at the
noise anchor (ε 2.18 %). It decodes slower at each stream's 1.00 point: ×1.207 on WebCodecs and ×1.655 on dav1d-WASM.
Verdict there: "G 1 and lag 0 stay for DBT on these fixtures."

**Feel on a phone** (M, `view-feel.md` §5; `dbts_b1` alone, one Android phone, Chrome 158, Wi-Fi, 12 rounds; ratios to
Q 8 G 8):

| arm | bytes | jump to slice 20 | longest wait while scrolling | all frames on the phone |
| --- | --: | --: | --: | --: |
| Q 8 G 1 | 23.5 MB | ×0.40 | ×0.44 | ×1.18 (no decision) |
| Q 24 G 16 | 1.63 MB | ×0.05 | ×0.10 | ×0.38 |

* **Q 24 G 16:** its jump to slice 45 is ×1.56, and it decodes a frame in 94–102 ms against 128–163 ms at Q 8.
* **Q 8 G 1, warm phone:** it "falls off the cliff", passing 26 of 49 slices (a split made after the data).

**Not measured for DBT:**

* Q 10, Q 14 and Q 20 on more than `dbts_b1`.
* The ingest's G 1 ÷ G 8 at Q 10–24 on 12 of the 15 volumes.
* Decode time at any Q but 8, except Q 11–12 on `dbts_b1` and Q 24 G 16 on the phone.
* Any phone cell at Q 12 or Q 16.
* In-order decode on `dbts_a1` and `dbts_c1` (groups shard 2 is owed).
* The noise rule's Q under B0's x\* 4.7584 at G 1 (owed).
* The flicker test, or any reader study.

### Ultrasound

**Fixtures.** The sound clips are:

* `uscine_crc1`–`3`: liver B-mode, one patient, 21–28 frames of 552 × 421, 8-bit, 32 fps;
* `ustrus_1` and `ustrus_2`: prostate sweeps, 280 × 452², a moving plane rather than a cine.

`usb_cine` and `usb_cine_long` (breast, 64 and 515 × 512²) are lossy-sourced (MPEG-4 Part 2), so they check the path, never
quality.

**Fixture limits.** There is **no sound breast cine and no ABUS**. 997 of the 1 000 archive clips are already lossy, and
979 are labelled colour (S, V0-INVENTORY §3).

**Bytes and quality on the sweeps** (M, `curves.tsv`, `ustrus_1` and `ustrus_2`):

| Q | G 1: ÷ exact · PSNR · e_N/σ | G 8: ÷ exact |
| --- | --- | --- |
| 8 | 0.338 / 0.347 · 47.0 / 46.7 dB · 0.76 / 0.77 | 0.265 / 0.273 |
| 12 | 0.243 / 0.244 · 44.8 / 44.4 dB · 0.96 / 0.98 | 0.182 / 0.185 |
| 16 | 0.186 / 0.184 · 43.3 / 42.9 dB · 1.11 / 1.13 | 0.135 / 0.134 |
| 24 | 0.121 / 0.115 · 41.2 / 40.8 dB · 1.33 / 1.32 | 0.083 / 0.079 |

* The DBT x\* picks one rung too high on TRUS, so ultrasound has **no noise rule** (S, `noise-point.md`).
* Whether σ measures speckle, which is signal-like and shared between frames, is itself open (T).

**G on the cines** (M, WINDOW-V1-GROUPS §3): G 1 ÷ G 8 is ×1.96–2.10 at Q 8 and ×2.60–2.90 at Q 24. At G 8 and Q 8 the
three liver clips are 0.29–0.41 MB. Speckle is shared between frames (finest-band ρ 0.64 on `usb_cine`, M), so groups win
at every Q.

**Element-playback constraints:**

* The view written today is 4:0:0, which one phone's hardware decoder refused at flush (M, 256² only).
* The element and WebCodecs `prefer-hardware` both need an 8-bit 4:2:0 form. The lossy 4:2:0 form is HW-CLIP-KIT's, in
  flight.
* A step in the element decodes from the key frame (D).
* On a synthetic 552 × 420 clip, headless and in software (M, `element-step.md` §2):
  * time to `seeked` at G 1 / 8 / 16 was 4.9 / 7.1 / 11.4 ms in Chromium and 7 / 10 / 13 ms in Firefox;
  * callbacks later than 22 ms were ≤ 0.4 % at G 1, ≤ 2.7 % at G 8 and **15.9–20.9 % at G 16**.

**Not measured for ultrasound:**

* Any quality metric on the cines.
* Decode time at any Q above 8, or at G 8.
* Anything on a phone.
* A seek on a real clip.
* The 4:2:0 lossy form's bytes.
* The rows of US-CLIP-CELLS, which never ran.

## 3 · Sources on acceptable loss in breast imaging

Fetched 2026-12-06 by this row's research pass. Quotes are verbatim; where the fetch returned only a fragment, it is marked
*(fragment)*.

**S1. FDA/CDRH, MQSA Small Entity Compliance Guide, 26 August 2024**, §I, Q3 (https://www.fda.gov/media/181152/download):

> "Can facilities store or transfer digital mammographic images using lossy compression as of the effective date of the
> regulations? No. Images that have undergone lossy compression, which does not maintain all the data related to the
> mammogram image files, would not be considered as being in their "original mammographic modality.""

Q1 of the same section: "FFDM and DBT mammographic images must be retained in their original mammographic modality."

*Covers:* FFDM and DBT, storage and transfer. It is binding in the US, gives no ratio, and rests on no reader study.

**S2. ACR–AAPM–SIIM Technical Standard for Electronic Practice of Medical Imaging** (revised 2022, amended 2023), §III.B
(https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=136):

> "Irreversible compression may be used to reduce transmission time or storage space only if the quality of the result is
> sufficient to reliably perform the clinical task."

> "The ACR and this technical standard make no general statement on the type or amount of compression that is appropriate
> to any modality, disease, or clinical application to achieve the diagnostically acceptable goal."

> "The FDA does not allow irreversible compression of digital mammograms for retention, transmission, or final
> interpretation, although irreversibly compressed images from prior studies may be used for comparison purposes, if
> deemed of acceptable quality by the interpreting physician"

*Covers:* advisory. Lossy mammography is allowed only as priors for comparison. For ultrasound the standard sets no ratio
and leaves the decision to the physician.

**S3. ACR–AAPM–SIIM Practice Parameter for Determinants of Image Quality in Mammography** (2022, amended 2023; FFDM and
DBT), §VI.E.5 (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=140): "Use of lossy compression for data storage,
transmission, and retrieval is not allowed by the FDA."

**S4. ESR, "Usability of irreversible image compression in radiological imaging"**, Insights Imaging 2011;2:103–115
(https://pmc.ncbi.nlm.nih.gov/articles/PMC3259360), Table 1, "Medically acceptable compression ratios" (UK / Canada JPEG /
Canada J2K / Germany):

> "Radiography - mammo 20 25 25 15" … "US 10 12 12"

The same paper:

> "an irreversible compression ratio of 1:10 is about 1:2.3 (based on bits) up to 3.1 (based on bytes)"

of lossless.

*Covers:* a secondary table of the RCR, CAR and DRG ratios, for JPEG and JPEG 2000. Mammography is 2D only. The RCR original
(2008) was not fetched (404); the earlier file in this repository says the RCR's mammography ratio was withdrawn in 2018.

**S5. Koff et al., "Pan-Canadian Evaluation of Irreversible Compression Ratios…"**, J Digit Imaging 2009;22:569–578
(https://pmc.ncbi.nlm.nih.gov/articles/PMC3043739). This is the CAR's evidence:

> "There was no effect of compression level or type on diagnostic accuracy of mammography images."

> "There was no effect of compression level or type on US body, US breast, US pediatric, or US musculoskeletal images."

Recommended ratios: breast CR/DR 15–25, US 8–12. Also: "we suggest to use the lowest values of the range we propose"
*(fragment)*.

*Covers:* a reader study for primary reporting in Canada, on still images coded with JPEG and JPEG 2000. Cine is not
stated.

**S6. Persons et al., J Digit Imaging 2002;15:15–21** (PMID 12134210):

> "static color and gray-scale ultrasound images compressed with JPEG at approximately 9:1 are statistically
> indistinguishable from the originals for primary diagnostic purposes."

*Covers:* still ultrasound images, JPEG, 5 readers.

**S7. Huang et al., J Imaging Inform Med 2026;39:5161–5173** (PMID 41760971), on 3-D whole-breast ultrasound with
JPEG 2000, JP3D and HEVC from 5:1 to 50:1, 4 readers:

> "WBUS images compressed at 5:1 were visually indistinguishable from the originals, and compression up to 20:1 maintained
> diagnostic performance within our dataset"

and

> "HEVC outperformed JP2K and JP3D."

*Covers:* the only study found that puts a video codec on breast ultrasound. It is single-centre and limited to its own
dataset.

**S8. DICOM PS3.5 §8.2.1**, Note (https://dicom.nema.org/medical/dicom/current/output/chtml/part05/sect_8.2.html):

> "The context where the usage of lossy compression of medical images is clinically acceptable is beyond the scope of the
> DICOM Standard."

The Defined Terms for (0028,2114) include HEVC and H.264, and not AV1 (S, PS3.3 §C.7.6.1.1.5).

**What the sources settle** (D):

* For DBT, no source gives a lossy threshold, and the binding US rule forbids lossy for interpretation, storage and
  transfer. The view's Q is therefore decided by the product's goals: navigation, then the exact frame.
* For ultrasound, the advisory band is 8–12:1 against the raw samples, for still images in JPEG or JPEG 2000. By S4's
  conversion that is about 2.6–5.2× against lossless.
* Ratios do not transfer between codecs, between stills and cine, or between noise-like speckle and smooth anatomy (T).
  So these figures are a reference line, never a rule.

**For scale only** (D, the sweeps' rows above): TRUS at G 8 is 3.7–3.8× against exact at Q 8 and 12.0–12.7× at Q 24. DBT at Q 8 is
4–14× against exact.

## 4 · Which settings are worth timing

**DBT** (T, from §2):

* **The faithful band, Q 8–12 at G 1.** The noise rule picks Q 8 on 12-bit and Q 12–16 on 10-bit at the 1.03 bar. G 1
  costs ≤ ×1.02 in bytes up to Q 8, and from Q 10–12 groups start to pay.
* **The fast-scroll band, Q 16–24 at G 8–16.** These are a sixth to a sixtieth of Q 8's bytes. They are past the noise
  rule, and the phone already prefers Q 24 G 16 except for a jump into an undecoded group.

  The decision is not "which Q" but whether a second, coarse view beside the faithful one earns its complexity
  (MODES-ONE and the window's design own that). So the protocol times the band's edges, not every rung.

**Ultrasound** (T):

* No noise rule exists, so the cell has to make one. Q 8, 12, 16 and 24 are timed at G 8.
* G 16 is timed at Q 12 only. It saves about 23 % on the sweeps (V0-INVENTORY), but it costs the element late callbacks
  (M, synthetic).
* G 1 is out: it costs ×2–2.9 in bytes (M).

**The 4:2:0 lossy form** is the element's, so it is measured beside the 4:0:0 form whenever HW-CLIP-KIT's ingest is
pushed. Without it, the cells run 4:0:0 alone and say so.

## 5 · Protocol for QG-MODALITY-MEASURE (pre-registered 2026-12-06, before any row)

**Fixtures and their limits.** For DBT: `dbts_a1`, `dbts_b1`, `dbts_c1`. For ultrasound: `uscine_crc1`–`3` and `ustrus_1`.
`usb_cine_long` is a path check only, and no quality is read from it. There is no sound breast cine, so every ultrasound
verdict is scoped to liver and prostate B-mode and is marked provisional for breast.

**Cells.**

| modality | cells (Q, G) |
| --- | --- |
| DBT | (8, 1) the base · (10, 1) · (12, 1) · (12, 8) · (16, 8) · (24, 16) |
| ultrasound | (8, 8) the base · (12, 8) · (16, 8) · (24, 8) · (12, 16); each in 4:0:0, and in 4:2:0 when HW-CLIP-KIT's form is pushed |

**Encoding.** Every cell is coded by the product's ingest (`ingest_coded.py --lossy Q G`, libaom pinned as in
`lossy_args`). Every frame is decoded back.

**Per cell, from the coded rows (no timing):**

* bytes ÷ exact;
* PSNR and SSIM, over the whole frame and over the tissue mask (non-zero samples);
* e_N/σ, as worst frame and median, by `quality.noise_band` beside the noise rule's x;
* the largest error in display units at the series' first header window.

**Per cell, timed** (one host, headless Chromium, software decode):

* decode per frame in order, through WebCodecs and through dav1d-WASM;
* for G > 1, a jump to the middle of a group;
* for ultrasound, the element's step time and its share of callbacks later than 22 ms, using `element-step`'s harness on
  the real clip.

**Timing method.**

* The cells of one series are interleaved in rounds: ABAB… with the base twice per round as an A/A. There are 8 rounds.
* Network cells: the time until every frame has arrived, on the relay at `lab/links/forms.json`'s LTE form and unshaped,
  with the same interleaving.
* The host's saturation is stated. A decode slower than the host's own frame period is not a phone claim.

**The rule, written before the rows.**

1. **Faithful view, DBT.** For each volume, the highest-Q cell whose worst frame has e_N/σ ≤ 1.03, with ties going to
   fewer bytes. If that is not Q 8 on all three volumes, propose it, with the bytes and the time it saves on the LTE form.
2. **Faithful view, ultrasound.** Same as rule 1, with one gate: σ must first be shown to measure noise on these clips.
   On a frame pair 1/32 s apart, the finest band's ρ must be < 0.5, or e_N/σ must track the step Δ ÷ √12 within 10 % at
   Q 8. If σ fails that test, there is no ultrasound noise rule, and the faithful pick is "no worse than Q 8 on PSNR and
   SSIM by more than the A/A spread". It is then marked as having no fidelity anchor.
3. **Group length for ultrasound.** Propose G 16 over G 8 only if:
   * it saves ≥ 15 % of bytes at equal Q;
   * the element's share of callbacks later than 22 ms stays ≤ 5 %; and
   * its step time's median stays under one frame period (31 ms).
4. **Coarse view.** Report (16, 8) and (24, 16) on DBT, and (24, 8) on ultrasound, as the cost of a second view: their
   bytes, PSNR, SSIM and e_N/σ against the faithful pick's, and their time saved. Adopt nothing. These go to MODES-ONE and
   the owner, with the quality of the evidence stated (Amendment 23).
5. **What to time beyond this row.** Any setting a rule proposes is timed afterwards on the phone, a local row with one
   command. A cloud row decides nothing about feel.

**Predictions** (T, from §2):

* At the 1.03 bar, DBT's faithful pick stays at Q 8 on `dbts_a1` and `dbts_c1`, and is Q 10–12 on `dbts_b1`.
* Ultrasound's σ gate fails (ρ 0.64 on `usb_cine`), so no noise rule comes out of it.
* G 16 for ultrasound saves 15–25 % in bytes, but fails the element's 5 % gate.
* Decode time falls by under 30 % from Q 8 to Q 24 at equal G, because resolution, not Q, sets most of a frame's decode.

**Each prediction is disproved by** the opposite row.

**What this protocol cannot say:**

* visual losslessness (that needs readers);
* anything about breast ultrasound beyond its scope (no sound breast clip);
* any phone's numbers;
* colour, which has no view.

## Coordinator review (2026-12-07 13:10 UTC)

Accepted; QG-MODALITY-MEASURE is released. The cells, the rule written before any row and the predictions stand as §5 gives them,
with three changes. (1) HW-CLIP-KIT is done and reviewed, so the ultrasound 4:2:0 cells are run now (`claude/us-element`), not
held for later. (2) The coded rows (bytes, PSNR, SSIM, e_N/σ, largest error) are pushed before any timing starts, so a stopped
run still leaves the rule's inputs. (3) Rule 1 picks one Q per volume; a proposal states it as the noise rule's bit-depth reading
(12-bit Q 8, 10-bit Q 12-16), not as a per-series constant. The row's latest moves to 12-08 03:30 because this sign-off came late.
