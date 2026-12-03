# WINDOW-V1-GROUPS: should the view be coded in groups of one frame?

*Row WINDOW-V1-GROUPS of `docs/queue-2026-11-30.md` (§The WINDOW-V1 rows), 2026-12-02/03. Theory from the repository's
own rows first, then the measurement the brief asks for: the view's bytes at G 1 and G 8 on every grey series this host
can code as a view. Nothing in the product is built or changed. Labels: (S) source quoted, (M) measured (here or in the
row cited), (D) derived from measured numbers, (T) theory, (A) assumed. Code read at `claude/eval-release` `8233112a7`.*

## 1 · The answer

**For DBT at the view's quality setting (Q 8): yes, with one system to watch.** Groups of one cost **×1.012 median,
×0.999–1.068, ×1.026 pooled** over all fifteen volumes of the three systems (M, §3), decode no slower per frame (M: at
Q 8 on `dbts_b1`, G 16 costs 6 % more per frame than G 1 on WebCodecs and 12 % more on dav1d-WASM,
`docs/av1/groups.md` §Groups shard 1), and remove the one cost groups put on every jump, turn and backward step: the
chain of decodes from the keyframe (§4). The exception is system B's two volumes at ×1.06–1.07 (`dbts_b2`, `b3`).

**The answer depends on the quality setting.** On DBT G 1 costs ×0.99–1.02 at Q 6–8, ×1.03–1.08 at Q 10, ×1.07–1.29
at Q 12, ×1.21–1.59 at Q 16 and ×1.58–2.09 at Q 24 (M, the three timed volumes). It turns **between Q 8 and Q 10 on
systems A and C, between Q 10 and Q 12 on B** (§2).

**Ultrasound clips are the opposite case**: G 1 costs **×1.96–2.10 at Q 8** on three sound B-mode liver cines and
×1.27 on two prostate sweeps, rising to ×2.6–2.9 and ×1.45 at Q 24 (M, §3); the lossy-sourced breast cine `usb_cine`
read ×3.6 at G 16 in the groups study (M, groups.md, no verdict alone). There inter frames earn their keep at every Q.

**Recommendation** (for WINDOW-V1-DESIGN, which owns it): code DBT views at G 1 (`--lossy 8 1` in the ingest; the
client already serves G 1 as it serves the exact series, every frame a keyframe), and keep the group path for clips.
**The code the owner would like to delete stays as long as clips are coded in groups**; removing it would make a clip
about twice its bytes. The bytes of a clip are small in absolute terms (0.3 → 0.6–0.8 MB for these 21–28-frame cines),
so a clip cell on a phone (§5) decides whether the simplification is worth that.

## 2 · Why the quality setting decides it

An inter frame predicts a slice from the *decoded* previous slice; it can predict only what the two share.

* **At Q 8 the coder keeps each slice's own noise.** Q 8 is the optimal-quality point, by its definition the last rung
  where the view still carries the source's noise (groups.md §1). The quantizer's step at 10 bits is 15.3 sample units
  (S: libaom 3.15.1 `av1/common/quant_common.c`, `ac_qlookup_10_QTX[32]` = 122, ÷ 8), against a noise proxy σ of
  2.6–5.6 here (M, `noise.jsonl`: Immerkær's estimator on the middle slice, A and C through the product's 10-bit cut),
  and DBT noise is spatially correlated, so its coarser part survives (T, groups.md §2.1). A reference carrying slice
  k's noise predicts slice k + 1 with residual noise σ²[1 + (1 − κ) − 2ρ√(1 − κ)], κ the share of noise removed: with
  the noise kept that is 2σ²(1 − ρ), more than coding the slice from itself (σ²) unless ρ > ½ (T, groups.md §2.2). DBT
  slices ~1 mm apart share anatomy, not noise: neighbour ρ of the 3 × 3 Laplacian −0.01 to 0.08 on A and C, 0.12 to 0.24
  on B (M, `noise.jsonl`). So libaom codes those blocks intra inside the inter frame: keyframe ÷ inter frame 1.00–1.08
  at Q 8 on all fifteen (M).
* **At Q 24 it discards that noise.** The step is 51.1 units (S, entry 96 = 409, ÷ 8), 9–20 σ: the noise is gone from
  reference and slice alike, what remains is anatomy that neighbours share, and inter predicts it: keyframe ÷ inter
  frame 1.8–2.6 (M), a group of eight half the bytes of eight keyframes.
* **Where it turns** is where the noise starts to go: steps of 19.8 (Q 10) and 24.4 (Q 12) units (S, entries 158 and
  195). It matches the groups study's anchor: G 16 gained under 2 % at every rung with e_N/σ ≤ 0.98 and at least 14 % at
  every rung ≥ 1.02 (M, groups.md §1). B, the 10-bit system with more shared fine noise, turns later in Q but gains a
  little even at Q 8.
* **σ alone does not sort the volumes; ρ does, partly.** `dbts_b3` (σ 5.6) gains ×1.068 and `dbts_b1` (σ 5.3) ×1.012;
  across the fifteen the gain's rank follows ρ's (Spearman 0.78, M on fifteen points). A prediction written before the
  last six volumes were read, from ρ alone (b4, b5 in ×1.005–1.04; C at most ×1.03), held: ×1.017, ×1.027; ×0.999–1.016.
  The band-by-band form of §2.2's inequality was refuted on `dbts_b1` (groups.md, P2), so ρ is a ranking, not a formula.
* **Ultrasound speckle is noise that neighbours share.** B-mode speckle is an interference pattern set by the tissue
  and the probe; at 25–32 frames a second consecutive frames carry nearly the same pattern (T). Measured: finest-band ρ
  0.64 on `usb_cine` (M, groups.md), above ½, so inter wins while the speckle is kept, at every Q. A 3-D prostate sweep
  moves the plane between frames, so it shares less (×1.27).

## 3 · The sizes

Product ingest (`lab/av1/tools/ingest_coded.py --lossy Q G` on `claude/eval-release`, libaom 3.15.1 at
`ingest/coded-frames/ingest.py`'s `lossy_args`: cpu-used 6, lag 0, no alt-ref, q pinned; every frame decoded back by
the ingest); bytes are the payloads' sum (a bundle adds its index). Rows `sizes.jsonl` by `sizes.sh`, table `table.py`
(`table.txt`). G 1 ÷ G 8, above 1 when groups of one cost more; K/P is G 8's median keyframe ÷ median inter frame.

| series | frames | Q 6 | Q 8 | Q 10 | Q 12 | Q 16 | Q 24 |
| --- | --: | --: | --: | --: | --: | --: | --: |
| `dbts_a1` (A) | 56 | ×0.990 | ×1.003 (4.66 MB) | ×1.077 | ×1.288 | ×1.590 | ×2.055 |
| `dbts_b1` (B) | 50 | ×1.013 | ×1.012 (23.48 MB) | ×1.030 | ×1.066 | ×1.211 | ×1.579 |
| `dbts_c1` (C) | 69 | ×1.001 | ×1.017 (6.35 MB) | ×1.060 | ×1.148 | ×1.471 | ×2.093 |
| `dbts_a2`–`a5` | 43–87 | | ×1.011, 1.010, 1.000, 1.025 | | | | |
| `dbts_b2`–`b5` | 63–84 | | **×1.060, 1.068**, 1.017, 1.027 | | | | |
| `dbts_c2`–`c5` | 56–73 | | ×1.008, 0.999, 1.016, 1.005 | | | | |
| `uscine_crc1`–`3` (liver B-mode, sound) | 21–28 | | **×2.07, 2.10, 1.96** | | ×2.26, 2.31, 2.13 | | ×2.75, 2.90, 2.60 |
| `ustrus_1`, `2` (prostate sweep, sound) | 280 | | ×1.275, 1.271 | | ×1.332, 1.317 | | ×1.452, 1.453 |

Check against the brief's known figures (bundle sizes of `scripts/demo-series.sh`): Q 8 ×1.003, ×1.012, ×1.017 and
Q 24 ×2.05, ×1.58, ×2.09 — reproduced to the third decimal (×1.003, 1.012, 1.017; ×2.055, 1.579, 2.093).

## 4 · What leaves the design at G 1, and what the timed cells become

**What leaves** (code read; ~110 lines mention groups across eight client files, a grep count, not a diff):

* the downloader's `wholeGroups` (a want widened back to its keyframe), `decoderFor`'s chain branch and `holdsAGroup`
  (a frame inside a group only to the decoder that took its predecessor), `orphaned` (a frame failed by name when its
  predecessor cannot decode), `groupLength` and `frameCount` in `connect`;
* the controller's `nearestGroups` and the **two-group floor** (`Math.max(2, ⌊W ÷ g⌋)`, the store's budget raised to
  2g): W becomes the memory window alone, 15 frames of `dbts_b1`'s view instead of 16;
* the decoders' group state: `av1.js`'s group layouts, `av1-webcodecs.js`'s decoder kept for a group and flushed at
  its end, `av1-dav1d.js`'s and `av1-payload.js`'s "only right after its predecessor";
* in window v0 (`ask-model.md` §12.1): **rule 1 whole** (a group kept or decoded whole, the keyframe's choice) and the
  group half of **rule 2** (the keep part's run is one frame; runs stay), and a kept group read back from its keyframe.

All of it stays while any series keeps G > 1: G is per series in the metadata and the client serves both. DBT at G 1
removes the *cost* now; removing the *code* needs clips at G 1 too.

**The timed cells** (`dbts_b1`'s view, `ask-model.md` §12.14 and the rows it cites; b̄ 0.470 MB a frame at G 1, M):

| cell | at G 8 | at G 1, predicted | label |
| --- | --- | --- | --- |
| first picture, opened at frame 0 | one keyframe | the same, +1.2 % bytes: a tie | D |
| first picture, opened mid-group at k | k + 1 frames' bytes, k + 1 decodes in a chain | one frame, one decode | T |
| the decode part's fill (W) | two groups: two of three decoders busy, 8 decodes in a chain each | 15 frames over three decoders, 5 each: up to ×0.63 where the decode binds and decoders do not share cores (a phone at 133 ms a frame: ~1.06 → ~0.67 s) | D, an upper bound |
| the whole fill | 7 groups over 3 decoders (18, 16, 16 frames) | 17 a decoder; +1.2 % bytes; −6 % (WebCodecs) to −11 % (dav1d) decode a frame | D from M |
| J3, a jump to 20 (k 4) | 5 frames, 5 chained decodes: 1 060 ms LTE, 3 558 ms LOSS, 1 153 ms CLEAN (M) | 1 frame, 1 decode: −1.9 MB of wire (0.7 s at 22 Mbit/s, 2.5 s at 6) and −4 decodes (~0.4 s cloud, ~0.5 s phone) | D |
| J1, a jump to 49 (k 1) | 2 frames, 2 decodes | −0.47 MB (0.17 s at 22 Mbit/s), −1 decode | D |
| window v0's J1 cost (the keep run already handed to the transport) | one group: +1.46 s LTE, +5.5 s LOSS (M) | one frame: ~+0.2 s LTE, ~+0.6 s at 6 Mbit/s; WINDOW-V1-COMMIT's lever 3 for free | D |
| scroll back on LTE (waits at 31, 23, 15, 7, 0.40 s each) | a backward entry lands on a group's last frame, decodable only once the whole group has crossed (WINDOW-REFETCH-DIAGNOSIS §3) | each step needs its own frame only: four bunched waits spread into per-frame ones; the link's deficit stays (the same bytes, the same rate); the longest wait falls to about one frame's crossing, 0.35–0.6 s at 6–11 Mbit/s, none where the window leads | T |
| a turn after a long forward leg, past the 256 MiB window, phone | up to 8 decodes in a chain from the cache, ~1.1 s (`ask-model.md` §12.4) | one decode a step, ~133 ms, inside a 300 ms pace | D |
| a revisit read from the cache (J2) | the group from its keyframe | the frame alone | T |
| the rock, cine | unchanged (the cache; in-order decode) | unchanged, decode a frame no slower | T |

**What a phone gains** (D, from VIEW-FILL-PHONE-DIAGNOSIS's 133–135 ms a view frame, one phone): one decode for a jump,
turn or backward step instead of up to eight; the decode part's fill uses the third decoder. **What is lost**: on DBT
at Q 8, +1.2 % of `dbts_b1`'s bytes (+0.28 MB of 23 MB; up to +6.8 % on `dbts_b3`); the inter coding a higher Q would
use; on clips, about half their bytes.

## 5 · What would refute it

* A phone where a keyframe decodes slower than an inter frame at Q 8 (cloud: the opposite, M), or a DBT system whose
  volumes cost more than ~5 % at G 1 as a rule (two of fifteen here, both system B).
* An optimal-quality point moved above Q 8 (the turn is at Q 8–10 for A and C).
* The cells of §4 run interleaved, `-q8-g1` against `-q8-g8` (`demo-series.sh` already makes both): J3 not earlier
  beyond tolerance, or the decode part's fill not faster on a decode-bound host.
* For clips: a lossless breast ultrasound cine (none among the fixtures) where G 1 costs little; the sound liver cines
  say it will not.

## 6 · Fixtures and limits

Fifteen DBT volumes, five from each of three systems (`dbts_a1`…`c5`, whole; A and C through the product's 10-bit
depth cut; the largest exact `dbts_b1`, 107 MB): Q 6–24 on the three timed ones, Q 8 on the other twelve. Ultrasound:
three sound liver B-mode cines (`uscine_crc1`–`3`, 21–28 frames, 552 × 421, 8-bit) and two sound prostate sweeps
(`ustrus_1`, `2`, 280 frames, 452 × 452, a 3-D sweep, not a cine); no breast cine was coded here (the lossy-sourced
`usb_cine`'s archive download was cut by a container restart; the groups study's figure is cited instead). Colour clips
cannot be a view ("optimal quality is grey only", the ingest). One 4-core cloud host, libaom 3.15.1 at the product's
flags; bytes only: no decode, phone or browser timed here; decode figures are the groups study's (cloud, one volume)
and VIEW-FILL-PHONE-DIAGNOSIS's (one phone). The noise proxy is one slice pair a volume and a crude tissue mask, not
the quality study's σ. §4's cells are predictions.

## 7 · In plain words, for the owner

The view codes slices in groups of eight: the first slice of a group stands alone, and each of the next seven is coded
as "what changed since the slice before". That saves bytes only if neighbouring slices look alike. At the quality the
view uses, they do not, as far as the coder can tell: each slice keeps its own fine grain of noise, and the grain of the
slice before is a bad guide to the next one's. So the "changes" cost as much as the whole slice, and groups save about
1 % (one system twice saved about 6 %). The price of groups is paid every time you jump, turn back or scroll backward:
to show slice 7 of a group, slices 0 to 6 must arrive and be decoded first, one after another, which is about a second
on the phone. Coded one slice at a time, every slice comes and decodes alone, for about 1 % more data. At a coarser
quality (Q 24) the noise is gone, neighbours do look alike, and groups halve the bytes; and in ultrasound clips the
speckle pattern really does carry over from frame to frame, so groups halve their bytes at any quality. So: DBT views
in groups of one, clips kept in groups; the code that handles groups can only go if clips are given up too, at about
double their (small) size.
