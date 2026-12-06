# The VL view's quantizer, set from each series' noise

Row NOISEPOINT, written 2026-11-07. This is theory plus a protocol, and nothing new was coded or timed. §3 is
arithmetic on rows the quality study already measured (`lab/av1/metrics/rows/shard-{1,2,3,4}.jsonl`, the 20 series it
covers), so every number in it is labelled *derived from the rows*. §8 is the protocol a later session runs.

## Verdict

**Claim.** Set the VL view's Q from one number per series, σ_min: the lowest noise of any of its frames, measured
with the quality study's Immerkær estimator. The candidate Q is the **highest Q at which AV1's AC quantizer step, in
sample units, is less than x\* · σ_min**, where x\* = **4.7584 at G 1 and 4.6359 at G 8 and 16**, each with the
estimator's error δ (0.1–5.5 % by volume) beside it. *Corrected 2026-11-11 (audit F5, F6) and re-read 2026-11-11 (B0,
[`audit-protocols.md`](audit-protocols.md) §B0, measured, derived from the committed rows):* this read "4.93 at G 1
and 4.64 at G 8 and 16", two in-sample minima of one frame each (`dbts_c1` top-10, Q 8; `dbts_b1`, Q 12) set to four
decimals; a held-out `dbts_a3` frame already fails at x 4.802 (§Noise-point protocol, measured). The audit proposed
one x\* = 4.8 ± 0.15 at every G. B0 recomputed x\* over all 19 volumes: 4.7584 at G 1, 4.6359 pooled and at G > 1,
4.8024 for 12-bit streams; G 1 and G > 1 differ by 2.6 %, over δ on 13 of 19 volumes, so by B's rule both stay. No
reading picks a ladder rung above either anchor. Every rule Q quoted below (§3, §8 and the measured sections) was
picked at the noise point's x\* (4.9293 at G 1, 4.6359 at G > 1); [`audit-protocols.md`](audit-protocols.md) §B0 tabulates picks only under the pooled and
per-depth x\*, so the picks under 4.7584 at G 1 are owed (`claude/audit-measure:lab/av1/audit/rows/b0.json`). Of F6's cost (G 16 at 2.2–3.0× G 1), §B0 3
reads under the per-depth x\*: "F6's 3× G 16 cost on `dbts_c1` goes; `dbts_b1`'s G 16 cost does not, and its G 1
cell now pays it too." The rule makes a *candidate* Q. It does not make that Q visually lossless: only a reader can say so (the study's §6 flicker test, not
run).

**Proof chain.**
1. The anchor the rule reproduces is the study's anchor (a) by noise: e_N ≤ σ on every frame
   (`lab/av1/metrics/README.md` §5).
2. *Derived* (§2). When the fine band holds white noise, the coding error in that band over the noise, e_N ÷ σ,
   depends only on the step over the noise, x = Δ ÷ σ. Here Δ = ac_q(qindex(Q), stream depth) ÷ 8, and libaom's
   source gives both the factor 8 and the tables.
3. *Derived from the rows* (§3). At low Q, e_N matches Δ ÷ √12 to within 10 % at 8, 10 and 12 bits. Over every
   frame of the 14 DBT series, e_N ÷ σ lies on one curve of x for systems A, B and C and content 2. It first goes
   above 1 at x 4.93 (G 1) and 4.64 (G 16), and it is still at or below 1 on some frames up to x 6.69.
4. *Derived from the rows* (§3). In sample, the rule never picks a Q above the measured anchor. It matches the anchor
   on 20 of 23 (series, form) cells at G 1 and on 17 of 23 at G 16, and picks one rung lower on the rest. With one
   family left out at a time, it overshoots by one rung on 1 cell at each G, worst frame 1.005 and 1.000. The bar
   the rule meets is **1.03**, the estimator's own error on integer frames of known σ (§8), not 1. *Corrected
   2026-11-11 (audit F5):* this read "inside the estimator's own 3 % error" as if the bar were 1.

**Valid for:** the DBT fixtures only. These are the 14 DBT series of the 20 the study covers: `dbts_a1`, `a2`, `b1`,
`b2`, `b3`, `b5`, `c1` … `c5`, `dbt10_ea1141`, `dbt12_ea1141`, `dbt12_c`. Within them, σ_min ranges over 10.5–14.8
on 12 bits and 3.4–5.6 on 10 bits. The rule does not hold for TRUS: the DBT x\* picks one rung too high on
`ustrus_2`. It does not hold for MR, whose curve crosses 1 near x 15. It gives no Q at all on lossy-sourced input.
There is no breast ultrasound cine or ABUS among the fixtures.

**What would change it:**
* a held-out DBT series whose rule Q has a worst frame above e_N ÷ σ 1.03 (§8, P1);
* a reader study that finds the noise anchor visible;
* breast ultrasound data, which needs its own x\*.

**Owed:**
* ~~the held-out test (§8)~~ done 2026-11-09 (§Noise-point protocol, measured): P1 and P3 hold on 10 of 10 cells of
  five DBT series, worst frame 0.888–0.969 at the rule's Q. Its five series come from systems already in sample, so
  it does not leave a scanner or a dataset out (audit F8). *Corrected 2026-11-11: this line still listed it as owed.*
* the rule's Q at every cell under B0's x\* 4.7584 at G 1 (§Claim);
* a timing of the estimator on `dbts_a1`, `dbts_b1` and `dbts_c1`;
* Q values between the ladder rungs;
* a tile-level reading of how noise varies by region;
* an x\* for each modality the fixtures lack;
* the §6 flicker test.
* the rule's Q on the three timed volumes, at full size and on two screens: §[The rule judged at the screen's scale](#the-rule-judged-at-the-screens-scale-theory-and-one-cell-a-fixture-2026-12-06), 2026-12-06.

## Terms

Defined here for this file, in the brief's words.

* **VL view.** The visually lossless AV1 view, used for scrolling, cine and diagnosis.
* **Residual.** Exact − decoded view (+ offset), coded HTJ2K lossless.
* **G.** Frames per keyframe.
* **Q.** libaom's quantizer (`--cq-level`, 0–63).
* **PCS.** The separate service that receives, parses and encodes studies before this PACS serves them.
* **σ, e_N, in-window.** As `lab/av1/metrics/README.md` §Terms defines them. σ is a frame's noise in the 3 × 3
  Laplacian's band, and e_N is the coding error in that same band.
* **σ_min.** The lowest σ over a series' frames.
* **Δ.** `av1_ac_quant_QTX(qindex, 0, depth) ÷ 8`: the AC step in sample units at the stream's depth.
* **x.** Δ ÷ σ, both in stream units.
* **B.** The stream's depth (8, 10 or 12). It can differ from the series' depth b: 9 bits go into a 10-bit stream
  and 11 bits into a 12-bit stream, unshifted (`lab/av1/profiles/bytes.py` `forms`).

## 1 · The question, and what binds it

Two designs lead. One is the VL view plus a whole HTJ2K frame. The other is the VL view plus an HTJ2K residual. Each
has one choice that depends on the noise: the VL view's Q. The quality study found the coding error reaches each
series' own noise at Q 8 on systems B and C, and at Q 4 on A (`lab/av1/metrics/README.md` §Quality metrics,
measured). It also found two series with no noise anchor at any rung: `usb_cine` and `mr9_ispy2` at G 1. This file
asks four things:

* how to turn a series' measured noise into that Q;
* what breaks the rule;
* what the PCS must measure to use it, and at what cost;
* how a later session confirms it.

**What binds the answer:**
* **No threshold exists to adopt.** The study found none in the literature for AV1 on 10–12-bit DBT. So x\* below is
  read from the rows, never set by hand.
* **The anchor is a fine-band reading, not visibility.** At e_N = σ the band's noise rises by √2 (study §5 a,
  *derived*; *corrected 2026-11-10*: only if the error is independent of the noise; at the anchor the quantizer removes
  noise and the band's noise falls, [`noise-ratio.md`](noise-ratio.md) §2.3). Above the anchor, e_N ÷ σ levels off near 1.04, because the noise has been removed (study §8). So the
  anchor marks the last Q that keeps part of the noise. That is what the rule targets, and nothing more.
* **MQSA.** A lossy DBT stream is never the interpreted frame in the US (study §1, quoting
  `docs/av1/visually-lossless.md` §1). The VL view's diagnostic use is a licensing question, and this file does not
  answer it.

## 2 · Why one number per series should suffice (*derived*)

AV1 dequantizes with one step per qindex and depth. libaom 3.15.1 states the scale of those tables
(`av1/common/quant_common.c`,
<https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.1/av1/common/quant_common.c>):

> "Regardless of the bit-depth of the input, the transform stages scale the coefficient values up by a factor of 8
> (3 bits) over the scale of the pixel values. […] All quantizers are built using this invariant of x8, 3-bit
> scaling, thus the Q3 suffix."

It also states that large transforms are an exception at quantization but not after it: "the dequantized/decoded
coefficients, even for large TX blocks, are always effectively Q3". The mapping from `--cq-level` to qindex is a table
in `av1/encoder/av1_quantize.c` (same tag, <https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.1/av1/encoder/av1_quantize.c>):
"static const int quantizer_to_qindex[] = { 0, 4, 8, 12, 16, 20, …, 240, 244, 249, 255, };". So qindex = 4Q for
Q ≤ 61. This holds under the study's knobs (`--min-q = --max-q = Q`, `--deltaq-mode=0`, `--aq-mode=0`), with every
`--q-hist` entry at Q.

The step in sample units is therefore Δ = ac_q(4Q, B) ÷ 8. Take white noise of variance σ² in the fine band. It
spreads evenly over an orthonormal transform's coefficients (profiles README §1b), so every coefficient sees the same
Δ ÷ σ. This gives three cases:
* If Δ ≪ σ, the noise coefficients are quantized uniformly, so e_N ≈ Δ ÷ √12.
* If Δ ≫ σ, they are zeroed, so e_N → σ.
* In between, e_N ÷ σ = h(Δ ÷ σ): one curve, the same for every series, whatever the depth or content.

Depth enters only through the table, and 10 against 12 bits needs no case of its own. The curve breaks down where
the fine band carries structure or noise that is not white: speckle, MR reconstruction, a source codec's artefacts.

**The low-Q end, checked against the rows.** The table compares Δ ÷ √12 with the median frame's e_N at G 1, stored
form. The series are the 12-bit DBT (`dbts_a1`, `a2`, `c1`–`c5`, `dbt12_c`, `dbt12_ea1141`), the 10-bit DBT
(`dbts_b1`, `b2`, `b3`, `b5`, `dbt10_ea1141`) and the 8-bit TRUS (`ustrus_1`, `ustrus_2`). Ranges run over those
series.

| B | Q | ac_q(4Q) | Δ | Δ ÷ √12 | e_N, rows |
| --: | --: | --: | --: | --: | --- |
| 12 | 1 · 2 · 4 | 35 · 75 · 183 | 4.38 · 9.38 · 22.9 | 1.26 · 2.71 · 6.60 | 1.28–1.30 · 2.56–2.60 · 6.29–6.53 |
| 10 | 1 · 2 · 4 | 16 · 27 · 55 | 2.00 · 3.38 · 6.88 | 0.58 · 0.97 · 1.98 | 0.63–0.64 · 1.00–1.02 · 1.96–2.05 |
| 8 | 1 · 2 · 4 | 11 · 15 · 23 | 1.38 · 1.88 · 2.88 | 0.40 · 0.54 · 0.83 | 0.40 · 0.55–0.56 · 0.81–0.82 |

At low Q the coding error depends on depth and Q and on nothing else, to within 10 %. The worst case is 10-bit Q 1,
at +10 %.

## 3 · The rows, re-read (*derived from the rows*)

Each point below is one frame of one cell. Its x is Δ ÷ that frame's σ, and its y is e_N ÷ σ. The cells are G 1, in
the stored form and, for 12-bit series, the top-10 form. In the top-10 form, σ and e_N are divided by 4 and B = 10.
Each entry is the median and the 5th–95th percentile.

| x | system A | system B | system C | content-2 DBT | TRUS | MR controls |
| --- | --- | --- | --- | --- | --- | --- |
| 0.9–1.0 | 0.30 (0.29–0.31) | 0.28 (0.28–0.30) | 0.29 (0.28–0.31) | 0.30 (0.28–0.31) | 0.28 (0.26–0.29) | — |
| 1.6–2 | 0.54 (0.47–0.57) | 0.56 (0.56–0.57) | 0.51 (0.46–0.56) | 0.49 (0.46–0.55) | 0.49 (0.44–0.56) | — |
| 3–4 | 0.96 | — | 0.92 (0.87–0.95) | 0.93 (0.86–0.95) | 0.86 (0.75–0.97) | 0.45 (0.44–0.94) |
| 4–5 | 0.99 (0.97–1.00) | 0.96 (0.92–1.00) | 0.97 (0.94–1.00) | 0.96 (0.95–0.98) | 1.02 (0.94–1.11) | 0.46 (0.45–1.01) |
| 5–6 | 1.00 (0.99–1.02) | 1.02 (1.02–1.03) | 1.03 (1.00–1.04) | 0.98 (0.97–1.05) | 1.15 (1.05–1.25) | 1.12 |
| 6–10 | 1.04 (1.02–1.06) | 1.03 (1.00–1.04) | 1.06 (1.04–1.09) | 1.06 (1.01–1.09) | 1.32 (1.19–1.42) | 0.77 (0.60–1.16) |
| > 10 | 1.05 (1.02–1.07) | 1.05 (1.03–1.22) | 1.07 (1.05–1.10) | 1.07 (1.02–1.10) | 1.54 (1.41–1.89) | 1.06 (0.91–1.63) |

**DBT collapses onto one curve.** The four DBT families agree within their spreads at every x. This holds across
12-bit (A, C, `dbt12_*`) and 10-bit (B, `dbt10_ea1141`) data, and across a neighbour-slice noise correlation ρ of
0.11–0.13 (A, C) and 0.18–0.27 (B) (`docs/av1/frame-groups.md`, median ρ at the best offset). TRUS follows the
same curve up to x 3, then rises earlier and keeps rising past 1. MR follows another curve altogether.

**Where it crosses 1, over every DBT frame:**

| G | lowest x with e_N > σ (x\*) | from | highest x with e_N ≤ σ (x_hi) |
| --: | --: | --- | --: |
| 1 | 4.929 | `dbts_c1`, top-10 form, Q 8 | 6.689 |
| 8, 16 | 4.636 | `dbts_b1`, Q 12 | 6.693 |

Inter coding lowers x\* by 6 %. A G 16 group predicts from frames the quantizer has already denoised. That fits
profiles §1b's Δ ≫ σ case, but it is *unverified* as the cause.

**The rule against the measured anchors.** The rule is: pick the highest ladder rung with Δ ÷ σ_min < x\*. The
series is the 14 DBT series above, in the stored form and, for 12-bit series, the top-10 form.

| G | cells | rule = anchor | a rung lower | a rung higher |
| --: | --: | --: | --: | --: |
| 1 | 23 | 20 | 3: `dbt10_ea1141` (8 for 12), `dbt12_ea1141` 12-bit and top-10 (4 for 8) | 0 |
| 8 | 23 | 17 | 6: those three, plus `dbts_c1` 12-bit and `dbts_c5` 12-bit and top-10 (4 for 8) | 0 |
| 16 | 23 | 17 | the same 6 | 0 |

In sample, the rule never overshoots. That is guaranteed, because x\* is the smallest failing x. The real test is
a family left out:

| G | family left out | x\* from the other three | that family's cells overshot |
| --: | --- | --: | --- |
| 1 | A · B · content 2 | 4.929 | none |
| 1 | C | 4.998 | `dbts_c1` top-10 at Q 8 (worst frame e_N ÷ σ 1.005) |
| 16 | A · C · content 2 | 4.636 | none |
| 16 | B | 4.957 | `dbts_b1` at Q 12 (worst frame 1.000) |

Both overshoots sit within the estimator's 3 % error on integer frames of known σ (study §4.4). So the rule
reproduces the anchor across families. It does not reproduce the anchor across modalities.

**What the coarse ladder costs.** When the rule falls a rung short, the bytes jump. On `dbt12_ea1141`, G 1, Q 4
takes 0.288 of HTJ2K's bytes where the anchor, Q 8, takes 0.097. On `dbt10_ea1141` the figures are 0.216 at Q 8
against 0.126 at Q 12. Every miss lies in the band x\* ≤ x < x_hi, where a frame can go either way. That is the case
for the confirm step in §4 and for Q values between rungs (§8 P3).

## 4 · The rule

The PCS runs it once per series, before it encodes the VL view.

1. **Is the series in scope?** If its source was lossy (§5.5), or its modality has no calibrated x\*, there is no
   noise-set Q. Flag the series and stop.
2. **σ_min**, in stream units. It is the lowest `quality.sigma` over the series' frames, in-window by its first
   header window. For a top-10 form, divide by 2^(b − 10).
3. **Candidate Q:** the highest Q in 0 … 61 with ac_q(4Q, B) ÷ 8 < x\*_G · σ_min. Here x\*_G is 4.9293 at G 1 and
   4.6359 at G > 1, for DBT. Both are the exact minima (4.92935, 4.63596) truncated to four decimals; rounding up to
   4.636 would let `dbts_b1`'s own failing cell through. If not even Q 1 qualifies, there is no noise anchor (§5.1).
4. **Confirm at the edge.** If the next Q up has x < x_hi (6.69), the series is in the band where a frame can go
   either way. The PCS encodes that Q as well, and keeps it if e_N ≤ σ on every frame. For the residual design this
   check is nearly free: the PCS already holds exact − decoded, and e_N is that difference through the same
   Laplacian (`quality.noise_band`).
5. **Record** in the series' metadata: σ_min, the frame it comes from, x at the chosen Q, and whether step 4 ran.

The rule on the ladder needs the σ_min at which each rung becomes reachable (*derived* from the libaom tables and
x\*; G 1, then G > 1). Steps 1–3 need nothing more.

| B | Q 1 | Q 2 | Q 4 | Q 8 | Q 12 | Q 16 | Q 24 | Q 32 |
| --: | --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 0.89 · 0.94 | 1.90 · 2.02 | 4.64 · 4.93 | 11.6 · 12.3 | 19.1 · 20.3 | 26.6 · 28.3 | 41.3 · 43.9 | 71.0 · 75.4 |
| 10 | 0.41 · 0.43 | 0.68 · 0.73 | 1.39 · 1.48 | 3.09 · 3.29 | 4.95 · 5.26 | 6.77 · 7.20 | 10.4 · 11.0 | 17.8 · 18.9 |
| 8 | 0.28 · 0.30 | 0.38 · 0.40 | 0.58 · 0.62 | 0.99 · 1.05 | 1.39 · 1.48 | 1.80 · 1.91 | 2.64 · 2.80 | 4.46 · 4.75 |

The 8-bit row holds only for white noise, and no 8-bit DBT is among the fixtures. On TRUS the rows say it is one rung
too high.

## 5 · Edge cases

**5.1 No measurable noise.** `usb_cine` has σ 0.27–0.41 and `mr9_ispy2` has σ 0.56–0.93. For both, x at Q 1 is
above x\*, so the rule returns no Q. That matches the anchor: neither has one at G 1. A σ near √(1/12) = 0.29 is
rounding, not acquisition noise. The estimator's checks reach σ 0.25 and no lower (study §4.4), and the estimator
subtracts that rounding share itself. So a series whose σ_min is below the Q 1 entry of §4's table has no noise to
hide error in. The rule declines to set a Q. Choosing one for such a series is the owner's call, and this file does
not invent one: the lowest rung, HTJ2K alone, or a Q from the study's scrolling anchor (b). The PCS reports the flag.

**5.2 Very high noise.** Higher σ_min allows higher Q: on 12 bits, σ_min 26.6 reaches Q 16. Two cautions:
* e_N looks only at the finest band. Above the anchor, the error grows in the coarser bands, where structure lives,
  and e_N cannot see it. On every DBT fixture, the noise anchor sits at or below the PSNR knee (study §Per series:
  A 4 against 8; B 8–12 against 8–12; C 8 against 8). So the fixtures never ask the rule to go past the knee.
* No fixture has σ_min above 14.8 on 12 bits or 5.6 on 10 bits. The rule is not claimed beyond those values.

§8 P5 runs a noise-raised arm to test the encoder side. It cannot stand in for real high-noise acquisitions.

**5.3 Noise that varies by slice.** Across the DBT series, the highest σ over the lowest σ is:
* 1.01–1.08 on B (for example, `dbts_b2` 3.36–3.40);
* 1.17–1.33 on A (`dbts_a2` 10.8–14.3);
* 1.21–1.24 on C.

On TRUS the ratio is 2.7–4.8 (`ustrus_1` 0.79–3.78). σ_min is the right input because the anchor is per frame. The
cost is that most frames are coded finer than their own noise needs. Near Q 8, one integer step of Q moves Δ by
13–16 %. On DBT, therefore, a per-frame σ would gain up to two integer steps on the noisiest frames, and never a
ladder rung (*derived*). A per-frame Q is a structural change to the encode, and the data gives no reason to
make it.

**5.4 Noise that varies by region.** σ is one number per frame, taken over in-window samples. Quantum noise grows
with signal, so a region quieter than the frame mean gets error above its own noise even when e_N ≤ σ overall. The
rows cannot show how large that effect is, because no tile-level σ or e_N was kept. §8 P4 measures it. AV1's
segment-level delta-q could follow it, but the study's knobs turn delta-q off, and nothing here proposes turning it
on.

**5.5 Lossy-sourced input.** A lossy source's quantizer has already removed the acquisition noise. What is left is
its own artefacts, and the curve no longer applies. `usb_cine`'s y reaches 2.62 (median, x > 10). The rule must not
run on such input. DICOM records the history:

> "Lossy Image Compression (0028,2110) … Specifies whether an Image has undergone lossy compression (at a point in its
> lifetime). Enumerated Values: 00 Image has not been subjected to lossy compression. 01 Image has been subjected to
> lossy compression. Once this Attribute has been set to a Value of "01" it shall not be reset."
> — DICOM PS3.3 C.7.6.1, <https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.html>

The attribute is Type 3 there (optional), so its absence proves nothing. The PCS checks three things:
* the attribute;
* a lossy transfer syntax on receipt;
* σ_min below the Q 1 entry, which catches `usb_cine` but would miss `usb_cine_rgb`, whose σ 0.78–1.10 is the
  source codec's leftovers.

Whether the three cine fixtures carry the attribute is *unverified*; §8 P6 reads it.

**5.6 10 against 12 bits, and the depths in between.** These need no case of their own (§2): Δ comes from the
stream's table, and σ is measured in stream units. A 9-bit series in a 10-bit stream, or an 11-bit series in a
12-bit stream, uses the stream's table with σ unshifted. A top-10 form uses the 10-bit table with σ ÷ 4. The rule
agrees with the anchor on the top-10 forms in sample (§3).

## 6 · Which σ estimator, and why

The two studies estimated σ differently:
* the bytes run used a wavelet MAD (`lab/av1/profiles/noise.py`: the finest diagonal Haar detail, median |d| ÷
  0.6745, per frame);
* the quality study used Immerkær's Laplacian (`lab/av1/metrics/quality.py` `sigma`: mean |I ∗ N|, edges left out,
  rounding taken off).

**The rule uses Immerkær's, for three reasons:**
1. **It matches the anchor's band.** x\* was calibrated against e_N, the error through the same Laplacian. The MAD
   reads a different band. Its ratio to Immerkær's σ is not a constant, so it cannot be divided out: on DBT it runs from
   1.08 (`dbts_b1`, `dbt12_c`) to 1.44 (`dbt10_ea1141`), and it is 1.97 on `mr_ispy1` (*derived from the rows*: `noise.jsonl` against the
   series rows).
2. **It holds on integer data.** On integer frames the MAD comes only in steps of 0.5 ÷ 0.6745 = 0.741, and it is
   within 10 % only from σ 4 up (profiles README, its σ check). That leaves system B at the edge and reads
   `usb_cine` as 0.00. Immerkær's estimator reads within 3 % from σ 0.25 up, on smooth and edge scenes alike
   (study §4.4, checked and mutated).
3. **It resolves the low end.** §5.1's rule needs to tell σ 0.3 from σ 0.9. The MAD's 0.741 steps cannot.

**Its limits, inherited:**
* It sees the finest band only. Noise blurred by a 0.5 px Gaussian reads 66 % of its σ (study §4.4). So σ here is
  not the total noise, and the rule never claims it is.
* Its primary text is *unverified*: the publisher refused (study [M3]).

## 7 · What the PCS measures at ingest, and its cost

**What it measures:**
* σ per frame, by `quality.sigma` on the stored values, in-window by the first header window (all samples if the
  series has none). σ_min is the minimum.
* B and the form, from Bits Stored and the chosen form.
* The lossy history, as §5.5 describes.
* The modality, to pick its x\*.
* e_N per frame at the candidate Q, when §4 step 4 runs.

**Cost (*derived*, not timed).**
* The study's shard plan charges 0.3 CPU s a megapixel for a whole series row. In its words: "controls 4.4
  (lossless AV1 4.1, the series row 0.3)" (`lab/av1/metrics/README.md` §Shards). That row computes σ, the neighbour
  steps and every window's display moves. σ alone costs less, but the plan does not say how much less, and nothing
  has timed σ apart from the rest: *unverified*.
* Using 0.3 CPU s/Mpx as the ceiling, one core spends at most:

  | series | Mpx | CPU s |
  | --- | --: | --: |
  | `dbts_a1` | 114 | 34 |
  | `dbts_c1` | 169 | 51 |
  | `dbts_b1` | 426 | 128 |

* Against that, the lossy encode costs 3.4–6.0 CPU s/Mpx summed over the ten rungs, in the stored and top-10 forms (study §8): roughly half a rung's
  encode, on average.
* Step 4 adds one encode, and only on series in the band where a frame can go either way.
* For the residual design, the e_N check reuses the residual. For the whole-frame design, it needs a decode of the
  VL view. Decode, measurement and y4m together came to 0.27 CPU s/Mpx in the study's pilot.

§8 P2 times σ.

*Added 2026-11-19:* where σ_min sits in the Rust ingest, the port's cost and the window it needs are theory and a
pre-registered protocol in §[σ_min in the Rust ingest](#σ_min-in-the-rust-ingest-theory-and-protocol-2026-11-19).

## 8 · Protocol, pre-registered

Run unchanged. On the study's host, if it is the same class: 4 cores, 15 GB, four cells in flight, one thread each.
Claim nothing past that host.

Use the study's tools as they stand: libaom 3.15.1 at cpu6 with `aomenc_args` unchanged, dav1d 1.5.4, `cell.py`
`series_row` and `measure`, and `checks.py`, run first. Take Δ from `av1_ac_quant_QTX` at libaom v3.15.1.

**Before running, check that libaom's AC tables are the AV1 specification's `Ac_Qlookup`**
(<https://aomediacodec.github.io/av1-spec/>, §Dequantization functions), entry by entry. Mutate the check by moving
one entry, and confirm the check fails.

**Fixtures:**
* **Held out.** Shard 3's five DBT series: `dbts_a3`, `a4`, `a5`, `dbts_b4`, `dbt10_d`. Their series rows, and so
  their σ, are already in `rows/shard-3.jsonl`, but no cell was coded. Their predictions are below, written before
  any encode.
* **Timed.** `dbts_a1`, `dbts_b1`, `dbts_c1` (EA1141). Systems A and C are 12-bit, with noise σ 13–18 and ρ
  0.11–0.13. System B is 10-bit, with σ 4.4–6.7 (`b4` and `b5` 1.9–2.4, as the brief gives them; *unverified*
  against these rows, which read `b4` 5.6 and `b5` 3.6–3.7 on Immerkær's estimator) and ρ 0.18–0.27.
* **Excluded.** No breast ultrasound cine or ABUS exists among the fixtures, so the protocol says nothing of them.

**Pre-registered predictions,** stored form, from σ_min in the shard-3 rows.

| series | B | σ_min | ladder Q, G 1 · G 16 | edge band (step 4 runs at) | Q in 0 … 61, G 1 · G 16 |
| --- | --: | --: | --- | --- | --- |
| `dbts_a3` | 12 | 12.76 | 8 · 8 | no (Q 12 at x 7.38) | 8 · 8 |
| `dbts_a4` | 12 | 13.16 | 8 · 8 | no (Q 12 at x 7.15) | 8 · 8 |
| `dbts_a5` | 12 | 10.91 | 4 · 4 | yes, Q 8 at x 5.23 | 7 · 7 |
| `dbts_b4` | 10 | 5.56 | 12 · 12 | yes, Q 16 at x 6.00 | 13 · 12 |
| `dbt10_d` | 10 | 3.89 | 8 · 8 | yes, Q 12 at x 6.26 | 9 · 9 |

**The arms.** On each held-out series, at G 1 and G 16, in the stored form, encode four Q values:
* the ladder rung below the rule's;
* the rule's rung;
* the two ladder rungs above it;
* the in-between Q from the last column, and that Q + 1.

Report each frame's e_N ÷ σ, the bytes ÷ HTJ2K, and the measured anchor (study §5 a). That is 12 encodes a series,
about 8 000 CPU s with their measurement across the 867 Mpx of the five series (*derived* from the study's §8 costs,
about 0.6 h on 4 cores).

**Decision rules.** 1.03 is the estimator's own error on integer frames of known σ (study §4.4), so a frame within
it cannot be told from 1.

* **P1 · The rule holds across series.** It holds if the worst frame at the rule's ladder Q is at or below 1.03 on
  every held-out cell. It is refuted by any cell above 1.03. Then x\* is recomputed with the held-out frames
  included, by §3's definition, and the rule is re-read in sample. No new bar is set.
* **P2 · Cost, measured.** On `dbts_a1`, `dbts_b1` and `dbts_c1`, time `quality.sigma` over all frames, and over
  every fourth frame. Interleave the two in a Williams order, five rounds (`lab/scripts/order.py`), CPU s, medians.
  Every fourth frame is adopted if it gives the same candidate Q (§4 step 3) on all 23 in-sample cells and all 5
  held-out ones. The decision rests on the rule's output, not on a σ tolerance.
* **P3 · Q between rungs.** h(x) is continuous (§2), so the in-between Q should hold too. It holds under P1's rule
  on every held-out cell, and the bytes it saves against the ladder Q are reported. It is refuted as P1 is. If it is
  refuted, the PCS keeps ladder rungs.
* **P4 · Region, reported.** On `dbts_a1`, `dbts_b1` and `dbts_c1`, at their rule Q, take e_N and σ over 64 × 64
  tiles that lie wholly in-window. Report the share of tiles above 1.03, the tiles' σ against their mean signal, and
  where the tiles above 1.03 sit. This arm is reported, not decided: whether a regional excess calls for a regional
  Q is a design question for the owner, and the rule makes no claim on it.
* **P5 · Encoder side at high noise.** On `dbts_c1`'s middle 8 frames, add white Gaussian noise so that σ_min
  becomes 2× and 4× its own value. Round, clip and re-measure σ. Then run the rule and the ladder around its Q. P5
  holds under P1's rule. It tests §2's curve beyond the fixtures' σ and nothing else: it is not real high-noise
  acquisition.
* **P6 · Lossy-history fields.** For `usb_cine`, `usb_cine_rgb` and `us_liver`, read (0028,2110), (0028,2112),
  (0028,2114) and the transfer syntax from the fetched headers. Report which of §5.5's three tests flags each. No
  verdict.
* **Mutations, one per new reading:**
  * Δ taken from the 8-bit table on a 12-bit stream: P1's predictions move by two or more rungs, and the run must
    see that.
  * σ_min replaced by the median σ: `dbts_a2`'s in-sample cell must overshoot.
  * The tile mask shifted by one tile: P4's share must change.

**When to report.** Commit P1–P6 together, with every cell, including any that miss. Do not change anything above
this section.

## Sources

Read 2026-11-07.

* libaom v3.15.1, `av1/common/quant_common.c` (the Q3 scaling comment; `ac_qlookup_QTX`, `_10_`, `_12_`) and
  `av1/encoder/av1_quantize.c` (`quantizer_to_qindex`):
  <https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.1/av1/common/quant_common.c>,
  <https://aomedia.googlesource.com/aom/+/refs/tags/v3.15.1/av1/encoder/av1_quantize.c>.
* DICOM PS3.3 §C.7.6.1 and its §C.7.6.1.1.5:
  <https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.html>.
* The AV1 specification, §Dequantization functions: <https://aomediacodec.github.io/av1-spec/>. It is cited for
  §8's table check and was not re-read here.
* The quality study, `lab/av1/metrics/README.md` (§4.4, §5, §8, §Shards, §Quality metrics, measured), with its
  sources [M3] and [M4] as it gives them. Its rows are `lab/av1/metrics/rows/shard-{1,2,3,4}.jsonl`.
* The bytes run, `lab/av1/profiles/README.md` (§1b, its σ check) and `lab/av1/profiles/results/noise.jsonl`.

The §3 arithmetic, for a re-run. For every cell, every frame, in the stored and top-10 forms: x = ac_q(4Q, B) ÷ 8 ÷
σ_frame and y = `err_noise_band` ÷ σ_frame, with both divided by 4 and B = 10 for the top-10 form. x\* is the smallest
x with y > 1 over the DBT series at that G, and x_hi is the largest x with y ≤ 1.

## Noise-point protocol, measured

Row NOISERUN, run 2026-11-09 on `claude/av1-noise-point`, from commit `972269c4` (§8 as pre-registered; nothing above
this section changed). **Fixtures:** DBT from EA1141: systems A and C 12-bit, B 10-bit, and content-2 `dbt10_d`
10-bit. No breast ultrasound cine or ABUS exists in the fixtures, so nothing here speaks for them.

### Verdict

**Claim.** On the five held-out DBT series of shard 3 (`dbts_a3`, `a4`, `a5`, `dbts_b4`, `dbt10_d`), the rule picked
the predicted Q on all 10 (series, G) cells, and the worst frame at that Q is 0.888–0.969 ÷ σ: **P1 holds, 10 of 10**.
The in-between Q holds too (worst 0.888–0.981, **P3 holds, 10 of 10**) and saves 14–57 % of the bytes on 3 of the 5
series. σ on every fourth frame is **not adopted** (P2): it moves `dbts_b1` at G 16 from Q 8 to Q 12. The host-side
cost of σ on every frame is 0.05–0.09 CPU s/Mpx.

**Proof chain.**
1. libaom v3.15.1's AC tables equal the AV1 specification's `Ac_Qlookup`, all 768 entries; the check fails when one
   entry moves. qindex = 4Q for Q 0–61.
2. The five predictions, recomputed from the shard-3 series rows before any encode, equal §8's table.
3. 53 cells encoded with `aomenc_args` unchanged, every frame measured by `cell.measure`; every cell's `--q-hist` is
   its Q alone. Worst frame at the rule's Q: 0.969, 0.958, 0.578, 0.956, 0.888 (G 1) and 0.969, 0.957, 0.578, 0.956,
   0.887 (G 16).
4. Against the measured anchor (e_N ≤ σ on every frame, ladder rungs from the lowest arm up): rule = anchor on 7 of
   10 cells, one rung lower on 3 (`dbts_a5` G 16, `dbt10_d` G 1 and 16), higher on none.
5. The three mutations each show: the 8-bit table moves the predictions to Q 24–40; the median σ makes `dbts_a2`
   G 1 overshoot (Q 8 against its anchor 4); the shifted tile mask changes P4's share on 5 of 6 cells.

**What it does not show.** The held-out frames lower the in-sample G 1 minimum: one frame of `dbts_a3` at Q 9 reads
e_N ÷ σ 1.0001 at x 4.802, under x\* 4.929. No rule Q came near it (Q 9 was the arm above the in-between Q), and it
is inside 1.03, so P1 is not refuted and x\* is not re-read. It does mean **x\* is not a strict bound on new series**:
the bar the rule meets is 1.03, not 1.

**What would change it:** a DBT series, from these or other systems, whose rule Q has a frame above 1.03; a reader
study that sees the noise anchor (§6 flicker test, not run); a system whose noise is not white in the fine band.

**Owed:** the §6 flicker test; an x\* for any modality but DBT; DBT from systems other than these; σ_min beyond
14.8 (12-bit) and 5.6 (10-bit) on real acquisitions (P5 is synthetic); a decision on the tile excess (P4).

**For the product.** The VL view will take its Q per series from this rule, at ingest, in the PCS. **For DBT from
systems A, B and C, the rule as written is ready as a candidate Q,** with three conditions the run adds: σ over every
frame, not a subset (P2); step 4's edge confirm kept, because the rule's margin is to 1.03, not to 1; and the integer
Q (P3) is safe on these five series and saves bytes. It is **not ready for any other modality.** Before one uses it,
calibrate on that modality's own coded frames: x\* at G 1 and G > 1 by §3's definition, x_hi, the σ floor below
which there is no noise anchor (§5.1), and a lossy-history test that does not rely on (0028,2110) alone (P6: the
breast cine fixtures have no DICOM header at all, and σ misses `usb_cine_rgb`); then a held-out check like this one.
TRUS (one rung too high, §3) and MR (crosses near x 15) already show the DBT x\* does not carry over.

### Method card

* **Input.** The fetched sets of `lab/av1/data.json`, each checked against its pinned SHA-256 by
  `lab/av1/fetch_data.sh`: held out `dbts_a3`, `dbts_a4`, `dbts_a5`, `dbts_b4`, `dbt10_d`; timed and tiled
  `dbts_a1`, `dbts_b1`, `dbts_c1`; P6 `usb_cine`, `usb_cine_rgb`, `us_liver`. σ per frame and HTJ2K bytes from
  `rows/shard-{1,2,3,4}.jsonl` as committed; the in-sample cells from shards 1, 2 and 4. Commit pin `972269c4`.
* **Encode.** libaom 3.15.1 (`ingest/tools.sh`, tarball SHA-256 pinned), `aomenc -o OUT --limit=N --q-hist=64
  --disable-warning-prompt` + `aomenc_args(form, Q, G, N)` of `lab/av1/profiles/bytes.py` unchanged: `--ivf --good
  --cpu-used=6 --threads=1 --passes=1 --tune=psnr --end-usage=q --cq-level=Q --min-q=Q --max-q=Q --deltaq-mode=0
  --aq-mode=0 --denoise-noise-level=0 --lag-in-frames=0 --auto-alt-ref=0`, `--kf-max-dist=0` at G 1 or
  `--kf-min-dist=16 --kf-max-dist=16`, `--monochrome --profile={2 at 12 bits, 0 at 10} --bit-depth=B
  --input-bit-depth=B`. Stored form only.
* **Decode.** dav1d 1.5.4 (commit `54706fc`, meson release, bit depths 8 and 16), `dav1d -q --threads=1`.
* **Clocks.** Encode and decode CPU: `getrusage` of the child, user + system. P2: `time.process_time()` of one
  Python process around σ for the whole series, frame reads included, nothing else running.
* **Bytes.** The sum of the IVF frame payloads (`ingest.ivf_units`), over the HTJ2K control's summed bytes for the same
  series (`rows/shard-3.jsonl`). P4 and P5 count the IVF file.
* **Metrics.** e_N = `quality.noise_band` of decoded − source over the first window's in-window samples; σ = the
  series row's `quality.sigma` of that frame; worst = the maximum over frames of e_N ÷ σ. x = ac_q(4Q, B) ÷ 8 ÷ σ_min.
  The anchor is `collect.highest` over the encoded ladder rungs with every frame ≤ 1.
* **Host.** One 4-core Intel Xeon at 2.30 GHz, 15 GB, four cells in flight, one thread each; encode wall ÷ CPU 1.009
  over the 53 cells (5 117 CPU s of encode, 72 of decode, 9 254 Mpx coded). Nothing is claimed past four cells in
  flight on this host.
* **Code.** `lab/av1/metrics/noise_point.py` (steps `tables`, `predict`, `arms`, `sigma`, `tiles`, `noise`, `headers`,
  `report`). `checks.py` ran first, on `dbt10_d`, without the visibility model: every check held and each mutation was
  seen (`rows/noise-point/checks.json`; `sigma_correlated` reports, as in the shards).

### The AC table, and the predictions

libaom's `ac_qlookup_QTX`, `_10_QTX` and `_12_QTX` against the specification's `Ac_Qlookup[3][256]` (read
2026-11-09): 0 of 768 entries differ. Mutated (12-bit, qindex 32, +1): the check reports entry 32 and fails. Rows:
`ac-table.json`. The predictions recomputed by `noise_point.py predict` equal §8's table on all five series and every
column; the edge band runs on `dbts_a5`, `dbts_b4`, `dbt10_d` (x 5.23, 6.00, 6.26 at the next rung) and not on
`dbts_a3` and `a4` (7.38, 7.15). Rows: `predict.json`.

### Held-out arms, every cell

Stored form; x at σ_min; worst and median frame. Where the in-between Q equals the rule's rung, the row carries both
names; `dbts_a5`'s Q 8 is both the rung above and the in-between Q + 1. Rows: `arms.jsonl`.

| series | G | Q | arm | x at σ_min | e_N ÷ σ worst · median | frames > 1.03 | bytes ÷ HTJ2K |
| --- | --: | --: | --- | --: | --- | --: | --: |
| `dbts_a3` | 1 | 4 | rung below | 1.79 | 0.497 · 0.474 | 0 of 43 | 0.300 |
| `dbts_a3` | 1 | 8 | rule, in-between | 4.47 | 0.969 · 0.961 | 0 of 43 | 0.097 |
| `dbts_a3` | 1 | 9 | in-between + 1 | 5.19 | 1.009 · 0.999 | 0 of 43 | 0.071 |
| `dbts_a3` | 1 | 12 | rung above | 7.38 | 1.041 · 1.030 | 21 of 43 | 0.029 |
| `dbts_a3` | 1 | 16 | two above | 10.28 | 1.044 · 1.033 | 33 of 43 | 0.013 |
| `dbts_a3` | 16 | 4 | rung below | 1.79 | 0.497 · 0.470 | 0 of 43 | 0.299 |
| `dbts_a3` | 16 | 8 | rule, in-between | 4.47 | 0.969 · 0.958 | 0 of 43 | 0.097 |
| `dbts_a3` | 16 | 9 | in-between + 1 | 5.19 | 1.009 · 0.996 | 0 of 43 | 0.070 |
| `dbts_a3` | 16 | 12 | rung above | 7.38 | 1.041 · 1.031 | 25 of 43 | 0.025 |
| `dbts_a3` | 16 | 16 | two above | 10.28 | 1.044 · 1.032 | 32 of 43 | 0.008 |
| `dbts_a4` | 1 | 4 | rung below | 1.74 | 0.497 · 0.463 | 0 of 69 | 0.300 |
| `dbts_a4` | 1 | 8 | rule, in-between | 4.33 | 0.958 · 0.948 | 0 of 69 | 0.101 |
| `dbts_a4` | 1 | 9 | in-between + 1 | 5.03 | 0.995 · 0.987 | 0 of 69 | 0.074 |
| `dbts_a4` | 1 | 12 | rung above | 7.15 | 1.031 · 1.023 | 3 of 69 | 0.029 |
| `dbts_a4` | 1 | 16 | two above | 9.96 | 1.035 · 1.026 | 13 of 69 | 0.011 |
| `dbts_a4` | 16 | 4 | rung below | 1.74 | 0.497 · 0.464 | 0 of 69 | 0.299 |
| `dbts_a4` | 16 | 8 | rule, in-between | 4.33 | 0.957 · 0.944 | 0 of 69 | 0.102 |
| `dbts_a4` | 16 | 9 | in-between + 1 | 5.03 | 0.995 · 0.985 | 0 of 69 | 0.074 |
| `dbts_a4` | 16 | 12 | rung above | 7.15 | 1.033 · 1.024 | 6 of 69 | 0.026 |
| `dbts_a4` | 16 | 16 | two above | 9.96 | 1.035 · 1.026 | 13 of 69 | 0.007 |
| `dbts_a5` | 1 | 2 | rung below | 0.86 | 0.239 · 0.221 | 0 of 71 | 0.489 |
| `dbts_a5` | 1 | 4 | rule | 2.10 | 0.578 · 0.547 | 0 of 71 | 0.279 |
| `dbts_a5` | 1 | 7 | in-between | 4.40 | 0.948 · 0.936 | 0 of 71 | 0.120 |
| `dbts_a5` | 1 | 8 | rung above, in-between + 1 | 5.23 | 1.001 · 0.993 | 0 of 71 | 0.090 |
| `dbts_a5` | 1 | 12 | two above | 8.63 | 1.071 · 1.057 | 71 of 71 | 0.031 |
| `dbts_a5` | 16 | 2 | rung below | 0.86 | 0.254 · 0.233 | 0 of 71 | 0.472 |
| `dbts_a5` | 16 | 4 | rule | 2.10 | 0.578 · 0.545 | 0 of 71 | 0.277 |
| `dbts_a5` | 16 | 7 | in-between | 4.40 | 0.947 · 0.931 | 0 of 71 | 0.119 |
| `dbts_a5` | 16 | 8 | rung above, in-between + 1 | 5.23 | 1.000 · 0.991 | 0 of 71 | 0.088 |
| `dbts_a5` | 16 | 12 | two above | 8.63 | 1.071 · 1.057 | 71 of 71 | 0.026 |
| `dbts_b4` | 1 | 8 | rung below | 2.74 | 0.751 · 0.748 | 0 of 84 | 0.185 |
| `dbts_b4` | 1 | 12 | rule | 4.38 | 0.956 · 0.952 | 0 of 84 | 0.096 |
| `dbts_b4` | 1 | 13 | in-between | 4.78 | 0.981 · 0.977 | 0 of 84 | 0.082 |
| `dbts_b4` | 1 | 14 | in-between + 1 | 5.19 | 1.002 · 0.997 | 0 of 84 | 0.071 |
| `dbts_b4` | 1 | 16 | rung above | 6.00 | 1.028 · 1.024 | 0 of 84 | 0.053 |
| `dbts_b4` | 1 | 24 | two above | 9.19 | 1.061 · 1.056 | 84 of 84 | 0.021 |
| `dbts_b4` | 16 | 8 | rung below | 2.74 | 0.751 · 0.729 | 0 of 84 | 0.182 |
| `dbts_b4` | 16 | 12 | rule, in-between | 4.38 | 0.956 · 0.948 | 0 of 84 | 0.088 |
| `dbts_b4` | 16 | 13 | in-between + 1 | 4.78 | 0.981 · 0.975 | 0 of 84 | 0.074 |
| `dbts_b4` | 16 | 16 | rung above | 6.00 | 1.029 · 1.024 | 0 of 84 | 0.046 |
| `dbts_b4` | 16 | 24 | two above | 9.19 | 1.062 · 1.057 | 84 of 84 | 0.014 |
| `dbt10_d` | 1 | 4 | rung below | 1.77 | 0.527 · 0.525 | 0 of 48 | 0.414 |
| `dbt10_d` | 1 | 8 | rule | 3.92 | 0.888 · 0.885 | 0 of 48 | 0.198 |
| `dbt10_d` | 1 | 9 | in-between | 4.50 | 0.922 · 0.919 | 0 of 48 | 0.169 |
| `dbt10_d` | 1 | 10 | in-between + 1 | 5.07 | 0.949 · 0.946 | 0 of 48 | 0.146 |
| `dbt10_d` | 1 | 12 | rung above | 6.26 | 0.993 · 0.988 | 0 of 48 | 0.110 |
| `dbt10_d` | 1 | 16 | two above | 8.57 | 1.028 · 1.023 | 0 of 48 | 0.069 |
| `dbt10_d` | 16 | 4 | rung below | 1.77 | 0.526 · 0.513 | 0 of 48 | 0.408 |
| `dbt10_d` | 16 | 8 | rule | 3.92 | 0.887 · 0.881 | 0 of 48 | 0.188 |
| `dbt10_d` | 16 | 9 | in-between | 4.50 | 0.921 · 0.918 | 0 of 48 | 0.158 |
| `dbt10_d` | 16 | 10 | in-between + 1 | 5.07 | 0.955 · 0.948 | 0 of 48 | 0.134 |
| `dbt10_d` | 16 | 12 | rung above | 6.26 | 0.991 · 0.987 | 0 of 48 | 0.099 |
| `dbt10_d` | 16 | 16 | two above | 8.57 | 1.030 · 1.025 | 0 of 48 | 0.055 |

| series | G | rule Q · worst | P1 | in-between Q · worst | P3 | bytes saved, in-between against rule Q | anchor on the ladder, rule against it |
| --- | --: | --- | --- | --- | --- | --: | --- |
| `dbts_a3` | 1 | 8 · 0.969 | holds | 8 · 0.969 | holds | 0 % | 8, equal |
| `dbts_a3` | 16 | 8 · 0.969 | holds | 8 · 0.969 | holds | 0 % | 8, equal |
| `dbts_a4` | 1 | 8 · 0.958 | holds | 8 · 0.958 | holds | 0 % | 8, equal |
| `dbts_a4` | 16 | 8 · 0.957 | holds | 8 · 0.957 | holds | 0 % | 8, equal |
| `dbts_a5` | 1 | 4 · 0.578 | holds | 7 · 0.948 | holds | 56.9 % | 4 (Q 8 reads 1.001), equal |
| `dbts_a5` | 16 | 4 · 0.578 | holds | 7 · 0.947 | holds | 57.1 % | 8 (Q 8 reads 1.000), one rung lower |
| `dbts_b4` | 1 | 12 · 0.956 | holds | 13 · 0.981 | holds | 14.2 % | 12, equal |
| `dbts_b4` | 16 | 12 · 0.956 | holds | 12 · 0.956 | holds | 0 % | 12, equal |
| `dbt10_d` | 1 | 8 · 0.888 | holds | 9 · 0.922 | holds | 14.3 % | 12, one rung lower |
| `dbt10_d` | 16 | 8 · 0.887 | holds | 9 · 0.921 | holds | 15.9 % | 12, one rung lower |

The anchor reads from the lowest arm up; the rungs below it were not encoded. **x\* with the held-out frames
included**, by §3's definition: G 1 drops from 4.929 to **4.802** (`dbts_a3`, Q 9, frame 32, σ 13.8, e_N ÷ σ
1.0001); G 8 and 16 stay at 4.636 (`dbts_b1`, Q 12). P1 holds, so per §8 this is reported and the rule is not
re-read.

### P2 · σ's cost, and every fourth frame

Williams order over the six (series, frames) units, five rounds, one process alone on the host. σ matched the
series rows to 1e-9 on every frame of every run.

| series | Mpx | every frame: CPU s, median of 5 (range) | every fourth frame | CPU s / Mpx, every frame |
| --- | --: | --- | --- | --: |
| `dbts_a1` | 114 | 5.6 (5.0–6.1) | 1.4 (1.4–1.5) | 0.049 |
| `dbts_b1` | 426 | 37.0 (34.2–38.6) | 9.7 (8.7–10.8) | 0.087 |
| `dbts_c1` | 169 | 8.2 (7.5–8.7) | 2.1 (1.9–2.3) | 0.049 |

**Decision: not adopted.** Over 28 cells × G 1 and 16 (56 picks), every fourth frame (frames 0, 4, 8, …) changes one:
`dbts_b1` at G 16, Q 8 → Q 12 on the ladder (11 → 12 in 0 … 61), because its σ_min frame (30 of 50, σ 5.258) is
skipped (5.308). Q 12 is above that cell's measured anchor, 8. σ on every frame costs 0.05–0.09 CPU s/Mpx here,
under §7's 0.3 ceiling: 6–37 s a series on one core.

### P4 · Region, reported

64 × 64 tiles wholly in-window, every frame, at each series' rule Q; σ and e_N per tile by the same functions as
per frame, on the tile alone. "Edge" tiles have a missing neighbour (the window's border or the breast's).

| series | G | Q | tiles | share > 1.03 | mask shifted one tile | tile σ, median by signal tercile low · mid · high | r(σ, signal) | share > 1.03 by signal tercile | edge · interior |
| --- | --: | --: | --: | --: | --: | --- | --: | --- | --- |
| `dbts_a1` | 1 | 4 | 16 867 | 0.0 % | 1.0 % | 10.29 · 11.51 · 12.73 | 0.78 | 0.0 · 0.0 · 0.0 % | 0.0 · 0.0 % |
| `dbts_a1` | 16 | 4 | 16 867 | 0.0 % | 1.1 % | 10.29 · 11.51 · 12.73 | 0.78 | 0.0 · 0.0 · 0.0 % | 0.0 · 0.0 % |
| `dbts_b1` | 1 | 12 | 33 200 | 1.1 % | 0.7 % | 4.88 · 5.27 · 6.09 | 0.58 | 2.1 · 1.1 · 0.2 % | 3.6 · 0.6 % |
| `dbts_b1` | 16 | 8 | 33 200 | 0.0 % | 0.0 % | 4.88 · 5.27 · 6.09 | 0.58 | 0.0 · 0.0 · 0.0 % | 0.0 · 0.0 % |
| `dbts_c1` | 1 | 8 | 15 996 | 0.7 % | 0.9 % | 11.06 · 13.25 · 17.98 | 0.90 | 1.4 · 0.5 · 0.2 % | 2.5 · 0.1 % |
| `dbts_c1` | 16 | 4 | 15 996 | 0.0 % | 0.7 % | 11.06 · 13.25 · 17.98 | 0.90 | 0.0 · 0.0 · 0.0 % | 0.0 · 0.0 % |

Noise rises with signal on all three (r 0.58–0.90). Where the rule Q sits near x\* (`dbts_b1` and `dbts_c1` at G 1),
0.7–1.1 % of tiles exceed 1.03, mostly in the quietest third and at the edge, as §5.4 expected; at the rung below
(the other four cells) none do. **The tile-mask mutation is seen on 5 of 6 cells and missed on `dbts_b1` G 16**, where
both shares are 0. Whether this calls for a regional Q is the owner's design question. Rows: `tiles.jsonl.gz`.

### P5 · Encoder side at raised noise

`dbts_c1`'s middle 8 frames with white Gaussian noise added (seeded per frame), rounded and clipped to 12 bits, σ
re-measured. G 16 here is one keyframe and seven inter frames. Rows: `noise.jsonl`.

| σ_min × | σ added | σ_min measured | rule Q | Q | x | worst · median, G 1 | worst · median, G 16 | bytes G 1 · G 16 |
| --: | --: | --: | --: | --: | --: | --- | --- | --- |
| 1 | 0 | 12.69 | 8 | 4 | 1.80 | 0.509 · 0.502 | 0.509 · 0.502 | 2 387 505 · 2 391 260 |
| 1 | 0 | 12.69 | 8 | 8 | 4.49 | 0.981 · 0.980 | 0.980 · 0.974 | 800 941 · 797 126 |
| 1 | 0 | 12.69 | 8 | 12 | 7.42 | 1.074 · 1.073 | 1.074 · 1.073 | 274 689 · 242 445 |
| 1 | 0 | 12.69 | 8 | 16 | 10.33 | 1.082 · 1.080 | 1.082 · 1.081 | 130 677 · 87 855 |
| 2 | 21.98 | 25.65 | 12 | 8 | 2.22 | 0.677 · 0.674 | 0.674 · 0.661 | 1 458 787 · 1 475 972 |
| 2 | 21.98 | 25.65 | 12 | 12 | 3.67 | 0.993 · 0.992 | 0.993 · 0.990 | 416 352 · 418 759 |
| 2 | 21.98 | 25.65 | 12 | 16 | 5.11 | 1.010 · 1.009 | 1.010 · 1.009 | 155 154 · 122 070 |
| 2 | 21.98 | 25.65 | 12 | 24 | 7.93 | 1.010 · 1.010 | 1.011 · 1.010 | 63 383 · 30 797 |
| 4 | 49.14 | 50.95 | 24 | 16 | 2.57 | 0.859 · 0.856 | 0.858 · 0.846 | 671 780 · 695 142 |
| 4 | 49.14 | 50.95 | 24 | 24 | 3.99 | 1.002 · 1.001 | 1.002 · 1.001 | 82 890 · 33 564 |
| 4 | 49.14 | 50.95 | 24 | 32 | 6.86 | 1.002 · 1.001 | 1.002 · 1.001 | 35 547 · 13 875 |
| 4 | 49.14 | 50.95 | 24 | 40 | 11.95 | 1.002 · 1.001 | 1.002 · 1.001 | 20 304 · 6 557 |

**P5 holds under P1's rule** (worst at the rule Q 0.981, 0.993, 1.002). Two readings it adds. At 4× the rule Q's
worst frame is 1.002: above 1, inside 1.03, and the strict anchor would be Q 16. And with white noise added, e_N ÷ σ
levels off at 1.00–1.01 instead of the 1.04–1.08 of the real frames, so above x\* this arm cannot tell rungs apart: it
tests the curve's rise, not its plateau. It is not a real high-noise acquisition.

### P6 · Lossy-history fields

| series | (0028,2110) · (0028,2112) · (0028,2114) | transfer syntax | σ_min under the Q 1 entry (8-bit, 0.28) | flagged by |
| --- | --- | --- | --- | --- |
| `usb_cine` | no DICOM: an AVI of MPEG-4 Part 2, yuv420p | none | 0.273: yes | σ, and the source being video |
| `usb_cine_rgb` | no DICOM: an AVI of MPEG-4 Part 2, yuv420p | none | 0.782: no | only the source being video |
| `us_liver` | 01 · 12.4 · absent | Implicit VR Little Endian (uncompressed) | 2.649: no | the attribute only |

No series is caught by all three of §5.5's tests, and each test misses one of the three. Rows: `headers.json`.

### Mutations

| mutation | expected | seen |
| --- | --- | --- |
| AC table, one entry moved | the table check fails | fails at 12-bit qindex 32 |
| Δ from the 8-bit table on a 12-bit (or 10-bit) stream | predictions move ≥ 2 rungs | `dbts_a3`, `a4`, `a5` 8 · 8 · 4 → 40; `dbts_b4` 12 → 32; `dbt10_d` 8 → 24 |
| σ_min replaced by the median σ | `dbts_a2`'s in-sample cell overshoots | G 1, 12-bit: Q 8 against anchor 4 (also `dbts_b1` G 8 and 16, `dbts_c1` top-10 G 1, `dbts_c5` top-10 G 1) |
| tile mask shifted one tile | P4's share changes | changes on 5 of 6 cells; not on `dbts_b1` G 16 (0 % both) |

## σ_min in the Rust ingest (theory and protocol, 2026-11-19)

Row NOISE-INGEST-PROTOCOL (codecs §Open 3). Theory and a protocol for NOISE-INGEST-MEASURE, a session that wrote none
of it. Nothing was built, timed or encoded here; one check ran on synthetic frames (T3). The numbers are labelled
**source**, **theory**, **derived** or **measured**.

**Question.** Can the Rust ingest (`ingest/from-parser`) measure σ_min as §4 step 2 defines it, on every frame
(P2's decision)? What does that cost beside the ingest, and where does it sit?

**Fixtures and limits.** `dbts_a1`, `dbts_b1` and `dbts_c1`: DBT from EA1141, systems A and C 12-bit, B 10-bit. All
three are whole and uncropped. One 4-core cloud host, one thread. The answer holds for these systems, not for other
modalities: §4 has no x\* for them.

### T1 · Where it sits (*theory*, read from `ingest/from-parser/src/main.rs` at `fa235641`)

* **In `code(s, i)`.** That function reads frame i into a `Vec<i32>`. It hashes the samples, encodes them as HTJ2K
  and decodes them back. σ reads the same buffer, so it adds no read. It runs on the `--jobs` workers like the rest.
* **Carried and recorded.** `Coded` gains `sigma`. `ingest()` folds the frames into σ_min and its frame, and records
  them in the exact series' metadata (§4 step 5).
* **Known before AV1.** The exact series is written before `optimal_series` runs, so σ_min is known before any AV1
  encode. §4 asks for that order: "The PCS runs it once per series, before it encodes the VL view".
* **Q stays the flag's.** `--optimal-quality` keeps its Q until the owner decides ([`../lines/codecs.md`](../lines/codecs.md) §Open 0.2). The rule's
  candidate Q is recorded beside it, not used.
* **Stream units.** The ingest codes every unsigned source over 10 bits as its 10-bit cut (`optimal::form`). The cut
  rounds half up and clamps, as the study's top-10 form does (`lab/av1/profiles/bytes.py`). So σ in stream units is
  the source's σ ÷ 2^(b − 10), and the 10-bit table applies (§4 step 2, §5.6).
* **Which bin computes it.** This holds wherever the view is encoded. If the PCS encodes the view, the PCS computes σ
  there. If the PACS assembles HTJ2K codestreams it did not code (`docs/ingest/pcs-pacs-options.md`, layout B), it
  must decode every frame first.

**The window is not in phase 1's input.** §4 measures σ in-window, by the first header window.
* For an enhanced multi-frame object, the window lives inside a functional group:

  > "Frame VOI LUT Sequence (0028,9132) 1 Window Center and Width Values applied to the Frame. Only a single Item is
  > permitted in this Sequence. >Window Center (0028,1050) … >VOI LUT Function (0028,1056) 3 … Defined Terms:
  > LINEAR LINEAR_EXACT SIGMOID"
  > — DICOM PS3.3 2026d, C.7.6.16.2.10, Table C.7.6.16-11,
  > <https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.16.2.html>

* `group::records` skips nested keys ("nested items (keys over 8 bytes) are skipped"). `mirror.py` writes only "the
  attributes a frame needs to be read". So phase 1 has no window on any fixture.
* The three series' first windows are SIGMOID on A and C and LINEAR on B (*source*: their rows'
  `windows`). Under SIGMOID no sample reaches the end codes exactly: "in-window" is the code after rounding, strictly
  inside 0 … 255, as `cell.display` builds it.
* Below a LINEAR window, the standard maps every value to the lowest code:

  > "Input values "below" the window are displayed as the minimum output value and input values "above" the window
  > are displayed as the maximum output value."
  > — DICOM PS3.3 2026d, C.11.2.1.2.1,
  > <https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.11.2.html>

So phase 1 has two choices: σ over all samples now, or σ in-window once phase 2's parser output carries the nested
window. T4 predicts which one the rule tolerates, and M4 decides it.

### T2 · The ingest's rule Q on the three (*derived* from the rows `lab/av1/metrics/rows/shard-*.jsonl` and §4's table)

The ingest's default group is G 8, so x\* is 4.6359. Ladder Q:

| series | Mpx a frame · frames | σ_min in-window (frame) | stream σ_min | rule Q at G 8 | the flag's default |
| --- | --- | --- | --: | --: | --: |
| `dbts_a1` | 2.038 · 56 | 10.485 (1) | 2.621 (cut ÷ 4) | 4 | 8 |
| `dbts_b1` | 8.520 · 50 | 5.258 (30) | 5.258 | 8 | 8 |
| `dbts_c1` | 2.453 · 69 | 12.041 (0) | 3.010 (cut ÷ 4) | 4 | 8 |

`dbts_b1` sits under 1 % below Q 12's threshold (5.26 in §4's table; P2 read 5.308 on every fourth frame and moved to
Q 12). A port that reads σ a fraction of a percent high changes its Q. That is why T3 asks for bit equality and not a
tolerance.

### T3 · A port that equals `quality.sigma` bit for bit (*theory*; *measured* on synthetic frames)

`quality.sigma` on integer frames has three steps, and a port can match each one exactly:
* **Integer filters.** It convolves the frame with an integer Laplacian and integer Sobel kernels in float64, then
  crops one sample on every side. Every value is a small integer, held exactly. The crop removes the only samples the
  border mode touches.
* **A float threshold.** The edge cut is `np.quantile(grad[keep], 0.9)`, method `linear`:

  > "( 1 - g ) * y [ j ] + g * y [ j + 1 ] where the index j and coefficient g are the integral and fractional
  > components of q * (n-1)"
  > — NumPy 2.4 `numpy.quantile`, <https://numpy.org/doc/2.4/reference/generated/numpy.quantile.html>

  NumPy computes it with `_lerp`: `a + (b − a)·g`, or `b − (b − a)·(1 − g)` when g ≥ 0.5 (`numpy/lib/
  _function_base_impl.py`, 2.4.6). On integer gradients, a port that sorts or counts, then repeats that float64
  arithmetic in that order, keeps the same samples.
* **An exact mean.** The mean of |Laplacian| over the kept samples is a sum of integers. On 12-bit data each term is
  at most 16 · 4095. On `dbts_b1`'s 8.5 M samples the sum stays under 2^53, so float64 sums it exactly in any order.
  An i64 sum divided by the count gives the same double. The last step, √(π/2) · mean ÷ 6 and the 1/12 rounding share,
  matches when done in the same order.

**Checked.** NumPy 2.4.6, SciPy 1.17.1, this file's port in NumPy integer arithmetic. 400 random integer frames
(5–120 px a side, σ 0.2–40, half of them masked) gave σ equal to `quality.sigma`'s on all 400 (*measured*, synthetic).

**Found on the way.** `quality.sigma` narrows its caller's mask in place, because `keep` is a view of `inside`. 199
of the 200 masked frames came back changed. `cell.series_row` reuses that mask for the next frame's neighbour step,
so the rows' `step` and `step_band` are taken over the in-window samples less their steepest tenth. σ is unaffected.
The port takes the mask by shared reference and does not copy this side effect. Whether the step rows need a re-read
is the codecs line's question.

### T4 · All samples against in-window (*theory*)

Outside the window, a DBT frame is mostly the region around the breast: air, or values the reconstruction set
constant.
* Where that region is flat, its Laplacian is 0 and its gradient is under the edge cut. It adds zeros to the mean,
  so σ over all samples falls about with the breast's share of the frame.
* Where it is noisy (air with quantum noise), it can pull σ either way.

Every σ the study recorded is in-window, so no row predicts how far σ moves. **Prediction:** σ_min
over all samples is ≤ in-window on all three, so the rule's Q is equal or lower: safe, and maybe costlier in bytes.

### T5 · Cost (*theory*, against *measured* Python)

**Python, measured.** P2 measured 0.049 · 0.087 · 0.049 CPU s/Mpx on `dbts_a1` · `b1` · `c1`: 100 · 740 · 119 ms a
frame.

**The port's work.**
* Both kernels are separable: Laplacian = [1, −2, 1] ⊗ [1, −2, 1], Sobel = [1, 2, 1] ⊗ [−1, 0, 1]. Over three rows
  in a ring, that is about 20 integer operations a sample.
* Pass 1 builds a histogram of the gradient, in u32 bins up to 8 · 2^b. That is 32 768 bins on 12 bits.
* Pass 2 sums |Laplacian| where gradient ≤ the threshold, in i64.
* The extra memory is three rows and the histogram.

**Prediction.** At 4–12 ns a sample on one core of this host class: **0.004–0.012 CPU s/Mpx**, 4–22× under Python.

| series | a frame | the series |
| --- | --- | --- |
| `dbts_a1` | 8–24 ms | 0.5–1.4 s |
| `dbts_b1` | 34–102 ms | 1.7–5.1 s |
| `dbts_c1` | 10–29 ms | 0.7–2.0 s |

**Against the ingest it joins.** The Rust ingest's rate is not measured (`docs/ingest/design.md`).
* HTJ2K encodes at 174–335 Mbit/s of coded output a core (`ojph_compress`, process start included; *derived* there).
* At the three volumes' lossless bytes (67.8 · 107.4 · 70.7 MB, [`snr-preview.md`](snr-preview.md)), that is 29–56
  · 51–99 · 25–47 ms a frame.
* With a decode-back assumed as costly as the encode (*theory*, unverified), the exact path is 58–111 · 103–198 ·
  49–94 ms a frame.
* σ is then **7–42 % · 17–99 % · 10–60 %** of it.

That band is wide because only the denominator's ends are known; M3 measures it. Against the view's AV1 encode
(936 ms a frame on 10-bit DBT at `good` 6, *derived* in `docs/ingest/design.md`), σ is at most 11 % on `dbts_b1`.

### Protocol, pre-registered (NOISE-INGEST-MEASURE runs it unchanged)

**Build.**
* **The crate.** `noise-ingest`, new under `lab/`, a workspace member but not a default one. Its library `sigma.rs` holds
  `sigma(samples: &[i32], w, h, inside: Option<&[bool]>) -> f64`, written as T3 and T5 describe: integer filters, a
  histogram, `_lerp`'s float order, an i64 sum.
* **The tool.** Its binary `sigma-bench` reads a series from `mirror.py`'s output, the files `from-parser` reads. It
  takes an optional mask table (one byte for each stored value: 1 if in-window) and an optional `--cut` (σ on the
  values `optimal::coded` would encode). It prints one JSON row a frame: σ, kept samples, CPU ns of the call.
* **The CPU clock.** `CLOCK_THREAD_CPUTIME_ID`, via `libc`.
* **The mask tables.** The crate's `mask.py` writes each series' table from `cell.display`'s first table, so
  the mask is the study's mask exactly.
* **The product is untouched.** The ingest's own wiring (T1) is built only after the owner's yes on the ingest page.
* **The golden test.** A unit test pins σ for 12 synthetic frames (3 sizes; noise σ 0.3, 3 and 30; masked and not).
  It runs inside `cargo test -p noise-ingest` and needs no fixture. Each mutant below must fail it.

**Fixtures.** `lab/av1/fetch_data.sh` for the three sets, each checked against `frames_sha256` in
`lab/av1/data.json`, then `ingest/from-parser/mirror.py` for each. If the cloud cannot fetch them, the row records the
error and the exact commands, and sets `blocked` (amendment 24).

**Arms.** One process alone on the host, one thread, five rounds. Each round runs the units in a Williams order
(`noise_point.order`). Raw rows are pushed after each round.

| arm | what | units |
| --- | --- | --- |
| M1 | `sigma-bench`, in-window | 3 series |
| M2 | `sigma-bench`, in-window, `--cut` (`dbts_a1`, `dbts_c1`) | 2 series |
| M3 | `from-parser SERIES OUT.sbnd --jobs 1`, process CPU s (`getrusage` of the child) | 3 series |
| M4 | `sigma-bench`, all samples | 3 series |
| M5 | `noise_point.timed_sigma(…, every=1)`, Python, as P2 ran it | 3 series |

**Predictions and what decides.**

| | prediction | decides |
| --- | --- | --- |
| P1 | M1 equals the rows' σ bit for bit on every frame (175 frames); σ_min's frame is T2's | anything but equality: stop, fix the port, read nothing else |
| P2 | M1 costs 0.004–0.012 CPU s/Mpx (median of 5); M5 reproduces 0.049 · 0.087 · 0.049 within ±20 % | ≤ 0.02 on all three: σ goes into `code()` on every frame as T1 places it; above: reported with where the time goes, and the place stays |
| P3 | M1 ÷ M3 per frame, medians: within T5's 7–42 · 17–99 · 10–60 % | reported, no threshold: the ingest page weighs it |
| P4 | M4's σ_min ≤ M1's on all three; rule Q at G 8 (T2's form) equal or lower | equal on all three: phase 1 may record σ_min over all samples for systems A–C, labelled so; lower on any: σ_min waits for phase 2's window; higher on any: all-samples σ is refused |
| P5 | M2's σ_min ÷ (M1's ÷ 4) in 0.97–1.03 | inside: either input serves; outside: σ on the source ÷ 4, as §4 writes it |

**Mutations** (each must fail the golden test and P1):
1. The quantile index (n − 1) · q read as n · q.
2. The rounding share 1/12 left in.
3. The mask ignored.
4. `_lerp`'s branch for g ≥ 0.5 dropped. It must fail at least one golden frame. If it fails none, the row adds a
   frame that it does fail.

**Reported.**
* Fixtures and limits as above.
* The host's model and cores.
* Every cell against its prediction, misses included.
* The host does not saturate: one thread on 4 cores. Nothing is claimed for `--jobs` over 1.

### Measured (NOISE-INGEST-MEASURE, 2026-11-21)

Run as pre-registered above by a session that wrote none of it; no amendment. Every number here is **measured**
unless labelled. Raw rows: [`lab/noise-ingest/rows/`](../../lab/noise-ingest/rows/) (`round-0` … `round-4.jsonl`,
one row a unit), the tables by `lab/noise-ingest/report.py` (`rows/report.md`).

**Fixtures and limits.** `dbts_a1`, `dbts_b1`, `dbts_c1` (EA1141; systems A and C 12-bit, B 10-bit), fetched by
`lab/av1/fetch_data.sh` and checked against `frames_sha256`, mirrored by `mirror.py`. 19 DBT volumes in the dataset,
these three timed; no other modality or system. One cloud host, Intel Xeon @ 2.10 GHz, 4 cores, no GPU; one process
alone, one thread; five rounds of 14 units in a Williams order (`lab/scripts/order.py`; 14 units need 14 rounds to
balance, so five are not balanced). The host does not saturate; nothing is claimed for `--jobs` over 1 or for
another CPU.

**Build.** `lab/noise-ingest` (workspace member, not default): `sigma.rs` as T3 with one change of form, not of
result: one pass keeps, per gradient value, the count and the sum of |Laplacian|, so the threshold and the kept sum
come from the two histograms with no second filter pass. `sigma-bench`, `mask.py` as written; `golden.py` makes the
golden frames and prints `quality.sigma`'s bits, which the test pins. The product is untouched.

**Mutants** (each applied alone, the golden test and P1 run, then reverted):

| mutant | golden test | P1 (175 frames) |
| --- | --- | --- |
| 1 · index n · q | fails | **survives** (175 / 175 equal: on millions of samples the 0.9-rank shift lands on the same integer gradient) |
| 2 · 1/12 left in | fails | fails (0 / 175) |
| 3 · mask ignored | fails | fails (0 / 175) |
| 4 · `_lerp`'s g ≥ 0.5 branch dropped | **survives** | **survives** |

Mutant 4 is equivalent on integer gradients as far as searched, so no frame was added: the cut acts only through
⌊threshold⌋ (the gradients are integers), and the two `_lerp` forms never gave different floors over every
n < 20 000, a < 64, d < 200, nor over 8 · 10⁷ random (n < 10⁷, a < 70 000, d < 20 000), nor on 2 388 small
generated frames. Not proven. The branch is kept because it is NumPy's order; deleting it would change no result
measured here.

| | prediction | measured | |
| --- | --- | --- | --- |
| P1 | M1 equals the rows' σ on all 175 frames; σ_min's frame is T2's | 875 / 875 equal bit for bit (175 frames × 5 rounds); σ_min 10.484796 (frame 1) · 5.257809 (30) · 12.041344 (0), T2's | **held** |
| P2 | M1 0.004–0.012 CPU s/Mpx | 0.0033 · 0.0022 · 0.0025 (median of 5; rounds 0.0032–0.0040 · 0.0019–0.0023 · 0.0023–0.0041) | **missed, low**: faster than the band on all three |
| P2 | M5 within ±20 % of 0.049 · 0.087 · 0.049 | 0.060 · 0.109 · 0.058 (×1.23 · 1.25 · 1.19); σ equal to the rows in every round | **missed** on `dbts_a1` and `dbts_b1`, held on `dbts_c1` |
| P3 | M1 ÷ M3 per frame in 7–42 · 17–99 · 10–60 % | 20.0 · 11.9 · 14.6 % (M1 6.5 · 16.7 · 6.0 ms; M3 32.6 · 140.8 · 40.7 ms a frame) | held · **missed, low** · held |
| P4 | M4's σ_min ≤ M1's on all three; rule Q equal or lower | 6.593 (frame 55) · 1.402 (36) · 4.519 (68), all lower; rule Q at G 8: 4 → 4 · 8 → 2 · 4 → 2 | **held** |
| P5 | M2 ÷ (M1 ÷ 4) in 0.97–1.03 | 1.0001 · 1.0010 | **held** |

σ was identical in every round for M1, M2 and M4.

**What each decides, by the protocol's rule.**
* P1: the port is exact; the rest is read.
* P2: ≤ 0.02 CPU s/Mpx on all three, so σ goes into `code()` on every frame as T1 places it. The band's miss is
  on the safe side. M5 ran 19–25 % slower than P2's Python on this host instance; the same code gave the same σ, so
  the difference is the host's (*theory*, not tested).
* P3: σ is 12–20 % of the exact path's CPU a frame, reported for the ingest page with no threshold. The exact path
  itself (M3, read to `.sbnd` written, `--jobs 1`) measured 32.6 · 140.8 · 40.7 ms a frame, below T5's
  58–111 · 103–198 · 49–94 on `dbts_a1` and `dbts_c1`, inside on `dbts_b1`: T5's decode-back assumption
  over-counted on the 12-bit pair (*derived*, not separated by this run).
* P4: lower on two of three, so **σ_min waits for phase 2's window**; all-samples σ is not refused (not higher on
  any) but is not recorded either. On `dbts_b1` and `dbts_c1` it would move the rule's Q from 8 to 2 and from 4 to 2.
* P5: inside, so σ on the source ÷ 4 and σ on the 10-bit cut serve alike for systems A and C.

### Note to the PCS team (draft, not sent)

> **Subject: a per-series noise figure before the view is encoded**
>
> The optimal-quality view may take its quantizer from each series' noise. For that, the encoder needs one number
> per series, σ_min: the lowest per-frame noise estimate over the series' frames.
>
> **How to compute it.**
> * Use Immerkær's Laplacian estimator.
> * Leave out the steepest 10 % of samples (by Sobel gradient).
> * Remove the integer-rounding share.
> * Count only the samples inside the series' first window.
>
> `lab/av1/metrics/quality.py` `sigma` is the reference; `lab/noise-ingest/src/sigma.rs` equals it bit for bit on
> the three timed volumes (measured 2026-11-21).
>
> **The cost.** Measured in Python: 0.05–0.09 CPU s a megapixel, every frame. In Rust, measured 2026-11-21 at
> 0.002–0.003 on one cloud core (predicted 0.004–0.012). That is seconds a series against minutes of AV1 encoding.
>
> **What we need to know from you:**
> 1. Will the parser's output carry the per-frame window? For enhanced multi-frame objects, it sits inside
>    (5200,9229) or (5200,9230) → Frame VOI LUT Sequence (0028,9132). The ingest reads top-level keys today.
> 2. Which side encodes the view, so that σ_min is computed there, on the source samples?
> 3. Will Lossy Image Compression (0028,2110) and the received transfer syntax reach the ingest? A lossy source
>    must not use this rule (§5.5).
> 4. Are the sources only the DBT systems we calibrated (A, B, C)? The rule has no calibration for other modalities
>    or systems yet.

## The rule judged at the screen's scale (theory and one cell a fixture, 2026-12-06)

Row NOISE-Q-PREVIEW (`claude/work-ledger:docs/queue/NOISE-Q-PREVIEW.md`), a session that wrote none of the sections above.
Labels: **source** (quoted or cited), **theory**, **derived** (arithmetic on named numbers), **measured** (this row's
cells). Nothing was timed.

**The question** (the owner, through the brief): the AV1 view compressed as far as "good enough" allows, the PCS
choosing Q per series. (1) Each DBT fixture's rule Q, its view's bytes against the half-size level's, and where the
first-picture crossover moves; (2) a rule judged at the screen's scale instead of full size, what it costs on zoom,
and whether one Q a series serves every screen; (3) what the PCS must compute for the rule.

**Fixtures and limits.** `dbts_a1`, `dbts_b1`, `dbts_c1` (one dataset; systems A and C 12-bit and coded as their 10-bit
cut, B 10-bit), fetched by `lab/av1/fetch_data.sh` and checked against their pinned digests. One encoder (aomenc
3.15.1 at the view's settings, `ingest.lossy_args`, G 8 as the product's default), dav1d 1.5.4. Two screens
*assumed* as preview-vs-preview's (a 1080 × 2100 phone canvas, a 1920 × 1080 desktop, DPR 1), the painter's
placement only (bilinear at pixel centres, no mipmaps). One 4-core cloud container. No reader, no phone, no other
modality: breast ultrasound has no x\* (§Verdict).

### S0 · Which e_N ÷ σ: in-window, not over all samples (*measured*)

The rule's measure is in-window (§4 step 2; `lab/av1/metrics/cell.py` `measure`). The preview comparison's
(`claude/preview-vs-preview:lab/resolution-preview/quality.py` `scores`) takes σ and e_N over **all samples**. On
these volumes the two differ by up to ×2.2, because the flat region around the breast pulls the all-sample σ down
(σ_min 1.40 against 5.26 in-window on `dbts_b1`, §Measured P4). So "e_N ÷ σ 1.74 at full size and 0.95 on a phone"
for the Q 8 view of `dbts_b1` (preview-vs-preview §12, §13.4) is not the noise rule's reading: in-window the same
frames read **0.78 at full size and 0.43 on the phone** (worst frame 0.81 and 0.44). `screen_scale.py` reproduces
the all-sample figures to the digit (1.741, 0.948; PSNR 52.0466), so the two scripts measure the same frames
differently, not different frames. Where those figures were compared with the bar 1.03, preview-vs-preview §12
(Q3) and §13.4, they are corrected in place (2026-12-06).

### S1 · Each fixture's rule Q, its bytes, and the first picture (*measured*; *derived* where marked)

§4 step 3 on the in-window σ_min (G 8, x\* 4.6359; the integer Q of §4, the ladder's beside it), then step 4 on the
next Q up (x < 6.69 on all three: 5.007, 4.636, 5.066). Bytes are the view's whole series; *v* its share of the exact
series (67.8 · 107.4 · 70.7 MB, [`snr-preview.md`](snr-preview.md), *source*). PSNR and SSIM are medians over the
frames at full size; SSIM over all samples.

| fixture | stream σ_min (frame) | rule Q (ladder) | Q | view MB | *v* | in-window e_N ÷ σ, median · worst: full size · phone · desktop | PSNR all · in-window | SSIM |
| --- | --- | --- | --: | --: | --: | --- | --- | --: |
| `dbts_a1` | 2.621 (1) | **6** (4) | 4 | 15.68 | 0.231 | 0.69 · 0.71 · 0.62 · 0.42 | 55.8 · 54.2 | 0.9975 |
| | | | 6 | 8.73 | 0.129 | 0.92 · **0.93** · 0.88 · 0.65 | 52.1 · 50.5 | 0.9940 |
| | | step 4 → **7** | **7** | 6.41 | 0.095 | 0.97 · **0.99** · 0.96 · 0.76 | 50.9 · 49.3 | 0.9920 |
| | | | 8 | 4.64 | 0.068 | 1.00 · **1.02** · 1.01 · 0.85 | 49.9 · 48.2 | 0.9899 |
| `dbts_b1` | 5.258 (30) | **11** (8) | 8 | 23.21 | 0.216 | 0.78 · **0.81** · 0.43 · 0.37 | 52.0 · 47.4 | 0.9947 |
| | | step 4 keeps **11** | **11** | 12.50 | 0.116 | 0.97 · **0.98** · 0.63 · 0.55 | 49.1 · 44.5 | 0.9894 |
| | | | 12 | 10.20 | 0.095 | 0.99 · **1.0004** · 0.69 · 0.59 | 48.5 · 43.9 | 0.9877 |
| `dbts_c1` | 3.010 (0) | **7** (4) | 4 | 17.49 | 0.247 | 0.60 · 0.63 · 0.49 · 0.28 | 57.5 · 54.3 | 0.9983 |
| | | step 4 keeps **7** | **7** | 8.19 | 0.116 | 0.93 · **0.94** · 0.82 · 0.53 | 52.4 · 49.2 | 0.9946 |
| | | | 8 | 6.24 | 0.088 | 0.99 · **1.0023** · 0.90 · 0.62 | 51.3 · 48.1 | 0.9930 |

The worst column is the full-size worst frame; the phone and desktop columns are medians (their worst frames are in the
summaries). σ_min and its frame equal §Measured's on all three (the same estimator, the same window). **§4 step 4**
(*measured*): it keeps `dbts_a1`'s Q 7 (worst 0.9899) and refuses `dbts_b1`'s Q 12 (frame 30, the σ_min frame, at
1.0004) and `dbts_c1`'s Q 8 (1.0023). So the full rule sets **Q 7, 11 and 7**. **Against today's Q 8**: `dbts_b1`'s
view is **0.54** of Q 8's bytes, `dbts_a1`'s and `dbts_c1`'s **×1.38 and ×1.31**; the three together 27.1 against
34.1 MB, 0.80 (*derived*). **Two bars, not one**: the rule's bar is 1.03 (§4's derivation, the study's margin), step 4's
keep test is e_N ≤ σ (§4 step 4 as written); Q 8 holds the first on all three (worst 1.02, 0.81, 1.0023) and fails
the second on both 12-bit volumes, which is why it "holds the bar" yet the rule does not reach it. Which test the
keep should use is the owner's choice, not this section's; with 1.03 for both, step 4 would keep Q 8 on `dbts_c1`
and Q 12 on `dbts_b1`, and `dbts_a1` Q 8 (1.0202) would need a second step (*derived* from the rows; a second step
is not in §4). The rows for step 4: `dbts_a1` Q 7 an independent rerun of a review (its Q 6 and Q 8 rows byte-identical
to these), `dbts_b1` Q 12 run with its Q 11 again (byte-identical).

**The half-size level and the crossover** (*derived*; preview-vs-preview §13.2's model, *ℓ* 0.271 on `dbts_b1`,
0.258–0.290 on nine series, [`../decode/README.md`](../decode/README.md) §A, *source*). The level applies on a phone only on `dbts_b1`
(shrink 2.37; 1.06 and 1.20 on the other two), on a desktop also on `dbts_c1` (2.33). At the rule's Q:

* R beats V's decode above *G*_R = 8·*ℓ*·*b* ÷ *d*_V. It does not contain *v*, so the rule's Q leaves it where
  PREVIEW-BY-LINK put it at the faster pack (about 81 Mbit/s on the host, 175 on the round's phone, ratio basis),
  if *d*_V does not change with Q (*theory*: fewer non-zero coefficients at Q 11 can only lower *d*_V, which moves
  *G*_R up; not timed).
* V turns decode-bound above *G*_V = 8·*v*·*b* ÷ *d*_V: 64.6 → **34.8 Mbit/s** on the host at the faster pack
  (*d*_V 57.5 ms). Below it both are wire-bound and R ÷ V ≈ *ℓ*·*w* ÷ (*v*·16): **1.18 → 2.2** on the pinned set
  (*w* 15), and the first picture's ≈ *ℓ*·*b* ÷ *k*_V: **1.24 → 2.2** (*k*_V, frame 0's unit, 468 → 260 KB,
  *measured*).

So on `dbts_b1` the rule's Q widens the band where the view wins, and the half-size level's one cell (a fast link,
PREVIEW-BY-LINK §13.1) is the only place it can still win. On `dbts_a1` and `dbts_c1` the rule's Q makes the view
×1.31–1.38 larger after step 4; the level does not apply on a phone, so the view's competitor there is the exact frame
whole, and the view stays 0.10–0.12 of it.

### S2 · The rule judged at the screen's scale (*theory*, with the cells above *measured*)

**Why the painted ratio falls.** At the anchor the quantizer's error is the fine-band noise it removes plus the
rounding of what it keeps (§2); the painter's bilinear shrink by *s* averages neighbouring samples, which lowers both
the noise and the error in the band the estimator reads. The cells say the error falls faster: in-window e_N ÷ σ
drops 15–53 % on the shrunk cells (`dbts_b1` phone and desktop, `dbts_c1` desktop, `dbts_a1` desktop at 1.65) and
moves −19 to +0.4 % where the shrink is near 1 (`dbts_a1` phone 1.06, `dbts_c1` phone 1.20), more at a lower Q. That fits an error weighted toward
the finest frequencies the shrink discards more of than of white noise (*theory*, not separated by these cells).
**A screen-scale rule cannot be written as an x\* on σ alone**: how far the ratio falls depends on the coded error's
spectrum, known only after an encode; so the PCS would search Q by encoding and measuring at each screen's
placement (*theory*).

**What it costs on zoom.** The client never asks the exact frame on a zoom: the exact frame comes only when the
reader presses *Lossless* (`client/viewer/viewer.js`, the exact series "a frame asked only when the reader asks it",
*source*). So a zoom to 1:1 shows the view at full size for as long as the reader looks, and a Q chosen at the
phone's scale is seen at full size with its full-size error. For `dbts_b1`, a phone rule would accept Q above 11
(0.63 at Q 11 on the phone, 0.69 at Q 12); Q 12 there is x 4.636, the study's own first failing cell at G > 1 (`dbts_b1`
Q 12, §3), and at full size its frame 30 reads 1.0004 (*measured*, S1), so a zoom would show an error at or above the
series' noise there, and further above it at any Q a phone rule picks past 12 (*derived*). The cost is not bytes on the
screen: it is a zoomed picture whose error exceeds the series' noise until *Lossless*.

**One Q for every screen.** The PCS encodes once (§4). The full-size rule's Q holds the bar on both screens as well,
with a margin (worst 0.64–0.89 on the phone, 0.55–0.67 on the desktop at the rule's Q, *measured*): at the rule's Q a
shrink lowers the ratio on every cell here; it is not a law (`dbts_a1` Q 8 on the phone, shrink 1.06, rises 0.4 %). So **the full-size rule is already the one Q that serves every screen and the
zoom**; a screen-scale Q would serve the screen and fail the zoom. It becomes a candidate only if a zoom past the
screen's scale asks the exact frame itself, which is a client change outside this row (*theory*).

### S3 · What the PCS must compute (*source*: the code; *measured* earlier)

* **The estimator.** The product computes no σ: `ingest/from-parser` takes Q from `--optimal-quality` (8 if bare;
  `optimal.rs` passes `--cq-level={q} --min-q={q} --max-q={q}`). The port that equals `quality.sigma` bit for bit is
  `lab/noise-ingest` (§Measured): 0.0022–0.0033 CPU s a megapixel, 6.0–16.7 ms a frame, 12–20 % of the exact path's
  CPU on the three volumes (*measured* 2026-11-21, one cloud core). A series: about 0.4 s (`dbts_a1`), 0.8 s
  (`dbts_b1`), 0.4 s (`dbts_c1`) (*derived*: the per-frame medians × frames).
* **The window.** In-window by the first header window; §Measured P4 found the all-sample σ_min lower on two of three
  (it would move the rule's Q 8 → 2 and 4 → 2), so σ_min waits for the parser's per-frame window. S0 adds: any
  all-sample ratio quoted against the bar overstates the error on these volumes.
* **The rule.** σ_min ÷ 2^(b − 10) for a cut form, then §4 step 3's table lookup: no encode. §4 step 4 adds one encode
  and one decode where the next Q is in the band x < 6.69, which held on all three here (x 5.0, 4.6, 5.1). A
  screen-scale rule (S2) would add an encode, a decode and a placed measure a Q tried, a screen.

### Verdict (this scope)

On the three DBT volumes timed, the noise rule judged **at full size and in-window**, step 4 included, sets **Q 7, 11
and 7** where the demo uses Q 8 (*measured*): `dbts_b1`'s view halves (0.54 of its bytes), the two 12-bit volumes'
grow **×1.38 and ×1.31**, the three together 0.80 of today's bytes (*derived*), and each keeps every frame's error
under the frame's noise by step 4's strict test (e_N ≤ σ), with a wider margin on both screens. Q 8 holds the rule's
bar 1.03 on all three but fails that strict test on both 12-bit volumes (worst 1.0202, 1.0023): the rule's 12-bit cost
is the gap between the two bars, not a conservative x\* step 4 can trim (S1); which bar step 4 keeps against is the
owner's. Judging at the screen's scale would let `dbts_b1` go further but breaks the zoom, which shows the view at full
size until *Lossless*; one Q per series, the full-size rule's, serves every screen. **Proposal, not decision**: the
view's Q from the full-size, in-window rule with step 4, once the parser carries the window; until then Q 8 stays.

**Owed:** the view's decode time at the rule's Q (*d*_V); a reader's look at Q 11 on `dbts_b1` and Q 7 on the 12-bit
pair.

**Raw rows:** [`lab/av1/metrics/rows/screen-scale-2026-12-06/`](../../lab/av1/metrics/rows/screen-scale-2026-12-06/),
one row a frame and a summary a fixture, by `lab/av1/metrics/screen_scale.py`. The script's mutant (each frame
against its neighbour, `dbts_a1` Q 8) reads worst 1.08 in-window and PSNR 39.4 against 49.9: caught by the bar.
To rerun: `ingest/tools.sh`, `OUT=lab/av1/data lab/av1/fetch_data.sh dbts_a1 dbts_b1 dbts_c1`, then
`lab/av1/.venv/bin/python lab/av1/metrics/screen_scale.py ingest/.build lab/av1/data/dbts_b1 OUT --q 8`.
