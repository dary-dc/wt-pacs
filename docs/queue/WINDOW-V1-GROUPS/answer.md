# WINDOW-V1-GROUPS: should the view be coded in groups of one frame?

*Row WINDOW-V1-GROUPS of `docs/queue-2026-11-30.md` (§The WINDOW-V1 rows), 2026-12-02/03. Theory from the repository's
own rows first, then one measurement the brief asks for: the view's bytes at G 1 and G 8 on every grey series the host
can code as a view. Nothing in the product is built or changed. Labels: (S) source quoted, (M) measured (here or in
the row cited), (D) derived from measured numbers, (T) theory, (A) assumed. Code read at `claude/eval-release`
`8233112a7`.*

## 1 · The answer

**For DBT at the view's quality setting (Q 8): yes.** Groups of one cost +0.3 to +1.7 % bytes on the three timed
volumes and @@DBTRANGE@@ on all fifteen (M, §3), decode no slower per frame (M: G 16 costs 6 % more per frame than G 1 on
WebCodecs and 12 % more on dav1d-WASM, `dbts_b1` Q 8, `docs/av1/groups.md` §Groups shard 1), and remove the one
cost groups put on every jump, turn and backward step: the chain from the keyframe (§4).

**Not unconditionally.** (a) **Above Q ~9 on DBT the answer flips**: groups of one cost @@Q10@@ at Q 10, @@Q12@@ at
Q 12 and ×1.6–2.1 at Q 24 (M, §3); so a G 1 view is tied to an optimal-quality point at or below Q 8. (b) **Ultrasound
clips are the opposite case**: @@US@@ (M, §3); there inter frames earn their keep at every Q.

**Recommendation** (for WINDOW-V1-DESIGN, which owns it): code DBT views at G 1 now (an ingest setting, `--lossy 8 1`,
no client change: the client already treats G 1 as the exact series, every frame a keyframe); keep the group path for
clips; remove it only if a measured clip cell shows G 1 costs nothing that matters (§5). The simplification the owner
would get from deleting groups is therefore **conditional on the clips**, not on DBT.

## 2 · Why the quality setting decides it (theory, with the repository's numbers)

An inter frame predicts a slice from the *decoded* previous slice. What it can predict is what the two share.

* **A DBT volume's neighbouring slices share anatomy, not noise.** Slices are ~1 mm apart, reconstructed from one set of
  projections; a fine grain spreads over at most one slice, a blob over several (T, `docs/av1/groups.md` §2.3). The
  slice's fine noise is its own: neighbour correlation of the finest band ρ 0.11–0.13 on systems A and C, 0.31 on B
  (M, groups.md §1 and its `dbts_b1` row).
* **At Q 8 the coder keeps that noise.** Q 8 is the optimal-quality point: by definition the last rung where the view
  still carries the source's noise (e_N/σ ≤ 1, groups.md §1). A reference that carries slice k's noise predicts slice
  k + 1 worse than slice k + 1's own pixels do: the residual's noise is σ²[1 + (1 − κ) − 2ρ√(1 − κ)], which is 2σ²(1 − ρ)
  when the noise is kept (κ = 0), above intra's σ² whenever ρ < ½ (T, groups.md §2.2). So libaom codes those blocks
  intra inside the inter frame, and the keyframe and its followers come out the same size: K/P 1.00–1.02 here (M, §3),
  1.01 in WINDOW-V0-TIMED's bundle read (M).
* **At Q 24 the coder discards it.** The quantizer's step Δ(Q) at 10 bits is 15.3 sample units at Q 8, 19.8 at Q 10,
  24.4 at Q 12, 33.4 at Q 16 and 51.1 at Q 24 (S, libaom 3.15.1 `av1/common/quant_common.c` `ac_qlookup_10_QTX[4Q]` ÷ 8:
  122, 158, 195, 267, 409); against a slice noise σ of ~2.5–5.7 at 10 bits (M, groups.md §2.1, A and C's 12-bit σ ÷ 4
  for the product's depth cut), Q 24 leaves almost no noise coefficient outside the dead zone (κ → 1). What survives is
  shared anatomy, and inter predicts it: K/P 2.56 on `dbts_a1` at Q 24 (M), a group of 8 half the bytes of 8 keyframes.
* **Where it turns.** Between Q 8 and Q 10 on systems A and C, Q 10 to Q 12 on B (M, §3): the same place the noise
  anchor e_N/σ crosses 1 (groups.md §1: G 16's gain is under 2 % at every rung with e_N/σ ≤ 0.98 and at least 14 % at
  every rung ≥ 1.02). The band-by-band form of the inequality is refuted on `dbts_b1` (groups.md, P2: ρ rises to 0.60
  at a coarser band with no gain), so the turn is located by measurement, not predicted by the formula.
* **Ultrasound speckle is the case where the noise is shared.** B-mode speckle is an interference pattern set by the
  tissue and the probe; at 25–32 frames a second, consecutive frames carry nearly the same pattern, moved with the
  tissue (T). Measured: finest-band ρ 0.64 on the breast clip `usb_cine` (M, groups.md, `usb_cine` row), above ½, so
  inter wins even while the speckle is kept, and at every Q.

## 3 · The sizes, every grey series the host codes as a view

Product ingest (`lab/av1/tools/ingest_coded.py --lossy Q G`, libaom 3.15.1 at `ingest/coded-frames/ingest.py`'s
`lossy_args`: cpu-used 6, lag 0, no alt-ref, q pinned), each frame decoded back by the ingest; bytes are the payloads'
sum (the bundle adds its index). Rows: `sizes.jsonl`, by `../../../` nothing else; table by `table.py`. G 1 ÷ G 8
(above 1: groups of one cost more), and K/P, G 8's median keyframe ÷ its median inter frame.

@@TABLE@@

Checks against the brief's known figures (measured 2026-12-02 on `scripts/demo-series.sh` bundles): @@CHECK@@.

## 4 · What leaves the design at G 1, and what the timed cells become

**What leaves** (code read; ~110 lines mention groups across eight client files, a grep count, not a diff):

* the downloader's `wholeGroups` (a want widened back to its keyframe), `decoderFor`'s chain branch and `holdsAGroup`
  (a mid-group frame only to the decoder that took its predecessor), `orphaned` (a frame failed by name when its
  predecessor will not decode), `groupLength`/`frameCount` in `connect`;
* the controller's `nearestGroups` and the **two-group floor** (`Math.max(2, ⌊W ÷ g⌋)`, and the store's budget raised
  to 2g), so W is the memory window alone: 15 frames for `dbts_b1`'s view instead of 16;
* the decoders' group state: `av1.js`'s group layouts, `av1-webcodecs.js`'s decoder kept per group and flushed at its
  end, `av1-dav1d.js`'s and `av1-payload.js`'s "only right after its predecessor";
* in window v0 (ask-model.md §12.1): **rule 1 entirely** (a group kept or decoded whole, the keyframe's choice) and the
  group half of **rule 2** (the keep part's run is one frame; the run structure stays), and the kept group read back
  from its keyframe.

All of it stays while any series keeps G > 1: the metadata carries G per series and the client serves both. So DBT at
G 1 removes the *cost* now; removing the *code* needs the clips at G 1 too.

**The timed cells** (`dbts_b1`'s view, ask-model.md §12.14 and the rows it cites; b̄ @@BBAR@@ MB a frame at G 1, M):

| cell | at G 8 (measured or its cause) | at G 1, predicted | label |
| --- | --- | --- | --- |
| first picture, opened at frame 0 | one keyframe | the same frame, +1 % bytes: a tie | D |
| first picture, opened at frame c mid-series | frames c − c mod 8 … c: up to 8 frames' bytes and 8 chained decodes | one frame, one decode | T |
| the decode part's fill (W) | two groups: two decoders of three busy, 8 decodes in a chain each | 15 frames on three decoders, 5 decodes each: up to ×0.63 where the decode binds and the decoders do not share cores (a phone: ~1.06 → ~0.67 s at 133 ms a frame) | D, an upper bound |
| the whole fill | 50 frames, 7 groups on 3 decoders (18 + 16 + 16) | 17 a decoder; +1.2 % bytes; per frame decode −6 % (WebCodecs), −11 % (dav1d) | D from M |
| J3, a jump to 20 (k 4 of its group) | RTT + 5 frames + 5 decodes in a chain: 1 060 ms LTE, 3 558 ms LOSS, 1 153 ms CLEAN | RTT + 1 frame + 1 decode: saves 4 frames' wire (1.9 MB: 0.7 s at 22 Mbit/s, 2.5 s at 6) and 4 decodes (~0.4 s cloud, ~0.5 s phone) | D |
| J1, a jump to 49 (k 1) | 2 frames, 2 decodes | 1 and 1: −0.17 s at 22 Mbit/s, −1 decode | D |
| window v0's J1 cost (the keep run handed to the transport) | one group: +1.46 s LTE, +5.5 s LOSS (M) | one frame: ~+0.2 s LTE, ~+0.6 s at 6 Mbit/s; WINDOW-V1-COMMIT's lever (3) for free | D |
| scroll back, LTE (waits at 31, 23, 15, 7, 0.40 s each) | a backward entry lands on a group's last frame, which decodes only after the whole group crossed (WINDOW-REFETCH-DIAGNOSIS §3) | each step needs its own frame only: the four bunched waits spread into per-frame ones; the link's deficit stays (the same bytes at the same rate), the longest wait falls to about one frame's crossing (~0.35–0.6 s at 6–11 Mbit/s, below 0.1 s where the window leads) | T |
| a turn after a long forward leg (past the 256 MiB window), phone | up to 8 decodes in a chain from the cache: ~1.1 s (ask-model.md §12.4) | one decode a step, ~133 ms, inside a 300 ms pace | D |
| a revisit read from the cache (J2) | the frame's group from its keyframe | the frame alone | T |
| the two-frame rock, cine | unchanged (the cache; in-order decode) | unchanged, per-frame decode no slower | T |

**What a phone pays** (D, from VIEW-FILL-PHONE-DIAGNOSIS's 133–135 ms a view frame, one premium phone): a turn or a
backward step costs one decode instead of up to eight; the decode part's fill gains the third decoder. **What is
lost**: +0.3–1.7 % of the bytes on these DBT volumes at Q 8 (a series held: +0.28 MB of `dbts_b1`'s 23 MB), the
inter coding a higher Q or a clip would use (§3), and nothing else measured.

## 5 · What would refute it

* A DBT volume at Q 8 where G 1 costs more than ~5 % (the fifteen here say @@DBTRANGE@@), or an optimal-quality point
  moved above Q 9 (the turn): then G 8 earns its bytes again.
* A phone where an intra frame decodes slower than an inter one at Q 8 (cloud: the opposite, M).
* The timed cells above, run interleaved at G 1 against G 8 (`demo-series.sh` already makes `-q8-g1`): J3 not earlier
  beyond tolerance, or the decode part's fill not faster on a decode-bound host.
* For the clips: a lossless-sourced breast ultrasound cine (none exists among the fixtures) whose G 1 cost is small;
  the sound liver and prostate clips here say it is not.

## 6 · Fixtures and limits

Fifteen DBT volumes of three systems (`dbts_a1`…`c5`, whole, A and C through the product's 10-bit depth cut; the
largest `dbts_b1`, 107 MB exact), the ladder Q 6–24 on the three timed ones and Q 8 alone on the twelve others;
ultrasound: three sound liver B-mode cines (`uscine_crc1`–`3`, 21–28 frames, 552 × 421), two sound prostate sweeps
(`ustrus_1`, `2`, 280 frames, a 3-D sweep, not a cine), and one lossy-sourced breast cine (`usb_cine`, its first 64
frames, luma; it supports no verdict alone). The colour clips cannot be coded as a view (the ingest refuses colour:
"optimal quality is grey only"). One 4-core cloud host, libaom 3.15.1 at the product's flags; bytes only: no decode,
no phone and no browser timed here; the decode numbers are the groups study's (cloud, one volume) and
VIEW-FILL-PHONE-DIAGNOSIS's (one phone). The cells in §4 are predictions.

## 7 · In plain words, for the owner

@@PLAIN@@
