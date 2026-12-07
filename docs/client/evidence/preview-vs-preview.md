# Preview against preview: the resolution preview and the AV1 view on the same screen

*Pre-registered 2026-12-02 by PREVIEW-PROTOCOL (`claude/work-ledger:docs/queue-2026-11-30.md`), a session that will
build and run none of it; PREVIEW-RUN runs it, after FIT-SWITCH's PR merges. Nothing here is measured by this session.
Every number is **source** (quoted from the file named), **measured** (by the row named, not here), **derived**
(arithmetic on those), **theory**, or **assumed**. A departure the host forces is an amendment in §10, dated, before
any counted row, never after. Why a file of its own: the fill model's protocol
(`claude/delivery:docs/client/evidence/delivery-comparison.md`) tests a model on an unmerged branch; this one compares
two previews on the product's `?delivery=` setting ([`../../../client/README.md`](../../../client/README.md) §Deliveries,
FIT-SWITCH).*

**The question (the owner's "classic preview vs preview", 2026-11-30).** On a phone screen and a desktop screen, which
first picture is better for a reader: **R**, the resolution preview (an HTJ2K level of the exact frame's own
codestream, the smallest level at least the screen's size, never stretched), or **V**, the AV1 view? Each is compared
with **the whole exact frame scaled to the same screen by the painter**. And, beside it, is the rule that decides
where R is used (Amendments 3 and 4: where the frame is about two times the screen or more) the right rule, against its
alternatives?

---

## 1 · Plain words first

A DBT slice of `dbts_b1` is 2560 × 3328 samples; a phone held upright shows about 1080 × 2100. The painter shrinks the
slice by 2.37 to fit, so most of the samples sent are never shown. R sends first only what the screen can show: the
codestream's level 1, a quarter of the samples in about 27 % of the bytes, exact at that size, then the rest; V sends
a lossy video of the whole slice in about 22 % of the bytes. Both are previews: neither is the frame the reader will
end on. The run measures which arrives first, which looks closer to what the painter would show from the exact frame,
and what each costs to end exact. Two traps it is built to avoid: the painter's own shrink skips samples (bilinear,
no mipmaps), so "closer to what the painter shows" partly measures the painter, and a quarter-resolution picture can
look *worse* than a lossy full one against an aliased reference; the run therefore scores every picture under two
placements (§4).

## 2 · Arms, fixtures, screens

| arm | `?delivery=` | first picture | ends on |
| --- | --- | --- | --- |
| **V** | `view` (default) | the AV1 view, Q 8 G 8 (depth cut on `dbts_a1`, `dbts_c1`) | view frames; an exact frame on request |
| **V′** | `view` again | the A/A arm: the run's own noise | as V |
| **E** | `exact` | the exact frame, whole | exact frames |
| **R** | `level` | level *L* of the exact frame where it applies, else E by name | exact frames, digest-checked |
| **S** | none (theory, §6) | a lower level stretched to the screen | not built (Amendment 3) |

**Screens.** Phone: a 1080 × 2100 canvas at DPR 1 (as FIT-SWITCH, *assumed* from a 1080 × 2400 screen less the
browser's bars). Desktop: a 1920 × 1080 canvas at DPR 1 (*assumed*: the viewport alone, browser chrome ignored).

**Fixtures** (`docs/FIXTURES.md`, *source*) and where the rule applies. Shrink = max(frame width ÷ canvas width,
height ÷ height) (*derived*); R applies where shrink ≥ 2^*L*, *L* = 1 being the only level FIT-SWITCH builds:

| fixture | frames, matrix, bits | phone shrink → R? | desktop shrink → R? |
| --- | --- | --- | --- |
| `dbts_a1` | 56 × 1142 × 1785, 12 | 1.06 → E | 1.65 → E |
| `dbts_b1` | 50 × 2560 × 3328, 10 | 2.37 → **level 1** | 3.08 → **level 1** |
| `dbts_c1` | 69 × 976 × 2513, 12 | 1.20 → E | 2.33 → **level 1** |
| `usb_cine` | 64 × 512 × 512, 8, lossy-sourced | 0.47 → E | 0.47 → E |

So R differs from E on **three cells only**: `dbts_b1` on both screens and `dbts_c1` on the desktop; one volume has
frames about two times a phone screen. `usb_cine` is the control: smaller than either screen, R never applies, and
the painter enlarges every arm alike; the noise rule gives no reading on lossy-sourced input
([`../../av1/noise-point.md`](../../av1/noise-point.md) §Verdict: "It gives no Q at all on lossy-sourced input"), so
its quality is PSNR and SSIM only. Its view is coded by PREVIEW-RUN at Q 8 G 8 like the volumes, not at a rule's Q.
`non-cine-series` §7's queued cell (one `ffdm_d` mammogram, 3328 × 4096, level 1 on a phone, V as reference) is the
starting point of this design; it is not a cell here (no mammogram is in the demo's scope) and stays queued there.

## 3 · Timed cells

**Rig.** FIT-SWITCH's `lab/resolution-preview/time.mjs` extended, nothing else: a fresh browser context a load,
headless Chromium (version printed), one 4-core container without a GPU (SwiftShader), the series server and
`lab/scripts/link_impair.py` on both planes (the page's TCP, every series' UDP), its guard
`link_impair_check.sh` before each cell. Printed per run: commits, server flags, the relay's arguments and seed,
coded files' sizes and XXH3, the browser's switches.

**Links** (`claude/delivery:lab/delivery/plan.mjs`'s forms, *source*, which PREVIEW-RUN carries into `time.mjs`:
`plan.mjs` is not on `claude/fit-switch`; none is a radio):

| link | form | in this run |
| --- | --- | --- |
| CLEAN | 1 ms one way, 90 Mbit/s, 300 pkts | as FIT-SWITCH |
| LTE | 19 ms, 50 Mbit/s, 3 300 pkts, iid 0.1 % | as FIT-SWITCH (no blackouts) |
| LOSS | 20 ms, 20 Mbit/s, 200 pkts, Gilbert–Elliott 1 % | the lossy link, whole windows (not `plan.mjs`'s 8-frame prefix), on the three R cells and `usb_cine` only |

**Cells.** Phone: the four fixtures; desktop: `dbts_b1` and `dbts_c1` only (on `dbts_a1` and `usb_cine` R is E on both
screens and the screen changes only the paint, so the desktop adds no comparison there). The six (fixture, screen)
pairs on CLEAN and LTE; on LOSS the three R cells and `usb_cine` only (§11 Fix, N1: the `dbts_a1` and `dbts_c1` phone
cells test only R = E there, which CLEAN and LTE already test, and their exact fills would reach the cap): **16 cells**. **Order**: a Williams
square over V, V′, E, R (`lab/order.mjs`, *n* = 4, a period of 4 rounds), **8 rounds** a cell, the cells' order
rotated each round. Each row carries round, arm and predecessor. A load is capped at 90 s, kept with `capped: true`.

**Clocks**, all from navigation, so the extra metadata round trip `level` and `exact` take before the dial is counted
against them as a reader would pay it (round 2's finding that the page's own clock starts late does not touch a
paired ratio on one clock; both clocks recorded, as FIT-SWITCH's rows do):

* **first**: the first frame painted;
* **viewable**: every frame of **one pinned set**, frames 0 … *w* − 1, painted at least once, in any form (view, level
  or whole), with *w* = `memoryWindow` of the **exact** series' metadata (`client/view/controller.js`; 256 MiB ÷ (width
  × height × bytes a sample), capped at the series), the same *w* on every arm of a fixture and printed per load:
  `dbts_a1` 56 (all), `dbts_b1` 15, `dbts_c1` 54, `usb_cine` 64 (all) (*derived*). Each arm's own window differs (V's
  depth-cut view on `dbts_c1` holds all 69, V's store keeps at least two groups), so FIT-SWITCH's fill, "each
  delivery's own", is not this clock. *New*: R's FIT-SWITCH fill ended on the wholes, not on the previews. **A V load
  ends at *viewable***: V has no exact clock;
* **exact**: every frame of the pinned set whole and digest-checked (E, R); V records none;
* **bytes**: received on each session, and dial → last byte.

Per load also: decoder routes, errors, CPU per core at 1 s (the relay's core over 95 % for 3 s or more marks the load
`saturated`, counted apart and reported, never dropped silently).

**Before any counted row** (calibration, not counted, its output pushed first): each series' bytes and, for V, the
bytes up to the end of frame 0's group's keyframe (*k*_V) and the view's bytes for the pinned set's groups; for R, the
level-1 prefixes' share *ℓ* on `dbts_b1` and `dbts_c1`; one E load a cell to read the start cost *C* (navigation → the
first frame asked, less E's metadata round trip, so that *C* is V's) and the goodput *G* (dial → last byte), and one V
load a cell for the view's own goodput *G*′;
`predict.mjs` writes the §5 predictions from §5's timing model with them and is not changed after.

**Budget** (*derived*, rough: FIT-SWITCH's medians, 5 s a load for the context and the guard *assumed*, LOSS goodput
~5 Mbit/s *theory*): CLEAN ~25 min, LTE ~1 h (the `dbts_a1` and `dbts_c1` exact fills, 37–43 s a load), LOSS ~1 h 10
min (the `dbts_b1` exact fills, ~50 s; `dbts_c1` desktop's may cap): **about 2 h 30 min to 3 h**. All six LOSS pairs would
add ~1 h of capped loads (§11 Fix, N1).

## 4 · Quality, offline

`lab/resolution-preview/quality.py` extended. Deterministic, so not interleaved; every frame of every fixture, both
screens.

**Pictures.** R: `ll.py`'s clamped 5/3 low band at level 1, which `client/decode/level.test.mjs` shows the product's
decoder equals (FIT-SWITCH, *measured*). V: the view decoded in software (dav1d) at its own depth; a phone's hardware
returns 8-bit RGBA (`phone-decode-route.md` §3, *measured*), which this does not model. W: the exact frame.
S (`dbts_b1` desktop only, lab only): level 2 (640 × 832) placed up to the screen.

**Two placements**, each applied alike to the arm and to W:

* **P**, the painter as built: bilinear at pixel centres, `gl.LINEAR`, no mipmaps (`client/paint/paint-worker.js`
  `upload`, its `picture` texture; `quality.py`'s `placed`). The brief's reference: what the reader sees.
* **M**, an area-averaged placement: what a painter with mipmaps or an area filter would show. It separates the arm
  from the painter's own aliasing (FIT-SWITCH: e_N ÷ σ 2.67 "partly … the reference's own aliasing … not separated").

**Measures**, per frame, as min, median, max: PSNR over all samples and in-window (the quality study's window,
`lab/av1/metrics/`: `dbts_b1` Q 8 reads 52.05 dB all-sample against 47.43 in-window at full size, *source*
`docs/av1/README.md`), SSIM and MS-SSIM, and the noise rule's e_N ÷ σ (its bar 1.03,
[`../../av1/noise-point.md`](../../av1/noise-point.md) §Verdict). Also each arm against W at full size where the
arm is full size (V), for §5 Q3.

## 5 · Predictions, before the run

*Retrodiction* marks a number the run must reproduce because it already measured it (a check of the rig, not a test).

**Quality.**

* **Q1** (retrodiction, FIT-SWITCH *measured*): R against W under P: `dbts_b1` phone PSNR 46.1 [45.8–46.5] dB, SSIM
  0.990, e_N ÷ σ 2.67 [2.33–2.84]; desktop `dbts_b1` 46.1, 0.991, 2.35; `dbts_c1` 46.4, 0.994, 1.68. Exactly, or the
  script changed.
* **Q2** (theory): V against W under P is **higher** than R's by ≥ 4 dB on `dbts_b1`, both screens. Why: bilinear
  placement weights four samples, which averages an uncorrelated coding error to about 4/9 of its variance (+3.5 dB,
  an **upper bound**: AV1's error is spatially correlated, so the gain is smaller; the margin holds without it,
  52.05 − 46.1 ≈ 6 dB, though from two scripts, so the run reads both arms in `quality.py` only),
  so V under P sits at or above the quality study's full-size Q 8 reading (52.05 dB all-sample), while R's difference from P is the noise and detail P keeps by
  aliasing and the low band removed. Refuted if V − R < 4 dB on either screen.
* **Q3** (theory): V's e_N ÷ σ under P is within ±15 % of its own full-size value (placement scales a white error
  and a white noise alike); R's stays above 1.03 under P (Q1).
* **Q4** (theory): under M, R's PSNR rises by ≥ 3 dB over its P value and its e_N ÷ σ falls, on every R cell; V's moves
  by less than R's. If so, most of R's Q1 gap is the painter's, not the preview's (the painter then also aliases the
  exact frame itself: §8).
* **Q5** (theory): on `usb_cine` (enlarged, never R) V against W is its full-size PSNR within 1 dB under either
  placement (enlargement interpolates, it averages little); E is W.

**The timing model** (§11 Fix, B1; *theory*, the one `predict.mjs` freezes). Per arm, a clock is

```
time = C + RTT_meta + max(8 · bytes ÷ G,  frames · d)        RTT_meta = one round trip for level and exact, 0 for view
```

with *G* the cell's calibrated goodput (the V arm's from its own calibration load, E's for E and R: FIT-SWITCH's LTE
rows give the view ≥ ~21 Mbit/s where the exact fills got 12–17, *derived*), *d* the effective decode a frame (one
decoder's time ÷ two decoders: *d*_V 103.6 ms, *d*_E 23.1 ms on `dbts_b1`, *measured* K2; *d*_L = *d*_E ÷ 4 = 5.8 ms,
*theory*). Per clock:

* **first**, one frame on one decoder, so *D* = 2*d* (*D*_V 207 ms, *D*_L 11.6 ms; *theory*: no lone-frame latency is
  measured on this host), and on a fresh session the wire term is at least the slow start's,
  RTT · log2(1 + bytes ÷ 12 000 B) (quinn's initial window): V's bytes *k*_V, R's *ℓ*·*b*, E's *b*;
* **viewable**, the pinned set's *w* frames: V's bytes are its groups' (⌈*w* ÷ 8⌉ · 8 view frames: 16 on `dbts_b1`),
  R's the *w* prefixes, E's the *w* wholes; frames = *w*, *d* the arm's;
* **exact**, R and E: bytes *w*·*b*; R's frames cost *d*_L + *d*_E, E's *d*_E.

Hence the two lines on `dbts_b1` (*derived*, `link-profiles.md` §5 on `claude/link-profiles-map`, *b* 2.148 MB, *v*
0.2161, *ℓ* 0.271): **V turns decode-bound above *G*_V = 8·*v*·*b* ÷ *d*_V = 36 Mbit/s; R beats V's decode above *G*_R
= 8·*ℓ*·*b* ÷ *d*_V = 45 Mbit/s.** Below 36 both are wire-bound and R ÷ V ≈ *ℓ*·*w* ÷ (*v*·16) = 1.18; between 36
and 45 V is decode-bound and R wire-bound, R ÷ V from 1.18 down to 1; above 45 R is the faster. The links' *forms* do
not place a cell: LTE offers 50 Mbit/s, above both lines, but FIT-SWITCH's rows read 12–21 Mbit/s of goodput,
below both (*derived*); each cell is placed by its calibrated *G*.

*A check on FIT-SWITCH's medians* (*derived*, the model with one unknown): its CLEAN `dbts_b1` first-picture gap,
V − R = 469 − 279 = 190 ms, fits *k*_V ≈ 0.54 MB; with it the LTE gap reads 130 ms (wire-bound at 12 Mbit/s) or
150 ms (slow-start-bound), against 111 ms measured. The calibration measures *k*_V; this only shows the model's
terms are the right size.

**Timing**, as paired ratios (arm ÷ V, the round's pair), median and range over 8 rounds:

* **T1** (derived from FIT-SWITCH *measured*, same harness and host class): `dbts_b1` phone **first**, R ÷ V
  ≤ 0.85 on CLEAN (measured ×0.59 [0.46–0.77]) and 0.80–1.00 on LTE (measured ×0.92 [0.86–0.96]).
* **T2** (derived, same source): where R falls back (`dbts_a1`, `dbts_c1` phone), R ÷ E within V′ ÷ V's range; E ÷ V
  first ×0.9–1.25 on CLEAN, ×1.2–1.6 on LTE (measured ×1.04–1.10 and ×1.32–1.39).
* **T3** (theory, the model above with the calibration's *k*_V, *ℓ*, *C*, *G*; corrected by §11 Fix, B1): on LOSS,
  R ÷ V **first** < 1 on `dbts_b1` if and only if RTT + wire(*ℓ*·*b*) + *D*_L < wire(*k*_V) + *D*_V. Where both wires
  are *G*-bound that is *ℓ*·*b* < *k*_V + (*D*_V − *D*_L − RTT)·*G* ÷ 8: 0.58 MB < *k*_V + 97 KB at 5 Mbit/s, + 195 KB at
  10 (RTT 40 ms, *derived*). Where both are slow-start-bound (*k*_V and *ℓ*·*b* within 10 % of each other: 5.5 against
  5.6 rounds at 0.54 and 0.58 MB), R ÷ V < 1 by about *D*_V − *D*_L − RTT ≈ 155 ms. `predict.mjs` writes the side and the
  ratio from the calibrated terms.
* **T4** (the model above, `link-profiles.md` §5 on `claude/link-profiles-map`; corrected by §11 Fix, B1, from "≈ 0.5
  on CLEAN and ≈ *ℓ* ÷ *v* = 1.25 on LTE and LOSS, both wire-bound below *G*_R"): **viewable** on `dbts_b1`, *w* = 15,
  R ÷ V = (*C* + RTT + 8·*ℓ*·*b*·15 ÷ *G*) ÷ (*C* + max(8·*v*·*b*·16 ÷ *G*′, 15·*d*_V)):
  * CLEAN (*G* 84–90 > *G*_R): V decode-bound at 1.55 s, R wire-bound at 0.78–0.83 s: **R ÷ V 0.50–0.63** for *C*
    0–0.4 s, **R faster**;
  * LTE and LOSS (*G* < *G*_V on FIT-SWITCH's rows and in theory): both wire-bound, **R ÷ V 1.17–1.19, V faster**
    (*w* ÷ 16 of the 1.25 that *ℓ* ÷ *v* gives; higher if the view's goodput *G*′ exceeds *G*, as FIT-SWITCH's rows
    suggest);
  * a cell whose calibrated *G* falls between 36 and 45 Mbit/s: R ÷ V between 1 and 1.18, no prediction of side.

  This is the rule's weak point (§6). It assumes the fill asks the set's prefixes before their rests (the level
  series' order, entries below *F* first); if the run shows them interleaved, R's viewable is E's and T4 is read so.
  The `dbts_c1` desktop cell is predicted the same way from its calibrated *v*, *ℓ* and *G* (*w* 54, V's groups 56).
* **T5** (theory): **exact** on R cells, R ÷ E 1.00–1.10 on every link (the same bytes, nothing sent twice, plus one
  level decode a frame and a join copy); **bytes**, R ÷ E within 1 %; V ÷ E ≈ *v*.
* **T6** (theory): `usb_cine`, **first** E ÷ V within V′ ÷ V's range on CLEAN (both one round trip and a 78 KB
  frame or less); **viewable** E ÷ V ≥ 3 on LOSS (4.99 MB against ~0.5 MB, *derived* from `docs/av1/groups.md`'s
  G 1 and G 16 shares at Q 8, G 8 interpolated, *assumed*).

## 6 · The rule, evaluated against its alternatives (theory; the run tests it)

**What the rule is.** R where shrink ≥ 2^*L* at the smallest such *L*, never stretched; elsewhere the exact frames
whole, with the window. "About two times" is not a free threshold: with dyadic levels and no stretching, level 1 is
usable exactly where shrink ≥ 2. The rule decides by **geometry alone**.

**What else could decide** (each with the decision variable, `link-profiles.md` §5's notation):

| alternative | decides by | wins where (theory, `dbts_b1` on this host) | loses where |
| --- | --- | --- | --- |
| the rule (R by geometry) | shrink ≥ 2 | fast links: first and viewable (T1, T4 CLEAN); always ends exact | links below *G*_V: V shows the pinned set sooner, R ÷ V ≈ 1.18 (T4) |
| V everywhere (today's default) | nothing | slow links (fewest bytes) | decode-bound links; never ends exact unasked; unchecked on hardware |
| E everywhere | nothing | small series on fast links (`usb_cine`; `dbts_a1` above *G*\* 368 Mbit/s here) | every large series on a slow link |
| R by geometry **and** link | shrink ≥ 2 and *G* ≥ *G*_R = *ℓ*·*b* ÷ *d*_V (45 Mbit/s here, 97 on the round's phone) | both sides of the crossover | needs *G* at load; a second rule to keep |
| by size and link (Amendment 3) | the series' bytes ÷ *G* against a time budget: whole and exact if it fits, else a preview | small series need no preview at all | the budget is a choice, not measured |
| a deeper level | shrink ≥ 4 → level 2 (the rule's own reading) | a 2 × 2 desktop hanging, a mammogram on a laptop | not built: FIT-SWITCH holds one level a series and draws level 1 scaled down |
| **S**, a lower level stretched (desktop) | shrink ≥ 2^(*L*−1)·1.3 | `dbts_b1` desktop: level 2 is ~7 % of the bytes (`ffdm_d`'s 7.0–7.5 %, *measured*, carried, *assumed*) against level 1's 27 %, so first ~×0.3 on a slow link | a picture below the screen's resolution, enlarged ×1.30: the "no low-resolution preview" premise reopened; Amendment 3: not built |

**What the run can and cannot settle.** It can refute the rule's premise that R is the better first picture where it
applies (T1, T3, Q2–Q4), and show where *G* moves the winner (T4 on three links). It cannot place *G*_R on a phone (the
host's *d*_V is not a phone's), test level 2 or S in a browser, or say what a reader prefers (no reader study; the
noise rule is a proxy, *theory*).

## 7 · The verdict rule, written before the run

A ratio **decides** where its 8 paired ratios' range excludes 1 and the median is beyond V′ ÷ V's range on that cell;
else it is a **tie**. A load with an error, a digest failure or a `capped` load is reported; one digest failure stops
the run.

1. **R is the better first picture where it applies** if, on the three R cells, R ÷ V **first** decides below 1 on CLEAN
   and on at least one of LTE and LOSS, and no R cell decides above 1. If R decides above 1 on any R cell, the rule's
   premise is refuted on that cell.
2. **Which looks closer** is read per placement: under P, the brief's reference; under M, the preview's own error. If
   Q4 holds, the page says R's gap under P is the painter's and names §8.
3. **The rule** is kept as Friday's R setting if (1) holds. **T4 holds** where, on every R cell, R ÷ V **viewable**
   decides below 1 at a calibrated *G* above *G*_R and above 1 at a *G* below *G*_V (a cell between the two lines is not
   read). If T4 holds with at least one cell below *G*_V, the recommendation for next week is the geometry-and-link rule
   of §6 (R where shrink ≥ 2 and *G* ≥ *G*_R), its line measured on a phone; if R ties below *G*_V, geometry alone
   stands; if (1) fails, the recommendation is V where R would apply, until a phone says otherwise.
4. **Not decided** (ties on the three R cells): R stays a setting, V the default; nothing is claimed.

The default for Friday is V (Amendment 2), whatever this run reads; it informs the team's discussion and next week.

## 8 · What the run may find about the painter

If Q4 holds, the painter's bilinear shrink without mipmaps aliases every exact frame shown at 2 × or more, which is
what a reader sees of `dbts_b1` on a phone today in every arm. That is a finding for the painter's line
([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §The product), not this protocol's to fix: mipmaps cost a third more texture memory and a
`generateMipmap` a frame (*theory*), or the shrink is done once on upload.

## 9 · What PREVIEW-RUN builds first, each mutated

Lab code only, no product change: `time.mjs` gains the arms E and V′, the desktop viewport, the LOSS form, the
Williams order and the **viewable** clock (from the page's paint events; mutated by counting a frame twice);
`quality.py` gains V, the M placement, in-window PSNR and the S picture (mutated by swapping P for M on one side);
`usb_cine` coded as an exact series and a Q 8 G 8 view by `scripts/demo-series.sh`'s steps; `predict.mjs` (§3).

## 10 · Amendments

*2026-12-03, PREVIEW-RUN (`claude/work-ledger:docs/queue/PREVIEW-RUN.md`), before any counted row; each forced by the
host or the page as built, none by a result.*

1. **The clocks' source.** The page paints only the frame on screen, so "every frame of the pinned set painted at least
   once" never happens on a load without steps. *viewable* is read instead as every frame 0 … *w* − 1 **held in any
   form** (view, level picture or whole), i.e. paintable at once on a step: the view worker's own `metrics()`
   (`decodedAhead` from frame 0, `client/view/controller.js`), asked every 50 ms by the lab under ids the page never
   uses, its replies kept from the page (`lab/resolution-preview/observer.mjs`, tested, mutants in
   `preview-run/mutants.log`). Resolution 50 ms; one extra worker message a poll, alike on every arm. *exact* is the
   status line's fill of `exact` and `level`, which is the exact series' memory window from frame 0, the pinned set
   itself (checked per load: `received` equals *w*).
2. **The guard** (`link_impair_check.sh`) takes 3 min 39 s here, so it runs once at the run's start, not before each of
   128 cell visits; its result is in the run's first row.
3. **C and G.** The downloader counts a frame's bytes when the frame has arrived, so the first and last "byte" are the
   first and last frame's arrival, at the poll's 50 ms. *C* is navigation → the page's dial (navigation's first picture
   less the page's own, which counts from its dial), from the V load; *G* is 8 · bytes ÷ (last arrival − dial), from the
   E load (*G*′ from the V load). *k*_V is the view's frame 0, its group's keyframe, from the `.sbnd` index.
4. **CPU** is the relay's process (`/proc/<pid>/stat`, each second); the other cores are not sampled.
5. **The relay's seed** is fixed at 1 for every cell.
6. **The pinned set on `dbts_c1` is 48 frames, not 54.** The smoke run (not counted) showed the depth-cut view's fill
   holding frames 0 … 47 and no more on a load without steps (`received 48`; §3 and the Re-review's B2 assumed it
   holds all 69), so V never holds 0 … 53 and its *viewable* would always cap. *w* is the exact series' window capped
   at what the view holds from frame 0: 56, 15, **48** and 64 (`lab/resolution-preview/pinned.mjs`), still one set on
   every arm of a fixture. *exact* stays the fill of `exact` and `level`, which on `dbts_c1` is the exact series'
   54-frame window: the same set on E and R, so R ÷ E stays paired; it is not the pinned set there.
7. **The predictions are frozen** in `preview-run/predictions.json` (`predict.mjs` on `preview-run/calibration.jsonl`),
   pushed before the first counted row. The calibrated view goodput *G*′ reads above the link's rate on CLEAN (136–199
   Mbit/s): the view's bytes counted at *viewable* against a dial read from the page's own clock, which starts after
   the dial; CLEAN's V is decode-bound, so no CLEAN prediction moves. LOSS `dbts_c1` desktop has no prediction: its
   E load capped at 90 s and its V load failed (below).

## 11 · Review

*2026-12-02, PREVIEW-PROTOCOL-REVIEW (`claude/work-ledger:docs/queue/PREVIEW-PROTOCOL-REVIEW.md`), blind: read against
the row's brief and the sources it cites, not the author's notes. Checked: §2's shrinks against `docs/FIXTURES.md` and
`client/viewer/pair.js` `levelOn` (every cell as written); T1 and T2 against `client/README.md` §Deliveries' table;
Q2's 52.05 dB against `docs/av1/README.md`; the link forms against `claude/delivery:lab/delivery/plan.mjs`; *v*, *ℓ*,
*d*_V, *d*_E, *G*_V, *G*_R against `claude/link-profiles-map:docs/transport/link-profiles.md` §5. The brief's asks are
all present: the rule weighed against whole exact frames and another threshold (§6), predictions before the run (§5),
PSNR, SSIM and the noise rule (§4), the fixtures' limit of one volume about two times a phone screen (§2, end).*

**Blockers** (the fix loop: PREVIEW-PROTOCOL-FIX, then its review; PREVIEW-RUN waits for both).

* **B1 · T3 and T4 are not the model `predict.mjs` must freeze.** T4 says V and R are "both wire-bound below *G*_R =
  45 Mbit/s", but V turns wire-bound only below *G*_V = *v*·*b* ÷ *d*_V = **36 Mbit/s** on this host (`link-profiles.md`
  §5: "the desktop stand-in: 36, 45, 166", *derived*); between 36 and 45 V is decode-bound and R wire-bound, so R ÷ V
  runs from 1.25 down to 1, not 1.25. LTE's form offers 50 Mbit/s, above both lines; it lands below them only through
  FIT-SWITCH's measured ~12 Mbit/s of goodput (`client/README.md` §Deliveries), which the text does not say. T3's
  "if and only if *ℓ*·2.148 MB < *k*_V" drops its own formula's terms: V's first decode (*d*_V 103.6 ms) against R's
  (*d*_L ≈ 6 ms, *theory*) and the metadata round trip `level` pays (40 ms on LOSS) — together ~(*d*_V − *d*_L − RTT)·*G*
  ÷ 8, about 70 KB at 10 Mbit/s (*derived*), which can flip a near call. Since the predictions are written once from
  calibration and never changed (§3), write both as one model per arm, time = max(bytes·8 ÷ *G*, frames·*d*) + *C*
  (+ RTT for `level` and `exact`), with *G*_V and *G*_R stated, and read verdict rule 3's "if T4 holds" on that.
* **B2 · *viewable* compares different frame sets.** §3 defines it over "the memory window (256 MiB: `dbts_b1` 15–16 of
  50)", and FIT-SWITCH's fill counted "each delivery's own" window. `memoryWindow` (`client/view/controller.js`) sizes it
  from each delivered series' metadata, so one frame more on one arm moves a ratio by ~6–7 %, more than half of T5's band. Pin
  the set: frames 0 … *w* − 1 with *w* from the exact series' metadata (15 on `dbts_b1`, *derived*: 256 MiB ÷ 2560 ×
  3328 × 2 B), identical on every arm, printed per load; and say that a V load ends at *viewable* (it has no *exact*).

**Not blocking** (the fix applies them or says why not).

* **N1 · The budget and the LOSS cells.** The cited forms trim LOSS to an 8-frame prefix and LTE to 16
  (`plan.mjs`: `LOSS: { …, prefix: 8 }`); this protocol fills whole windows on LOSS. `dbts_a1`'s window is the whole
  series (56 frames, 65 fit) and its E fill took 43.3 s on LTE at ~12 Mbit/s (*measured*); at LOSS's lower goodput
  (1 % bursty at 20 Mbit/s, *theory*) E and R loads on `dbts_a1` and `dbts_c1` likely reach the 90 s cap, so their
  *exact* clock is unread there, and the run is nearer 3–4 h than 2 h (*derived*, rough). Recommended: on LOSS, run
  the three R cells and `usb_cine` only (the `dbts_a1`/`dbts_c1` phone cells test only R = E, which CLEAN and LTE already
  test), or adopt `plan.mjs`'s prefixes; decide now, not at calibration.
* **N2 · Name the branch of every lab source.** `lab/delivery/plan.mjs` and `link-profiles.md` are not on
  `claude/fit-switch`, which PREVIEW-RUN starts from; §3 and T4 should name `claude/delivery` and
  `claude/link-profiles-map` (or carry the forms into `time.mjs`).
* **N3 · Q2's margin is safe for the wrong reason if the error is not white.** The 4/9 variance factor holds for an
  uncorrelated error at uniformly spread sample offsets; AV1's error is spatially correlated, so the gain is smaller.
  The prediction still holds without it (52.05 − 46.1 ≈ 6 dB ≥ 4), but the two numbers come from different scripts
  (`lab/av1/metrics/` and `quality.py`); the run reads both arms in `quality.py` only, as §4 says. State that the +3.5 dB
  is an upper bound.
* **N4 · Line 114.** `paint-worker.js` line 114 is right today; name the function (`upload`, the `picture` texture)
  rather than the line, which the next edit moves.

What holds: the classification of every (fixture, screen) cell, the A/A arm and Williams order, the two placements that
separate the painter's aliasing from the preview's error (the protocol's best idea: without it the run would blame R
for the painter), the rule's evaluation as geometry alone against geometry-and-link and size-and-link, and the plain
statement that Friday's default stays V whatever the run reads.

## 11 · Fix

*2026-12-02, PREVIEW-PROTOCOL-FIX (`claude/work-ledger:docs/queue/PREVIEW-PROTOCOL-FIX.md`), a session that wrote
neither the protocol nor its review. Protocol only: nothing built or run, every number source, measured by the row
named, derived or theory as marked. Finding by finding:*

* **B1, closed.** §5 now opens with one timing model per arm, time = *C* + RTT_meta + max(8·bytes ÷ *G*, frames·*d*),
  RTT_meta for `level` and `exact` only, with *G*_V 36 and *G*_R 45 Mbit/s on this host (`link-profiles.md` §5) and
  each cell placed by its calibrated *G*, not its form (LTE: 50 offered, 12–21 read by FIT-SWITCH). T3 keeps the
  decodes and the round trip the review found dropped; T4 is re-derived per side of the two lines (CLEAN 0.50–0.63, LTE
  and LOSS 1.17–1.19, no side between 36 and 45), corrected in place with the old figures quoted. Verdict rule 3 now
  reads "T4 holds" on that model, cell by cell. Three terms beyond the review's ask, each because the model needs it
  to be the right size: a lone first frame decodes on one decoder (*D* = 2*d*: 207 ms for V, not 103.6; *theory*); a
  fresh session's first bytes are slow-start-bound at a 38–40 ms round trip (~5.5 rounds for ~0.55 MB, so on LOSS the
  first-picture call turns on the decodes, ~155 ms R's way); V's view groups make it fetch 16 frames for a 15-frame set
  (1.18, not 1.25). The view's goodput is calibrated apart (*G*′), since FIT-SWITCH's LTE rows read it above the exact
  fills'. A check on FIT-SWITCH's medians places the model's first-picture gap within 20–40 ms of the measured one on
  LTE (§5, *derived*).
* **B2, closed.** *viewable* and *exact* are read over frames 0 … *w* − 1, *w* = `memoryWindow` of the exact series'
  metadata, the same on every arm and printed per load: 56, 15, 54 and 64 (*derived*). The difference the review
  priced at 6–7 % on `dbts_b1` is 28 % on `dbts_c1`, where the depth-cut view's own window holds all 69 frames against
  the exact series' 54. A V load ends at *viewable*.
* **N1, applied.** Decided now: on LOSS the three R cells and `usb_cine` only, whole pinned sets, not `plan.mjs`'s
  8-frame prefix (a prefix would change *w*, and with it every viewable ratio). 16 cells, about 2 h 30 min to 3 h
  (*derived*, rough); all six LOSS pairs would add ~1 h of capped loads. `dbts_c1` desktop's exact clock may still cap
  on LOSS; its first and viewable clocks are read.
* **N2, applied.** `plan.mjs` named on `claude/delivery` (carried into `time.mjs` by PREVIEW-RUN), `link-profiles.md` on
  `claude/link-profiles-map`.
* **N3, applied.** Q2's +3.5 dB is stated as an upper bound, the margin's two-script origin said, both arms read in
  `quality.py`.
* **N4, applied.** `paint-worker.js` cited by `upload` and its `picture` texture.

Unchanged: the arms, the fixtures, the placements, Q1–Q5, T1, T2, T5, T6 but for the pinned set, verdict rules 1, 2 and
4, and §6 but for one cell. PREVIEW-RUN stays held on FIT-SWITCH's PR and on this fix's review.

## 11 · Re-review

*2026-12-02, PREVIEW-PROTOCOL-FIX-REVIEW (`claude/work-ledger:docs/queue/PREVIEW-PROTOCOL-FIX-REVIEW.md`), a session
that wrote neither the protocol nor its fix. Read against the fix's brief and the sources it cites, not the fix's
notes: `link-profiles.md` §5 (`claude/link-profiles-map`), `client/README.md` §Deliveries and `client/view/controller.js`
`memoryWindow` (`claude/fit-switch`), `delivery-comparison.md` §A3 (`claude/delivery`), `docs/server/session-cost.md`
§3 T1. Nothing run; every number below is derived from those, marked.*

**No blocker.** PREVIEW-RUN's protocol need is met; it stays held on FIT-SWITCH's PR, which is still unopened (no PR
with head `claude/fit-switch`, 2026-12-02 17:55 UTC).

* **B1, closed.** Re-derived from §5 as written: *G*_V = 8 · 0.2161 · 2.148 MB ÷ 103.6 ms = 35.8 and *G*_R =
  8 · 0.271 · 2.148 MB ÷ 103.6 ms = 45.0 Mbit/s; T4 CLEAN, R 0.78–0.83 s on the wire against V's 15 · *d*_V = 1.55 s,
  R ÷ V 0.50–0.63 for *C* 0–0.4 s; LTE and LOSS with one *G* of 12–21, R ÷ V 1.17–1.19; T3's margins 97 and 195 KB at
  5 and 10 Mbit/s, the slow start's 5.52 against 5.63 rounds. All as written. Against FIT-SWITCH's measured rows: V's
  CLEAN fill of 1.95 s is the model's decode bound (1.55–1.66 s) plus a *C* of 0.3–0.4 s; the exact fills' goodput is
  12.5 (`dbts_a1`, 542 Mbit in 43.3 s) to ~17 (`dbts_b1`'s level fill) Mbit/s and the view's ≥ 21 (59.4 Mbit in 2.83 s),
  as the fix says; T1 ×0.59 is 279 ÷ 469. The *k*_V fit reproduces: 0.544 MB from the CLEAN gap of 190 ms.
* **B2, closed.** `memoryWindow` is ⌊256 MiB ÷ (width · height · channels · bytes a sample)⌋, two bytes above 8 bits:
  15, 54 and 65 → 56 (the series) on the volumes, all 64 on `usb_cine`, as §3 prints; the set is the exact series' on
  every arm, and a V load ends at *viewable*. The depth-cut view's own window on `dbts_c1` (one byte a sample) holds
  all 69, so the 28 % stands.
* **N1–N4, applied.** 16 cells (6 CLEAN, 6 LTE, 4 LOSS); the LOSS exact fills re-derived: `dbts_b1` 15 × 2.148 MB at
  ~5 Mbit/s ≈ 52 s, `dbts_c1` desktop 54 × 1.024 MB ≈ 88 s, at the cap, as the fix says. Branches named; Q2's bound
  stated; `upload` cited.

**Notes for PREVIEW-RUN** (not blocking: §5's model and its sources already carry each; the text states them for
`dbts_b1` only). `predict.mjs` applies them, or a §10 amendment before any counted row says why not.

* **R1 · Every R cell on its own lines.** §5 and verdict rule 3 state *G*_V 36 and *G*_R 45, which are `dbts_b1`'s.
  The `dbts_c1` desktop cell has its own: K2 measured its decodes (`delivery-comparison.md` §A3: the view's 57.4 ms,
  HTJ2K's 15.4 ms a frame on one decoder, so *d*_V 28.7 and *d*_E 7.7 ms), its exact series is 70.66 MB and its
  depth-cut view 6.24 MB (`session-cost.md` §3 T1: *b* 1.024 MB, *v* 0.088). With *ℓ* 0.271 (`dbts_b1`'s, *assumed*
  until calibrated): *G*_V ≈ 25 and *G*_R ≈ 77 Mbit/s (*derived*). So CLEAN (84–90) sits only 10–15 % above its
  *G*_R: R ÷ V **viewable** ≈ 0.83–0.91, a near call that may read a tie; on LTE and LOSS R ÷ V ≈ 2.5–3.7, V far faster
  (its view is 9 % of the bytes against R's 27 %), not the 1.17–1.19 of `dbts_b1`. Rule 3's "T4 holds" reads each
  cell against its own lines, taken from K2 per fixture and the calibrated *v*, *ℓ*, *b*.
* **R2 · V's viewable decode term.** Two decoders each decode one group of 8 in order, so the pinned set on `dbts_b1`
  is painted when the slower group's 8th frame is: 8 · *D*_V = 16 · *d*_V (1.66 s), not 15 · *d*_V (1.55 s). With 16
  decodes beside 16 frames' bytes, *G*_V stays 36 and *G*_R becomes 42; with 15 decodes, *G*_V becomes 38 and *G*_R
  stays 45. Neither moves a planned cell across a line (CLEAN 84–90; LTE and LOSS ≤ 21); CLEAN's R ÷ V reads 0.47–0.60
  with 16. `predict.mjs` uses ⌈*w* ÷ 8⌉ · 8 decodes for V, the count it already uses for V's bytes.
* **R3 · T3 is written with one *G*; the model gives V its own *G*′.** With FIT-SWITCH's LTE goodputs (*G*′ ≈ 21, E's
  ≈ 17 on `dbts_b1`) the model's LTE first-picture gap is ~93 ms, V slow-start-bound at 210 ms on the wire (*derived*),
  against 111 ms measured: the model as written fits. On LOSS the side is open: with *G* 5 and *G*′ in LTE's ratio
  (×1.75, 8.75 Mbit/s), V's first is 0.70 s against R's 0.98 s, V faster; with *G*′ = *G*, R faster by ~155 ms (T3's
  printed case). The calibrated *G*′ decides, as §5 says `predict.mjs` writes; T3's printed margins assume *G*′ = *G*.

What holds: one model per arm, each term sourced and labelled; every cell placed by its calibrated goodput, not its
form; the pinned frame set; a check against measured rows. The fix's own additions (the lone-frame decode *D* = 2*d*,
the slow start, the 16-frame groups) each reproduce from their sources.

## 12 · Result

*2026-12-03, PREVIEW-RUN (`claude/work-ledger:docs/queue/PREVIEW-RUN.md`). Rows: `preview-run/rows.jsonl` (512 counted
loads, 09:20–11:29 UTC, commit `c8f9b8a34`, headless Chromium 158, SwiftShader), `calibration.jsonl` and
`predictions.json` (frozen before the first counted row), `summary.txt` (`lab/resolution-preview/summary.py`),
`quality.jsonl`, `guard.log`, `mutants.log` (11 mutants, all killed). Every number below is **measured** here unless
marked; ratios are paired (arm ÷ V in one round), median [min–max] over 8 rounds, read by §7's rule.*

**Where the host saturates.** It did not: the relay's process peaked at 58 % of a core, no load `saturated`. Six loads
capped at 90 s, all LOSS `dbts_c1` desktop E or R (its exact fill, as §3 forecast); no load errored. The relay's guard
failed 3 of its checks at the run's start and again after it (`guard.log`): a Gilbert–Elliott pair other than this
run's (whose burst check passed), a trace queue, and two neighbours on one relay not sharing its rate. This run uses
none of those forms; the last means the idle exact session beside V had its own rate, not a shared one.

**Timing** (`summary.txt`; V′ ÷ V, the A/A, tied on every cell and clock):

| cell | first R ÷ V | viewable R ÷ V | predicted (first, viewable) | E ÷ V viewable | R ÷ E exact |
| --- | --- | --- | --- | --- | --- |
| `dbts_b1` phone CLEAN | **0.56** [0.45–0.74] | **0.46** [0.42–0.52] | 0.80, 0.63 | 1.47 | 0.99, tie |
| `dbts_b1` desktop CLEAN | **0.52** [0.46–0.65] | **0.45** [0.41–0.50] | 0.80, 0.62 | 1.41 | 1.00, tie |
| `dbts_c1` desktop CLEAN | 0.82 [0.64–1.00] tie | 0.94 [0.88–1.00] tie | 0.93, 0.95 | 3.09 | 1.00, tie |
| `dbts_b1` phone LTE | **0.87** [0.83–0.92] | 0.99 [0.74–1.21] tie | 1.03, **2.51** | 6.66 | 1.09, tie |
| `dbts_b1` desktop LTE | **0.86** [0.82–0.93] | 0.98 [0.78–1.34] tie | 1.02, **2.47** | 7.43 | 0.95, tie |
| `dbts_c1` desktop LTE | 1.03 [0.48–1.15] tie | **1.87** [1.06–5.29] | 1.08, 2.10 | 14.8 | 1.02, tie |
| `dbts_b1` phone LOSS | 1.02 [0.63–1.76] tie | 1.43 [1.09–2.65] tie | 1.12, 1.63 | 5.32 | 1.00, tie |
| `dbts_b1` desktop LOSS | 1.08 [0.80–1.56] tie | 1.26 [0.69–2.60] tie | 1.17, 1.91 | 4.99 | 0.92, tie |
| `dbts_c1` desktop LOSS | 1.05 [0.96–1.54] tie | **3.23** [2.07–4.12] (5 rounds; N1) | none (§10.7) | 11.5 | 1.02, tie |

Bold decides. A round with a capped load is dropped from every clock (`summary.py`'s choice; corrected by §12 Fix, N1): on LOSS
`dbts_c1` desktop the three capped R loads capped on *exact* only and reached *first* and *viewable* (17.9–23.9 s); kept,
R ÷ V reads *viewable* **3.52** [2.07–4.86] and *first* 1.20 [0.88–1.54] tie on 8 rounds, the same verdicts. In milliseconds (medians), `dbts_b1` phone: CLEAN V 548 / 2 172, R 298 / 1 019, E 568 / 3 178 (first /
viewable); LTE V 1 442 / 3 370, R 1 256 / 3 196, E 1 620 / 22 097. Where R falls back to E (`dbts_a1`, `dbts_c1` phone,
`usb_cine`) R ÷ E ties on *exact* and bytes, but not on every clock (corrected by §12 Fix, M2, from "ties on every clock"):
on `usb_cine` *first* R ÷ E **decides above 1**, ×1.06 [1.04–1.08] on LTE and ×1.07 [1.02–1.12] on LOSS (A/A 0.99–1.05
and 0.97–1.03), R slower by 70 and 84 ms (medians), and on `dbts_c1` phone LTE it is ×1.11 [1.00–1.52], a tie beyond the
A/A's 1.04. The cause, *derived* from the code: `client/viewer/viewer.js` `delivered("level")` fetches the level series'
metadata before the refusal sends it to `delivered("exact")`, one round trip more than `?delivery=exact`. E ÷ V on first is ×1.10–1.29 on CLEAN and ×1.12–1.23 on LTE (T2's bands ×0.9–1.25
and ×1.2–1.6: the CLEAN fallbacks of `dbts_a1` and `dbts_c1`, ×1.29 and ×1.26, sit just above theirs; `dbts_c1` phone LTE's R ÷ E sits outside T2's "within V′ ÷ V's range").

**Quality** (`quality.jsonl`, every frame; PSNR all-sample, SSIM, e_N ÷ σ):

| picture against W | `dbts_b1` phone | `dbts_b1` desktop | `dbts_c1` desktop |
| --- | --- | --- | --- |
| R, painter (P) | 46.1 dB, 0.990, 2.67 | 46.1, 0.991, 2.35 | 46.4, 0.994, 1.68 |
| V, painter (P) | 55.6, 0.998, 0.95 | 55.6, 0.998, 0.82 | 54.4, 0.997, 1.04 |
| R, area (M) | 49.2, 0.996, 2.82 | 50.6, 0.997, 2.20 | 47.5, 0.997, 1.84 |
| V, area (M) | 60.9, 0.999, 0.83 | 62.9, 1.000, 0.65 | 59.1, 0.999, 0.94 |
| S, level 2 stretched (P) | — | 40.7, 0.975, 3.29 | — |

In-window PSNR runs 0.4–4.6 dB under the all-sample figure (`dbts_b1` phone: R 42.5, V 51.0 under P; `dbts_c1` desktop R:
1.5 under P, 0.4 under M; corrected by §12 Fix, N2, from "3–4 dB on every row"). V at
full size: `dbts_b1` 52.05 dB (the quality study's 52.05, reproduced), e_N ÷ σ 1.74; `usb_cine` 50.3 dB, and 53.0 (P) and
51.4 (M) enlarged.

**The predictions, read.**

* **Q1 holds** to the digit on all three R cells: the script and the low band are FIT-SWITCH's. **Q2 holds**: V − R
  under P is 9.5 dB on `dbts_b1` (both screens), 8.0 on `dbts_c1` desktop. **Q3 is refuted**: V's e_N ÷ σ under P falls
  38–53 % below its full-size value on the R cells (1.74 → 0.95 and 0.82; `dbts_c1` desktop 1.67 → 1.04; corrected by §12
  Fix, N2, from "45–55 %"), not within ±15 %, while it holds on the cells that are hardly shrunk (`dbts_a1` phone
  1.27 → 1.27, `dbts_c1` phone −9 %): Q3 fails with the shrink, and the painter's shrink averages V's coding
  error away faster than it averages the frame's noise. R's stays above 1.03 (Q3's second half holds).
  *Corrected 2026-12-06* ([`../../av1/noise-point.md`](../../av1/noise-point.md) §S0): these e_N ÷ σ are over all samples, so
  they are not the noise rule's measure and are not read against its bar 1.03. In-window, the rule's measure, the same
  V frames read `dbts_b1` 0.78 → **0.43** (phone) and 0.37 (desktop), `dbts_c1` desktop 0.99 → 0.62, `dbts_a1` phone
  1.00 → 1.01 (*measured*, `lab/av1/metrics/screen_scale.py`, which reproduces the all-sample figures above to the
  digit): Q3 stays refuted in-window (−45 %, −52 %, −37 %). R's in-window ratio was not measured, so "R's stays above
  1.03" is not established. **Q4 is refuted**
  in 3 of its 4 parts: R's PSNR rises 3.1 and 4.5 dB under M on `dbts_b1` but 1.1 on `dbts_c1`; R's e_N ÷ σ rises on
  two cells; V gains more than R everywhere (+4.7 to +7.3 dB; corrected by §12 Fix, N2, from "+5.3"). So R's gap is the preview's own (the detail level 1
  removes), not the painter's aliasing: §8 is not triggered by this run. **Q5 is refuted**: `usb_cine` enlarged reads
  2.7 dB (P) and 1.2 dB (M) above its full-size PSNR, not within 1 dB.
* **T1 holds** (×0.56 ≤ 0.85 on CLEAN; ×0.88 within 0.80–1.00 on LTE). **T2 holds** but for the two CLEAN fallbacks just
  above its band. **T3 is not decided** (corrected by §12 Fix, M1, from "refuted in direction, not in decision"): LOSS first ties on both
  `dbts_b1` cells, 1.02 [0.63–1.76] and 1.08 [0.80–1.56], on the predicted side of 1 (×1.12–1.17, V faster) and smaller. **T5 holds**: R ÷ E on *exact* ties on every cell (medians 0.92–1.09), and the
  bytes are equal (median 1.000, every load within 2 %); LOSS `dbts_c1` desktop's *exact* is read on 2 rounds, the rest capped. **T6 holds**: `usb_cine` first E ÷ V ties on CLEAN, *viewable* E ÷ V ×5.5 on LOSS (≥ 3).
* **T4 does not hold.** It holds on `dbts_b1` CLEAN (above *G*_R: R ×0.46, faster than predicted) and on `dbts_c1`
  desktop LTE (below *G*_V: V ×1.87). It fails on `dbts_b1` below *G*_V: LTE was predicted V faster ×2.5 and ties; LOSS
  ×1.6–1.9 and ties. And `dbts_c1` desktop CLEAN ties where §7.3 asks a decision below 1: its calibrated *G*, 86.7 Mbit/s, is above that cell's
  *G*_R, 81.5, so the tie is a failure of T4 there, not a near call (corrected by §12 Fix, N4). **Why the model missed on `dbts_b1` LTE**
  (derived from the rows): the model priced R's prefixes at E's goodput, *G* = 11 Mbit/s from a whole exact fill; R's
  15 prefixes (8.73 MB, *derived*) arrived between *first* and *viewable* in 2.00 s (phone) and 1.95 s (desktop),
  medians: **~35 Mbit/s** (corrected by §12 Fix, N3, from "~27 Mbit/s, the view's own rate"), more than twice the whole
  fill's 11–12. A whole fill of 2 MB frames over 0.1 % loss
  gets less than half the goodput its first 9 MB do (FIT-SWITCH's "~12 of 50 Mbit/s not explained" is the same effect;
  not explained here either). *G* is a property of the transfer's size and order, not of the link alone.

**The verdict, by §7.**

1. **R is the better first picture where it decides, and is never worse.** On `dbts_b1`, both screens, R ÷ V *first*
   decides below 1 on CLEAN and on LTE; no R cell decides above 1 on *first*. On `dbts_c1` desktop it ties on all three
   links. So rule 1 holds on two of the three R cells and ties on the third: as written ("on the three R cells") it is
   **not met**; its premise is refuted nowhere.
2. **Which looks closer: V, by 8–10 dB under the painter and 11–12 dB under an area filter.** R is exact at half size;
   what it lacks is the detail the screen could still show (e_N ÷ σ 1.7–2.7 against V's 0.8–1.0). Q4's refutation says
   the gap is the preview's, not the painter's.
3. **The rule** (corrected by §12 Fix, B1). §7.1 defines only *holds* and *refuted*; "fails" in §7.3 is read as *not met*,
   its plain negation, so §7.3's last branch applies: **the recommendation is V where R would apply, until a phone says
   otherwise.** Read the other way ("fails" as *refuted*), §7 has no branch for a result that is neither met, refuted nor
   all ties; the reading taken here is the one that leaves no gap. Neither T4's branches nor rule 4 is reached.

   *Post hoc* (found after seeing the rows, not pre-registered; *theory*, from two volumes of one dataset): read by
   fixture, on `dbts_b1` (the view 22 % of the bytes, the level 27 %) R ties V below *G*_V, while on `dbts_c1` desktop (the
   depth-cut view 9 %, the level 27 %) V fills the pinned set ×1.9 to ×3.2 faster on LTE and LOSS. What separates them may be
   the view's share against the level's, which §6's rows do not name: a rule by geometry **and the two shares** (R where
   shrink ≥ 2 and the level's bytes are not far above the view's) is a hypothesis for next week, to be pre-registered and
   measured on a phone and a real link, not this run's verdict. The geometry-and-link rule of §6 is not supported by the
   rows either: the goodput it needs is not the link's (T4's miss).

**Friday's default stays V** (Amendment 2), whatever this run reads; `?delivery=level` stays a setting.

**What this run adds beyond its predictions.** (a) On every slow link the exact series alone is far behind both
previews on *viewable* (E ÷ V ×5–15 on LTE and LOSS), and on CLEAN ×1.4–3.1: a preview of either kind pays wherever the
series is large. (b) The S picture (level 2 stretched to the desktop) reads 40.7 dB and e_N ÷ σ 3.3, 5.4 dB under R under P: S is
lower in quality by 5.4 dB; what stretching would give, speed (level 2 about 7 % of the bytes against level 1's 27 %, §6,
*assumed*), was never timed, so what "no stretching" gives up is not known (corrected by §12 Fix, M3, from "costs nothing
measurable in what was given up"). (c) The protocol's premise that the depth-cut
view holds all 69 frames of `dbts_c1` was wrong as built (§10.6).

**Fixtures and limits.** Three DBT volumes of one dataset and one lossy-sourced 512 × 512 ultrasound clip; one volume
(`dbts_b1`) has frames about two times a phone screen, and R differs from E on three (fixture, screen) cells, two of them
one volume. One 4-core cloud container, SwiftShader, headless Chromium 158; no phone, no GPU decode, no Firefox or Safari.
A userspace relay at ≤ 90 Mbit/s, forms scaled from profiles, seed 1, none a radio; its guard failed three checks on
forms this run does not use. Screens assumed (1080 × 2100, 1920 × 1080, DPR 1). *viewable* is "held in any form",
polled every 50 ms (§10.1), not painted. V decoded in software at full precision, not as a phone's hardware returns it.
Quality by PSNR, SSIM, MS-SSIM and the noise rule (a proxy, *theory*); no reader. Decode times in the model are K2's on
this host class, and *d*_L is theory.

## 12 · Review

*2026-12-03, PREVIEW-RUN-REVIEW (`claude/work-ledger:docs/queue/PREVIEW-RUN-REVIEW.md`), a session that wrote and ran
none of this file. Every ratio and verdict of §12 re-derived from `preview-run/rows.jsonl` and `quality.jsonl` by §7 as
written, with a script of its own (not `summary.py`); the predictions read from `predictions.json`. Numbers are
**measured** by PREVIEW-RUN unless marked; the re-derivation is **derived**. Docs only, nothing merges.*

**Checked and holding.** §10's seven amendments each committed before the first counted row (09:22:49 UTC): 1–5 at
09:01, 6 at 09:11, 7 with `predictions.json` and `calibration.jsonl` at 09:20:05 (`c8f9b8a34`); none of the three, §7 or
`summary.py` (09:20:35) changed afterwards. Each amendment names the host or the page as its cause, and 6 rests on the
smoke rows (`smoke-not-counted.jsonl`), not on a counted one. 512 counted loads, 8 rounds × 4 arms × 16 cells, no error,
no `saturated`, relay peak 58 % of a core, 6 capped (all LOSS `dbts_c1` desktop, E or R on *exact*). Every cell of §12's
timing table, its millisecond medians and its predicted column reproduce (below the slips of N2); so do the quality
table, Q1, Q2, T1, T5 and T6, and §12's readings of Q4 and Q5. Verdict 2 (V looks closer, the gap is the preview's) and
the reading "rule 1 not met on the three R cells, refuted nowhere" stand.

**B1 · The verdict does not apply §7.3's last branch, and the run's own rule is not marked as found after the run.**
§7.3, as frozen: "if (1) fails, the recommendation is V where R would apply, until a phone says otherwise." §12 finds
(1) "not met", then reads the result "mixed, by fixture" and recommends a rule by "geometry **and the two shares**" for
next week; the pre-registered recommendation appears nowhere. If "fails" means *not met* (§7.1 defines only *holds* and
*refuted*; *not met* is its plain negation), §7 gives V where R would apply. If it means *refuted*, §7 has no branch
for a result that is neither met, refuted nor all ties, and §12 must say so rather than fill the gap silently. Either
way, the two-shares rule is a hypothesis the rows suggest (*theory*, from two volumes, chosen after seeing them), not
the verdict. **Fix**: state §7.3's reading (V where R would apply, until a phone), or name the gap; mark the per-fixture
reading and the two-shares rule *post hoc*; carry the same into `docs/lines/client.md` and PREVIEW-RUN's plain-words
paragraph. Friday's default does not move (V either way).

**M1 · T3 is not refuted.** T3 predicted R ÷ V *first* above 1 on LOSS `dbts_b1` (×1.12 phone, ×1.17 desktop, V faster).
The medians are 1.02 [0.63–1.76] and 1.08 [0.80–1.56], on the predicted side, and tie by §7. "Refuted in direction" is
wrong; T3 is *not decided* (a tie, smaller than predicted).

**M2 · Where R falls back, R ÷ E does not tie on every clock.** On `usb_cine`, *first* R ÷ E is 1.06 [1.04–1.08] on LTE
and 1.07 [1.02–1.12] on LOSS, beyond the A/A (0.99–1.05, 0.97–1.03): **decided, R slower** by 70 and 84 ms (medians,
1 194 against 1 124 and 1 326 against 1 242 ms). The cause is in the page (*derived*, from the code):
`client/viewer/viewer.js` `delivered("level")` fetches the level series' metadata and transport, then, where `levelOn`
refuses, `delivered("exact")` fetches the exact series' too: one round trip more (40 ms here) than `?delivery=exact`.
On `dbts_c1` phone LTE the median, 1.11 [1.00–1.52], also sits beyond the A/A's 1.04 (a tie by §7; T2 asks "within
V′ ÷ V's range", so T2 fails there too). `summary.py` computes R ÷ E on *exact* and bytes only, so the claim went
unchecked. For the product (not this run): the fall-back could be decided from the served metadata's frame size before
the level series is fetched; one round trip on every series where the preview does not apply (*theory*, not built).

**M3 · "The 'no stretching' rule costs nothing measurable in what was given up" (§12, b) does not follow.** What
stretching would give is speed (level 2 ≈ 7 % of the bytes against level 1's 27 %, §6, *assumed* from `ffdm_d`); S was
never timed (not built, Amendment 3). The run measured only S's quality: 40.7 dB, 5.4 dB under R under P. Say that:
S is lower in quality by 5.4 dB; its speed is untested.

**N1 · Capped loads dropped from clocks they reached.** On LOSS `dbts_c1` desktop the three R loads that capped did so
on *exact*; each recorded *first* and *viewable* (17.9–23.9 s). `summary.py` drops the whole round: R ÷ V *viewable*
3.23 [2.07–4.12] on 5 rounds; with them, 3.52 [2.07–4.86] on 8, and *first* 1.20 [0.88–1.54] on 8. Same verdicts (a
decision above 1, a tie); state the choice.

**N2 · Slips.** `dbts_b1` phone LTE *first* R ÷ V is 0.87 (median 0.875), not 0.88. V's gain from P to M is +4.7 to
+7.3 dB (`dbts_c1` desktop 54.40 → 59.12), not +5.3 to +7.3. Q3: V's e_N ÷ σ falls 38–53 % under P on the R cells
(`dbts_c1` desktop 1.67 → 1.04), not 45–55 %; on the near-unshrunk cells it holds (`dbts_a1` phone 1.27 → 1.27,
`dbts_c1` phone −9 %), so Q3 fails with the shrink. In-window PSNR runs 0.4–4.6 dB under all-sample, not "3–4 dB on
every row" (`dbts_c1` desktop R: 1.5 under P, 0.4 under M; `dbts_b1` V: 4.6).

**N3 · "~27 Mbit/s" for R's prefixes on `dbts_b1` LTE is not reproducible from the rows.** The 15 prefixes (8.73 MB,
*derived*) over *viewable* less the first arrival (2.00 s phone, 1.95 s desktop, medians) give ~35 Mbit/s. The
argument, more than twice the whole fill's 11–12, holds either way; give the derivation.

**N4 · T4 on `dbts_c1` desktop CLEAN** is read by §7.3, not a near call: its calibrated *G*, 86.7 Mbit/s, is above that
cell's *G*_R, 81.5, so the tie (0.94 [0.88–1.00]) is a failure of T4 there. §12 lists it among the failures; say why.

**Verdict: one blocker (B1)**, three mistakes in the reading (M1–M3), four notes. The rows, the freeze and the
amendments are sound; the fix is to the text only. Fix rows appended: PREVIEW-RUN-FIX and PREVIEW-RUN-FIX-REVIEW.

*Fixtures and limits of this review*: those of §12 (three DBT volumes of one dataset, one lossy-sourced 512 × 512 clip;
one container, SwiftShader, a userspace relay, no phone, no radio); nothing re-run, nothing re-measured; the quality
rows read, not recomputed.

## 12 · Fix

*2026-12-03, PREVIEW-RUN-FIX (`claude/work-ledger:docs/queue/PREVIEW-RUN-FIX.md`), a session that wrote and ran none of
this file and did not review it. Text only: no row re-run, §7 and `predictions.json` untouched. Each figure the Review
gives was re-derived from `preview-run/rows.jsonl` by a script of this session's before it was written in (*derived*);
each change in §12 is marked "corrected by §12 Fix" with the old wording quoted.*

* **B1, closed.** Verdict 3 now applies §7.3's last branch, reading "fails" as *not met*: **V where R would apply, until
  a phone says otherwise.** The other reading (*refuted*) would leave §7 without a branch; that is said. The by-fixture
  reading and the geometry-and-two-shares rule are marked *post hoc*, a hypothesis for next week, not the verdict.
* **M1, closed.** T3 is *not decided*: both LOSS `dbts_b1` cells tie on the predicted side.
* **M2, closed.** Where R falls back, R ÷ E *first* decides above 1 on `usb_cine` LTE (×1.06 [1.04–1.08]) and LOSS (×1.07
  [1.02–1.12]); `dbts_c1` phone LTE ×1.11 [1.00–1.52], a tie outside T2's band. The cause, one metadata round trip, named
  from `viewer.js`. Whether to decide the fall-back before the level series' fetch is a note for next week's queue.
* **M3, closed.** (b) now says S is 5.4 dB lower in quality and its speed untested.
* **N1, applied.** The capped rounds' choice stated, with the 8-round figures (*viewable* 3.52 [2.07–4.86], *first* 1.20
  [0.88–1.54]); same verdicts.
* **N2, applied.** 0.87; +4.7 to +7.3 dB; 38–53 % on the R cells, Q3 holding where the shrink is small; in-window PSNR
  0.4–4.6 dB under all-sample.
* **N3, applied.** ~35 Mbit/s, its derivation given (8.73 MB over 2.00 s and 1.95 s, medians of *viewable* less *first*;
  this session's medians of the per-load differences, 1.94 and 1.98 s, give 36 and 35).
* **N4, applied.** `dbts_c1` desktop CLEAN: *G* 86.7 above *G*_R 81.5, so its tie fails T4 by §7.3.

Unchanged: the rows, the timing and quality tables but for the marked cells, verdicts 1 and 2, Friday's default (V),
the fixtures and their limits.

## 12 · Re-review

*2026-12-04, PREVIEW-RUN-FIX-REVIEW (`claude/work-ledger:docs/queue/PREVIEW-RUN-FIX-REVIEW.md`), a session that wrote
neither §12, its Review nor its Fix. Read at `e86c5f5bc`. Every figure the Fix wrote was re-derived from
`preview-run/rows.jsonl`, `quality.jsonl` and `predictions.json` with a script of this session's (not `summary.py`, not
the Review's or the Fix's): *derived*. Docs only, nothing merges.*

**The corrected verdict follows §7 as frozen.** §7.1 asks R ÷ V *first* to decide below 1 on CLEAN and on LTE or LOSS
"on the three R cells"; `dbts_c1` desktop ties on all three links (CLEAN 0.82 [0.64–1.00]), so (1) is not met, and no R
cell decides above 1, so it is refuted nowhere. §7.3's last branch, "if (1) fails, the recommendation is V where R would
apply, until a phone says otherwise", is the only branch that reading reaches: T4's branches need (1) to hold, and rule
4 needs ties on all three R cells (`dbts_b1` decides on CLEAN and LTE). Verdict 3 now says exactly that, and says what the
other reading of "fails" would leave. §7, `predictions.json` (last changed `c8f9b8a34`, 09:20:05) and the rows are
untouched: the Fix's diff stays inside §12, §12 Fix and `docs/lines/client.md`.

| item | closed? | re-derived here |
| --- | --- | --- |
| B1 | yes | §7.3's branch applied in verdict 3, the two-shares rule and the by-fixture reading marked *post hoc*; the same carried into `docs/lines/client.md` and PREVIEW-RUN's plain words (a dated correction below them) |
| M1 | yes | LOSS `dbts_b1` *first* R ÷ V 1.020 [0.629–1.764] phone, 1.078 [0.804–1.558] desktop: ties, on the predicted side |
| M2 | yes | `usb_cine` *first* R ÷ E 1.063 [1.044–1.077] LTE and 1.071 [1.018–1.123] LOSS, beyond the A/A (V′ ÷ V 0.985–1.054, 0.974–1.029): decided; medians 1 194 against 1 124 and 1 327 against 1 242 ms; `dbts_c1` phone LTE 1.108 [0.999–1.522], a tie |
| M3 | yes | S under P 40.65 dB against R's 46.09 on `dbts_b1` desktop: 5.4 dB; its speed stated as untested |
| N1 | yes | LOSS `dbts_c1` desktop on 8 rounds: *viewable* 3.52 [2.07–4.86], *first* 1.20 [0.88–1.54] |
| N2 | in the table and §12's quality lines; **not** in T1's line | V's P → M gain +4.72 / +5.34 / +7.33 dB; e_N ÷ σ −38 % / −46 % / −53 %; in-window PSNR 0.4–4.6 dB under all-sample |
| N3 | yes, in substance | 8.73 MB over *viewable* less *first*: 36.0 (phone) and 35.4–35.6 (desktop) Mbit/s |
| N4 | yes | `dbts_c1` desktop CLEAN calibrated *G* 86.65 > *G*_R 81.5 (`predictions.json`) |

**Notes** (none changes a verdict; text only):

* **R1.** N2's 0.87 is applied in the table but §12's T1 line still reads "×0.88 within 0.80–1.00 on LTE", and
  `docs/lines/client.md` "LTE (×0.86–0.88)"; the phone's median is 0.875, so ×0.86–0.87.
* **R2.** N3's times: §12 says the prefixes arrived "in 2.00 s (phone) and 1.95 s (desktop), medians"; the medians of
  *viewable* less *first* are 1.94 and 1.96 s (difference of medians) or 1.94 and 1.98 s (median of differences, as §12
  Fix says). ~35 Mbit/s stands. `docs/lines/client.md` still gives the withdrawn reason, "its prefixes got the view's
  goodput"; §12 now says ~35 Mbit/s, more than twice the whole fill's.
* **R3.** N1's "(17.9–23.9 s)" for the three capped R loads' *viewable* does not reproduce: the rows give 22.2, 22.9 and
  23.1 s (rounds 4, 3, 7). The 8-round ratios above, which use them, reproduce.
* **R4** (outside the Fix's brief). `docs/client/design.md` §Open, *The resolution preview's rule* and *Which delivery*,
  still names this comparison as what *decides* and does not carry the run's result; the next row that touches the
  client's design moves that line (the view where R would apply, until a phone, *measured* here at this scope).

**Verdict: no blocker.** B1 and M1–M3 are closed as the Review asked, N1–N4 applied with the residues R1–R3, and the
verdict now follows §7 as frozen: **the view where the resolution preview would apply, until a phone says otherwise**;
the two-shares rule a *post hoc* hypothesis for next week. Friday's default, the view, does not move.

*Fixtures and limits of this re-review*: those of §12 (three DBT volumes of one dataset, one lossy-sourced 512 × 512
clip; one 4-core container, SwiftShader, headless Chromium 158, a userspace relay at ≤ 90 Mbit/s, no phone, no radio,
screens assumed); nothing re-run or re-measured; the quality rows read, not recomputed from pictures.

## 13 · The first picture chosen by the link, on a phone (theory)

*2026-12-06, PREVIEW-BY-LINK (`claude/work-ledger:docs/queue/PREVIEW-BY-LINK.md`), a session that wrote, ran and reviewed
none of §1–§12. Theory only: nothing built, nothing run on a phone. Numbers are **measured** (PREVIEW-RUN's rows, or
FRAME-PACK-DEFAULT's, named), **derived** (arithmetic on them, by `lab/resolution-preview/ceiling.py`, its output
`preview-run/ceiling.txt`), **source** (quoted verbatim) or **theory**. Desktops are out of scope: the screen and the zoom
decide there.*

**The question (the owner, Amendment 24).** On a phone, should a DBT series' first picture come from the AV1 view (V) or
from the HTJ2K level that fits the screen (R), chosen by the link? Both are stored already (the level is a prefix of the
exact file), so the choice is only what is sent first.

### 13.1 The ceiling first

What a perfect chooser would gain over always V, per phone cell of PREVIEW-RUN (*measured* ratios, paired in a round,
median [range] over 8 rounds; the A/A is V′ ÷ V). Where R does not apply (shrink < 2) the level that fits the screen is
the exact frame whole, so the other arm there is E. The last two columns put V at FRAME-PACK-DEFAULT's faster pack,
which PREVIEW-RUN predates (*derived*: V's first less one frame's saved pack, 251 → 138 ms on `dbts_b1`, 64 → 31 on
`dbts_a1`'s cut, 12 → 7 on the clip, *measured* at G 1 on this host class; V's *viewable* after the
first scaled by a fill factor, floored by the pinned groups' share of V's own wire time; `dbts_c1` interpolated by pixels
from `dbts_a1`, not measured). The fill factor has two bases, both stated (*corrected 2026-12-06*, PREVIEW-BY-LINK-FIX;
this column had the first only): **ratio**, the measured G 1 fill ratio (0.587, 0.502, 0.774), and **pixel**, the same
absolute saving a frame taken off V's own decode at G 8 (*theory*: the pack copies the frame's pixels, whatever the group),
1 − 111.7 ÷ 207.1 = 0.461 on `dbts_b1`, 0.364 on `dbts_a1` and `dbts_c1`, the ratio on the clip (no G 8 decode of it
measured). The pixel basis is the more physical one; the ratio basis is the bound on R's side.

| phone cell | other arm | first ÷ V | viewable ÷ V | A/A first, viewable | a chooser's gain, ms (first, viewable) | at the faster pack, ratio · pixel basis: ÷ V′ (first, viewable), gain ms |
| --- | --- | --- | --- | --- | --- | --- |
| `dbts_b1` CLEAN | R | **0.56** [0.45–0.74] | **0.46** [0.42–0.52] | 1.02, 0.99 | **250, 1 152** | 0.70, 0.73: **139, 344** · 0.70, 0.87: **139, 152** |
| `dbts_b1` LTE | R | **0.87** [0.83–0.92] | 0.99 [0.74–1.21] | 0.99, 0.95 | 185, 174 (*viewable* a tie) | 0.95 (tie), 1.36: 73, 0 · 0.95 (tie), 1.51: 73, 0 |
| `dbts_b1` LOSS | R | 1.02 [0.63–1.76] | 1.43 [1.09–2.65] | 1.06, 1.07 | 0, 0 | 1.08, 2.19: 0, 0 · 1.08, 2.60: 0, 0 |
| `dbts_a1` CLEAN, LTE | E | 1.23–1.29 | 3.9–20 | ~1, ~1 | 0, 0 | 0, 0 |
| `dbts_c1` CLEAN, LTE | E | 1.20–1.26 | 3.2–15 | ~1, ~1 | 0, 0 | 0, 0 |
| `usb_cine` CLEAN, LTE, LOSS | E | 1.10–1.13 | 1.5–5.5 | ~1, ~1 | 0, 0 | 0, 0 |

Read: **the ceiling is not zero only on the one volume about two times a phone screen, on the fast link** (90 Mbit/s,
1 ms), where V is decode-bound on this host. There it is 250 ms on the first picture and 1.15 s on the pinned set; at
the faster pack, 139 ms and 152–344 ms (*derived*, pixel to ratio basis). On the mobile-like link it is 185 ms on the first picture, 73 at the
faster pack, inside the A/A's range (a tie by §7); on the lossy link it is nothing, and at the faster pack V fills the
set ×1.36–1.51 (LTE) to ×2.19–2.60 (LOSS) sooner than R (*derived*, ratio to pixel basis). Knowing each load rather than each cell adds nothing beyond the
A/A's own spread (per-load oracle ÷ V equals the cell's choice to the second digit on every cell but `dbts_b1` LOSS
*first*, 0.98 against the A/A oracle's 1.00). The ceiling is small against the A/A everywhere but one cell, and not
small there, so the rules follow, briefly.

### 13.2 What decides the winner

§5's model (*theory*, corrected by §12): R wins where the wire is fast against V's decode, *G* > *G*_R = 8·*ℓ*·*b* ÷
*d*_V (45 Mbit/s on this host before the faster pack; after it about 81 on the ratio basis, *d*_V × 0.555, and about
98 on the pixel basis, *d*_V′ = (207.1 − 111.7) ÷ 2 = 47.7 ms; *derived*). On a phone (*corrected 2026-12-06*: this
paragraph read the phone's *d*_V as unknown): one phone measured *d*_V 48 ms on `dbts_b1` (`link-profiles.md` §5 on
`claude/link-profiles-map`, VIEW-FILL-PHONE-DIAGNOSIS, round 2, 32 loads; 75 ms on 11-22), the fill's time ÷ 50 with the
wire inside it, so an upper bound as that table reads its *d*_E; it gives §7's 97 Mbit/s, then a lower bound (*derived*).
At the faster pack only the ratio basis carries to a phone (the host's 112 ms saving exceeds the phone's whole 48 ms):
*G*_R ≈ 97 ÷ 0.555 ≈ 175 Mbit/s (*derived*; the phone's own pack saving is unmeasured). Two quantities, and a page knows
neither before it sends: *G*, which §12 measured is **not a property of the link** (R's 15 prefixes
arrived at ~35 Mbit/s where the whole fill on the same link got 11–12; T4's miss), and *d*_V, this phone's view decode on
this load, which only a decoded view frame reveals (on a phone the view's 4:0:0 is refused by the hardware decoder,
`docs/decode/hardware.md` on `claude/hardware-table`; DBT-HW-VIEW). So any rule reads a proxy of a ratio of two unknowns.

### 13.3 The rules

| rule | what it reads, when | what it costs | its error when the link changes during a visit | the code it keeps |
| --- | --- | --- | --- | --- |
| **V always** (today's default) | nothing | at most the ceiling: 139 ms first, 152–344 ms viewable, on `dbts_b1` on a fast link (*derived*, pixel to ratio basis) | none: it never chose | removes the level path (a proposal, §13.5) |
| **static per series**: R where shrink ≥ 2 (and, *post hoc* §12, the level's share not far above the view's) | the frame's size and the two shares, known at ingest; the screen at load | nothing at run time; picks R on every link: at the faster pack R loses *viewable* by ~0.7–1.0 s on LTE and ~8–9 s on LOSS (*derived*, ratio to pixel basis, medians 3 196 against 2 463–2 222 ms, 15 052 against 7 003–5 792) | the same answer on any link, so it is wrong on every slow one | today's `?delivery=level` path, with the refusal decided from the served frame size before the level series is fetched (§12 M2's one round trip, *theory*) |
| **link read at the start** | one of the readings below, before the first ask | a reading, a threshold, and a choice table; a second rule beside geometry | frozen at the start: a visit that leaves the router keeps its first answer | the level path and the reading |
| **a switch inside a series** | V first; after the first group, whether frames wait for the decoder (decode-bound) or for the wire | detection takes about the first group's decode, ~0.6 s at 69 ms a frame effective on this host (*derived*), against a fill of 1.17–1.36 s at the faster pack: little of the 152–344 ms is left to save; view bytes already sent are spent; neighbouring slices 9 dB apart in look (§12) | adapts, at the cost of mixed previews | both preview kinds per frame in the controller, the switch, its hysteresis: new code (*theory*, not designed) |

**What a page can read at the start, sourced.**

* **WebTransport's own statistics** (*corrected 2026-12-06*, WT-STATS-ENGINES, `claude/work-ledger:docs/queue/WT-STATS-ENGINES.md`;
  this bullet read "absent in Chromium, so on the round's Android phone (an iPhone's Safari has them …)", from
  `report-plan.md` §1.2's BCD line and Chromium 141 and 158). Per engine, *source* unless marked:
  * **The draft** (W3C WebTransport Editor's Draft, 4 December 2026, sha256 `f06783e0ee68`) defines
    `bytesSent`, `bytesSentOverhead`, `bytesAcknowledged`, `packetsSent`, `bytesLost`, `packetsLost`, `bytesReceived`,
    `packetsReceived`, `smoothedRtt`, `rttVariation`, `minRtt`, `required WebTransportDatagramStats datagrams`,
    `unsigned long long? estimatedSendRate = null` and `boolean atSendCapacity = false`. Its only rate is the send
    side's: "The estimated rate at which queued data will be sent by the user agent, in bits per second. … calculated
    by the congestion control algorithm". `bytesReceived` is a counter: "The number of total bytes received on the
    underlying connection, including duplicate data for streams." No member is a receive rate.
  * **Chromium**: `getStats()` sits behind `RuntimeEnabled=WebTransportStats` (`web_transport.idl`), which is
    `status: "experimental"` at the stable tag `159.0.8154.59` (`runtime_enabled_features.json5`, sha256 `7daf2ef02667`)
    and `status: "stable"` at the beta tag `160.0.8195.6` (`19fc8c73b15d`) and at `main` (`9897a8128f6e`). Today's
    stable is 159 (Android `159.0.8154.58`, desktop `159.0.8154.59`, from 2026-12-02, chromiumdash's Stable channel),
    so the method is absent there unless a flag turns it on; 160's stable date is 2027-01-05 (chromiumdash's schedule).
    BCD now reads `getStats` chrome `"160"`. What 160 fills (`web_transport.cc` at `160.0.8195.6`, sha256 `a4d0a6b49003`,
    `ConvertStatsFromMojom`): `minRtt`, `smoothedRtt` and `rttVariation` once QUIC has a sample ("QUIC initializes min_rtt
    to zero until it has a valid RTT sample."), `estimatedSendRate` when above 0, and the four datagram counts; no byte
    or packet count. Its dictionary (`web_transport_connection_stats.idl`, `932755c82749`) declares only those members.
  * **Firefox** (Gecko `main`): the full draft dictionary (`dom/webidl/WebTransport.webidl`, `e8c202b6a532`), filled by
    `dom/webtransport/api/WebTransport.cpp` (`2773818cd42b`) with every member but `bytesSentOverhead` ("neqo does not
    expose separately … omitted rather than reported as 0"); `bytesSent` "maps to neqo's bytes_tx (total wire bytes
    including QUIC framing and retransmissions)". Today's release is 161.0.1 (`product-details.mozilla.org`).
  * **WebKit** (`main`): `getStats()` is declared (`WebTransport.idl`), but its dictionary keeps two counters
    ("// Commented members are not supported.", `WebTransportConnectionStats.idl`, `64214160befe`): `bytesSent` and
    `bytesReceived`, summed over the session's streams and datagrams in `NetworkTransportSession.cpp` (`93d808f4f6d2`),
    application bytes, no RTT and no rate. What a shipping Safari fills is not read (BCD `safari "26.4"`); untested.
  * **Measured** (`lab/wt-stats/probe.py`, rows `preview-run/wt-stats/rows-2026-12-06*.json`; the dev `series-server`
    on loopback, the 3-frame smoke fixture, one load an engine, headless): `getStats` is not a function on Chrome for
    Testing 158.0.8127.88 and 159.0.8154.33, is one on 159 with `--enable-blink-features=WebTransportStats`, and on
    160.0.8195.7, which returns at `ready` `minRtt`, `smoothedRtt`, `rttVariation`, `estimatedSendRate` (306 Mbit/s
    before the page had sent a frame's ask: the client's own send estimate) and `datagrams`, no byte count; Firefox
    161.0.1 returns every member but `bytesSentOverhead`, `bytesReceived` 7 534 at `ready` (the handshake and settings).
    WebKit is not in the container with WebTransport (`docs/decode/engines.md` §Measured 7).
  * **So**: no engine has a receive rate. The one start reading that sees this session is its round trip (`minRtt` at
    `ready`, Chromium from 160 and Firefox): a delay, like the metadata fetch's time below, not the bottleneck's rate.
    A rate from `bytesReceived` (Firefox, WebKit) needs bytes already arriving, the switch's reading, not the start's.
    The client's `link()` (`client/transport/ts/session.ts`, "Firefox, not Chromium 158") reads `packetsSent` and
    `packetsLost`, which Chromium 160 leaves absent (read from the code; nothing built here).
* **Whether a session survives a network change, per engine** (*source*; a code path's absence, no device tried).
  Chromium: `net/quic/dedicated_web_transport_http3_client.cc` at `159.0.8154.59`, `160.0.8195.6` and `main`
  (sha256 `13f494746974`, `a78377e91093`, `c0e67ce74072`) names no migration or network-change symbol, as
  `docs/ARCHITECTURE.md` §Session survival read it before; its `WebTransportOptions` at 159 has no pooling member.
  Firefox: no client migration call in `netwerk/socket/neqo_glue/src/lib.rs` (`f670aee626e1`, `migrat` only in error
  names) or `Http3Session.cpp` (`55e0a986aa1d`); on a network change the connection manager marks connections to
  verify traffic and prunes the silent ones after a timeout ("Default: 5000 milliseconds", `nsHttpConnectionMgr.cpp`,
  `06bd22feb29d`); whether that reaches a WebTransport session is not read. WebKit: the session is a Network.framework
  connection group (`NetworkTransportSessionCocoa.mm`, `5671df35d4b5`), which sets no migration option; the framework's
  own behaviour is not readable from source. So the application's re-dial stays the only survival relied on.
* **The Network Information API** (WICG draft, sha256 `0e287090317b`, the same draft `transport-conclusions.md` cites):
  "The downlink attribute represents the effective bandwidth estimate in megabits per second, rounded to nearest
  multiple of 25 kilobits per second, and is based on recently observed application layer throughput across recently
  active connections, excluding connections made to private address space [[!RFC1918]]." Chromium caps it
  (`third_party/blink/renderer/platform/network/network_state_notifier.cc`, main, sha256 `a67383e4f68f`):
  "// Limit the size of the buckets and the maximum reported value to reduce fingerprinting. … static const double
  kMaxDownlinkKbps = 10.0 * 1000;" and multiplies by a per-host random factor before the cap
  (`downlink_kbps *= GetRandomMultiplier(host);`). The draft's `rtt` carries the same exclusion ("excluding connections
  made to private address space [[!RFC1918]]"), and of both: "In absence of recent bandwidth measurement data, the
  attribute value is determined by the properties of the underlying connection technology." Chromium's estimator drops
  any host whose address is not public, loopback included (`net/nqe/network_quality_estimator_util.h`, main, sha256
  `32befffb5b9e`: "This includes localhost, hosts on private subnets, and hosts on subnets that are reserved for specific
  usage"; its `.cc`, sha256 `19e97721eac3`: `if (!ip_address.IsPubliclyRoutable()) {`). So a page whose host is on its own
  Wi-Fi, or behind `adb reverse`'s loopback, is never in its own readings (*source*). **A 10 Mbit/s ceiling cannot place a crossover at 45–81 Mbit/s**: on
  a sourced hard constraint, `downlink` is out as the deciding reading. `effectiveType`'s top class, "4g 0 ∞", is
  every link this question cares about.
* **The first bytes' rate**, timed by the page: the first ~0.5 MB of any arm arrive in slow start (5.5 round trips on a
  fresh session from quinn's 12 000 B window, §5 T3), so the first reading measures the round trip, not the bottleneck;
  and the rate that decides is the prefixes' own, which §12 found 3× the whole fill's on one link. To read it the page
  must already have asked for something: that is the switch, not a reading at the start.
* **The server's congestion controller**: quinn-proto's `PathStats` has `rtt`, `min_rtt` and `cwnd` ("Current
  congestion window of the connection", `report-plan.md` §1.1, *source*); at the start `cwnd` is slow start's, and
  quinn's BBR estimate is "the all-time maximum of per-acknowledgement rates" (`docs/transport/transport-conclusions.md`,
  *quinn's BBR against BBRv3*), not a delivery rate. The page asks for the series it wants, so a server-side choice is a
  wire change (the server telling the page, or choosing for it).

None of the start readings above reads *d*_V, the other half of the ratio.

### 13.4 What the reader sees

V reads 8–10 dB closer to the exact frame under the painter and meets the noise rule there (in-window e_N ÷ σ **0.43**
on `dbts_b1` phone against the bar 1.03; the 0.95 first written here is over all samples, *corrected 2026-12-06*,
[`../../av1/noise-point.md`](../../av1/noise-point.md) §S0); R is exact at half size and reads 2.67 over all samples, its
in-window ratio not measured, so whether it fails the rule is not shown; the detail the screen could show is missing
(§12, *measured*, the host's placement). On a pinch-zoom R runs out of resolution until the rests arrive (*theory*). So
where R is faster it is also the picture further from what the reader ends on: speed against likeness, on one cell.

### 13.5 Verdict (theory, this scope)

**No link rule.** Its ceiling is one cell (the one volume about 2× a phone, on a fast link) and, at the faster pack,
139 ms on the first picture and 152–344 ms on the pinned set (*derived*, pixel to ratio basis); the readings a phone's browser has cannot place
the crossover (`downlink` capped at 10 Mbit/s, no receive rate in any engine's `getStats` (*corrected 2026-12-06*, WT-STATS-ENGINES: this read "no `getStats`"; Chromium has it from 160, §13.3), slow start's first bytes, and nothing reads the decode);
a switch spends most of the gain detecting it. **The view stays the first picture on phones**, as §12's verdict already
reads ("the view where R would apply, until a phone"). With it, a proposal the owner is made aware of (Amendment 23,
not a decision): if the phone round below ties or favours V, the level path (`?delivery=level`: `viewer.js`'s level
branch, `pair.js` `levelOn`, the level decode, the level series at ingest, the list's link, `level-check.mjs`) is a
candidate for removal, by a commit, history keeping it.

Scope: PREVIEW-RUN's fixtures (three DBT volumes of one dataset, one of them about 2× a phone; a lossy-sourced 512 × 512
clip), one 4-core cloud container, SwiftShader, headless Chromium 158, a userspace relay, assumed screens; the faster
pack's effect *derived* from a host measurement at G 1, not timed in these cells; no phone.

*2026-12-06, WT-STATS-ENGINES*: the engines' `getStats` re-read (§13.3) does not move this verdict. Chromium has the
method from 160 (stable 2027-01-05), but no engine reports a receive rate; what 160 adds at the start is the session's
round trip, a delay that can at most separate near from far as the dial's time (`dialMs`) already may (§13.6; *corrected
2026-12-07*, *was*: "the metadata fetch's time", which on the phone's cell crosses USB, not the Wi-Fi).

### 13.6 The phone round's cell, pre-registered (not run; **local**, the owner's phone and a host)

*Amended 2026-12-06, before any run (PREVIEW-BY-LINK-FIX, from PREVIEW-BY-LINK-REVIEW's B1).* The cell serves from a laptop
on the phone's Wi-Fi, a private address, and the page reaches it through `adb reverse`'s loopback; `navigator.connection`'s
`rtt` and `downlink` exclude both (§13.3, *source*). So on this cell they read the phone's other recent traffic to public
hosts, or the connection type's defaults, never the cell's own loads, and branch (3) as first written could not work: it
would fall to (1) by construction or separate by chance. Corrected below: those readings are recorded for description only,
branch (3) uses only a start reading that sees the cell's own session, and the readings' own test waits for a host with a
public address.

*Amended 2026-12-07, before any run.* The start reading the 12-06 amendment kept, the metadata fetch's time, has the same flaw:
the page and its metadata come from the laptop's dev server through `adb reverse`, over USB, so that time never crosses the
Wi-Fi and near and far could differ only by chance. Only the WebTransport sessions cross it. So the start reading is now **the
downloader's dial to its session's open** (`boot.dial` to `boot.sessionOpen`, the downloader worker's own stamps around
`TransportSession.connect`: the QUIC handshake and the CONNECT's round trip, *theory*), read once a load through the view
worker's `ledger` call, which returns the stamps the first stored frame carries (a row has no `dialMs` if that frame left the
store before the read: R's loads, *measured* in the 2026-12-07 dry run, whose frames come from the level series' path and carry
no dial stamps; so branch (3) sets and tests its threshold on V's and V′'s loads, the same dial to the same server). The metadata fetch's time is kept for
description only. `getStats()` is recorded where the browser has it: the worker's `metrics` reply carries the session's
`link()`, and the first non-null one is kept with its time (null before Chromium 160, §13.3).

*Amended 2026-12-07 again, before any run.* The dial reading has a floor: on loopback, with no link at all, it spread 9–29 ms
over a dry run's loads (*measured*, headless Chromium 158, one cloud container). Branch (3) can separate only links whose
dials differ by more than that spread, or by more than the phone's own spread at the same link, whichever is larger; a
smaller difference is read as no separation. The path samples' `t_ms` counts from **each session's start**
(`lab/server-telemetry/src/path.rs`, `started` set per session), not from the servers' start: a sample joins its load by the
file's series and round and by `session_id`, which counts each server's sessions from 0 in the round's load order; the link's
name is in the file's name (*was*: "`t_ms` counted from that round's `serverStartedAt`", and one file for near and far).


* **Question**: on a phone, does R decide below V on *viewable* on any real link, at the faster pack?
* **Release**: `claude/release-2026-12-07` or later (the native pack is its default: `client/decode/av1.js`
  `packNatively(d.pack !== "loop")`).
* **Fixture**: `dbts_b1` only (the one volume where R applies on a phone); its view at Q 8 G 8 as PREVIEW-RUN.
* **Links**: the owner's home Wi-Fi near the router and at the far room; none impaired. Cellular needs a host with a
  public address (the owner's question; T1), so it is not in this cell. Each load named by the server's `PathStats`.
* **Arms and order**: V, V′, R; a Williams order for three (`lab/order.mjs`, six sequences), 12 rounds a link.
* **Clocks**: PREVIEW-RUN's *first* and *viewable* (§3, §10.1), *w* 15. Recorded per load also: the dial to the
  session's open (`dialMs`, the one start reading of this session, 2026-12-07 above); the metadata fetch's time (description
  only: it crosses USB) and whether the HTTP cache served it,
  `navigator.connection` (`type`, `effectiveType`, `rtt`, `downlink`: description only, they omit this host), `getStats()` at `ready` where the phone's Chrome has it (from 160, §13.3; description only, added 2026-12-06 before any run), the view
  worker's mean decode time at the first picture (`firstDecodeMs`; *was*: "the first view frame's decode", which it is not), the first
  group's arrival, whether the page was ever hidden (such a load is void), the phone's temperature by `adb`. The servers' path samples
  (`PathStats`) go to a file a link, series and round beside the rows (`OUT.path-<link>-<series>-r<round>.jsonl`), their `t_ms`
  counted from each session's start: joined to a load by `session_id` in the round's load order (*corrected 2026-12-07*; *was*:
  one file a series for the whole run, "joined by the clock"; then, the same day, "`t_ms` counted from that round's
  `serverStartedAt`", which it is not, and no link in the name).
* **Predictions** (*theory*): Wi-Fi near, R ÷ V *viewable* below 1 only if the phone's view decode exceeds the prefixes'
  wire time (*G* above 8·*ℓ*·*b* ÷ *d*_V for the phone's *d*_V: at least ~175 Mbit/s at the faster pack, §13.2,
  *derived*); Wi-Fi far, R ÷ V *viewable* ≥ 1. The dial's time (`dialMs`) separates near from far only if their round
  trips differ by more than either's spread and more than the loopback floor of 9–29 ms (not known before the run; *was*:
  "the metadata fetch's time", which crosses USB, corrected 2026-12-07). `rtt` and `downlink` do not follow the cell's
  loads: alike near and far unless the phone's other traffic differs, `downlink` at most 10 (the cap).
* **Verdict rule** (§7's: decides where the 12 ratios' range excludes 1 and the median lies beyond V′ ÷ V's range).
  (1) If R decides below 1 on no link: V stays, and the level path's removal is proposed with this evidence. (2) If R
  decides below 1 on some link and V on none: a static rule for that kind of link is costed, not adopted. (3) If R
  decides below 1 on one link and V below 1 on another: a link rule is worth building only if the dial's time
  (`dialMs`; *was*: "the metadata fetch's time", corrected 2026-12-07 before any run) separates the two links' loads, with its threshold set on rounds 1–6 and tested on rounds 7–12 with no
  misplaced load; else (1). `navigator.connection` and the session-end `PathStats` are not start readings of this
  session and decide nothing here. Whether `rtt` could serve in a deployment is a later cell, served from a host with a
  public address, with branch (3) repeated on it; `downlink` stays out (its cap, §13.3).
* **Built** 2026-12-07 (*was*: "To build first (not built)", with a command whose options the build was to state):
  `lab/resolution-preview/time.mjs` drives the phone over CDP, a tab a load, the page's origin cleared first. From the
  laptop on the phone's Wi-Fi, Chrome open, USB debugging on, the series built by `scripts/demo-series.sh` and
  `cargo build --release -p series-server --features telemetry` (the path samples):

```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8765 tcp:8765
CDP=http://127.0.0.1:9222 DIAL=<the laptop's Wi-Fi address> NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs \
  SERIES ROWS/rows.jsonl --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 12      # then wifi-far, the same file
python3 lab/resolution-preview/summary.py ROWS/rows.jsonl
```

  `SERIES` holds `dbts_b1`, `-level` and `-q8-g8`; UDP 4433–4435 open on the laptop to the phone.
* **Fixtures and limits, said in its result**: one phone, one volume of one dataset, the owner's links, no reader.

## 14 · The model generalized: where the view or the level gives the first picture and the fill (theory)

*2026-12-06, PREVIEW-MODEL-GENERAL (`claude/work-ledger:docs/queue/PREVIEW-MODEL-GENERAL.md`), a session that wrote none of
§1–§13. Theory only: nothing built, nothing run. §13's model (time = bytes ÷ rate + decode, §5) with each input taken across
the range a product meets. Labels: **source** (quoted), **measured** (by the row named, not here), **derived** (arithmetic,
`lab/resolution-preview/general.py`, its output `general.txt` beside it), **assumed**, **theory**.*

**The owner's point.** Three volumes of one dataset cannot decide the first picture. So the question is put the other way:
for which frame sizes, bit depths, screens, decoders and links does V win, and which input moves the boundary most?

### 14.1 The inputs, each sourced

**DBT plane matrices by vendor** (*source*: the NHS Breast Screening Programme's technical evaluations and two
conformance statements; full quotes and URLs in the row's status file). Reconstructed planes at 1 mm:

| system | plane matrix (columns × rows) | pixel | bits stored | planes at 60 mm | quote |
| --- | --- | --- | --- | --- | --- |
| Hologic 3Dimensions, 18 × 24 paddle | 2560 × 3328 | 70 µm | 10 of 16 | 66 | "Planes 2560x3328 66 1120"; conformance statement RD-04751: "Bits Stored (0028,0101) 10" |
| Hologic Selenia Dimensions | not given; about 2330 × 2870 (*derived*: the large detector at 100 µm) | "Approx. 100µm" | 10 of 16 | CBT + 5 | "Detector area … Large: 233mm x 287mm"; "Tomosynthesis reconstructed focal planes Approx. 100µm**"; "**The pixel size varies with height of the reconstructed focal plane above the breast support table." |
| GE Senographe Pristina | 2394 × 2850 | 100 µm | not found | 145 at 0.5 mm, or 61 at 1 mm | "Planes 2394x2850 145 1900" |
| Siemens Mammomat Revelation | 2816 × 3584 | 85 µm | "14" or "12" (a table shared across image types) | 61 | "Planes 2816x3584 61 821" |
| Siemens Mammomat Inspiration | up to 2728 × 3480 | 85 µm (*derived*) | not found | CBT + 1 | "2728 x 3480* … 61 for 60 mm thickness" |
| Planmed Clarity 3D | 2445 × 3138 | 95 or 140 µm | not found | CBT + 3 | "Pixel array: 2445 x 3138" |
| Fujifilm Amulet Innovality | not found | 100 µm | not found | CBT + 5 | "100µm in ST and HR reconstructed focal planes" |

*Corrected 2026-12-06* (PREVIEW-MODEL-GENERAL-FIX, B2): the Selenia Dimensions row first read "small 2560 × 3328, large
3328 × 4096", the report's 2D detector pixel array at 70 µm ("Pixel array Small: 2560 x 3328 Large: 3328 x 4096"); the
report gives no plane matrix, so the row is now the large detector's area at about 100 µm, *theory* (a plane covering the
detector), re-read at the source 2026-12-06 (NHSBSP equipment report 1307 v2, its equipment table and Table 2).

These are the matrices the evaluations report: a large paddle's, but 3Dimensions' 18 × 24 one (the only plane matrix its
report tabulates) and Selenia's, derived (*corrected 2026-12-06*, N1, from "These are a large paddle's matrices"). The stored matrix follows the paddle and the mode (Revelation's conformance
statement: "Rows … Paddle and mode specific"); the dataset's own volumes show it, 662 × 2227 to 3328 × 4096 across three
systems (`docs/FIXTURES.md`, *source*). So a vendor's name does not fix a series' size.

**Screens** (*source*). Phones: StatCounter's mobile table is in CSS pixels ("414x896 12.29%", "360x800 9.19%", November
2026); the device pixels behind them are about 1080 wide ("Samsung S24 … 1080 x 2340 … 3.0", "Samsung Galaxy A55 … 1080 x
2340 … 2.625", "Google Pixel 8 … 1080 x 2400 … 2.625", yesviz.com/viewport). §2's 1080 × 2100 canvas stands (*assumed*: the
browser's bars). Desktops: "1920x1080: 32.21%" (StatCounter desktop, November 2026), and 2560 × 1440 as a larger one
(*assumed*); one viewport filling the screen (two side by side would halve the width).

**Shares** (*measured*, `lab/av1/profiles/results/`, the 19 DBT volumes of the fixtures). The exact frame's bits a pixel,
*c*: 2.02–3.97 on the 10-bit volumes (system B and `dbt10_*`), 3.34–5.40 on the 12-bit ones (A, C, `dbt12_*`). The view's
share at Q 8 (the product's form: 10-bit as stored, 12-bit cut to 10): *v* 0.139–0.237 on 10-bit, 0.068–0.117 on 12-bit,
G 1 and G 8 within 0.015 of each other. The level's share, *ℓ*: level 1 26.2–28.5 % over 15 DBT volumes, level 2
6.65–7.66 % (*measured*, [`htj2k-progressive-delivery.md`](htj2k-progressive-delivery.md) §The resolution ladder); 0.271
on `dbts_b1` is used for every volume, 0.258–0.290 as its range.

**Decode rates**, ms a megapixel on one decoder, and the decoders a fill shares:

| profile | view (AV1) | exact (HTJ2K) | decoders | label |
| --- | --- | --- | --- | --- |
| host, before the faster pack | 24.3 | 5.42 | 2 | *measured*, K2: 207.1 and 46.2 ms on `dbts_b1`'s 8.52 MP |
| host, faster pack | 11.2 | 5.42 | 2 | *derived*, §13.1's pixel basis (207.1 − 111.7 ms); HW-COST-SPLIT's software `output` 13.4 ms/MP agrees (*measured*, `docs/decode/hardware.md` §22.4 on `claude/hardware-table`) |
| phone, software, the fill | 11.3 | 8.2 | 2 | *measured* upper bounds: the fill ÷ 50 (48 and 34.8 ms, wire inside), `link-profiles.md` §5 |
| phone, software, warm | 17.6 | 8.2 | 3 | *measured*: 122–178 ms a `dbts_b1` frame, three busy (`hardware.md` §20.3), the middle |
| phone, hardware at level 5.0's floor | 3.65 | 8.2 | 1 | *derived from a declaration* (`hardware.md` §22.2); not usable today: the view's 4:0:0 refused, level 5.x (§21) |
| phone, hardware as declared | 0.50 | 8.2 | 1 | the same; no frame of this size decoded in hardware |

The decoders column counts the view's. The exact frame and the level decode in software on as many decoders in the
software profiles, and on 3 with a hardware view: the downloader's ceiling, `min(3, navigator.hardwareConcurrency)`
(`client/transport/downloader.js`, *source*). The level decodes a quarter of the samples: *d*_L = *d*_E ÷ 4 (*theory*, unmeasured). A frame's fixed cost 2 ms
(*assumed* from §22.4's intercepts, 1.1–2.3 ms).

### 14.2 What the model says, before any number

**The fill's boundary does not depend on the frame's size** (*derived*). With *P* megapixels a frame, the exact frame is
*c*·*P* bits and a view decode costs *β*·*P* ms, so §5's crossovers become

```
G_V = v · c ÷ β_eff        V's fill turns decode-bound above it
G_R = ℓ · c ÷ β_eff        R's fill beats V's above it          (β_eff = β ÷ decoders; Mbit/s = bit/px ÷ ms/MP × 1000)
```

*P* cancels. R's fill is also bound by its own decode, *d*_L ÷ its decoders a megapixel: when that is slower than
*β*_eff, R's fill loses at every rate and there is no *G*_R (*corrected 2026-12-06*, PREVIEW-MODEL-GENERAL-FIX, M1: the
first form compared R's wire with V's decode only). The matrix only decides **whether R exists** (shrink ≥ 2, §2); once it does, a link rate *G* above *G*_R makes
R the faster fill, below *G*_V V wins it by *ℓ* ÷ *v*, and between them R ÷ V falls from *ℓ* ÷ *v* to 1. Three inputs
set the boundary: the level's share, the exact frame's compressibility, and the view's decode rate.

**The first picture is different**: one frame on one decoder, on a fresh session, where slow start sets the wire time, not
*G* (RTT · log2(1 + bytes ÷ 12 000 B), §5). R pays one more round trip (the metadata) and *ℓ* − *v* more of the frame than V's key frame
(0.03–0.13 on 10-bit, 0.15–0.20 on 12-bit), and saves *β*_V·*P* − *β*_L·*P* of decode. So the first picture's boundary does grow with *P* and
falls with the round trip.

### 14.3 The map (theory)

**Where R exists** (*derived*, `general.txt` §Shrink). On a 1080 × 2100 phone: every vendor matrix above, narrowly
(shrink 2.16–2.61; *corrected 2026-12-06*, B2, from "every vendor's large-paddle matrix (shrink 2.22–3.08)", whose 3.08 was
Selenia's detector), and of the 20 fixtures with a known matrix only `dbts_b1` and `dbts_b_max`; the 10-bit system's 1890–1996 × 2457 volumes
miss it (1.75–1.85), and every 12-bit volume (≤ 1.70). On a 1920 × 1080 desktop: 15 of the 20 and every vendor matrix
(2.06–3.79). On 2560 × 1440: `dbts_b1`, `dbts_b_max`, `dbts_c_max` and every vendor matrix but Pristina's (1.98) and
Selenia's derived one (1.99; *corrected 2026-12-06*, B2). Level 2
(shrink ≥ 4) is reached by none.

**The fill** (*derived*, Mbit/s of one session's goodput):

| decode profile | *G*_R, 10-bit volumes | *G*_R, 12-bit volumes | below *G*_V (V decode-bound under it), V faster by *ℓ* ÷ *v* |
| --- | --- | --- | --- |
| host, before the faster pack | 45–89 | 75–120 | 24–66; ×1.22–1.95 (10-bit), ×2.35–3.96 (12-bit) |
| host, faster pack | 98–192 | 162–261 | 53–142; the same |
| phone, software (the fill, measured) | 97–190 | 160–259 | 52–141 |
| phone, software, warm | 93–183 | 154–249 | 50–136 |
| phone, hardware at level 5.0's floor | 150–295 | 248–401 | 81–218 |
| phone, hardware as declared | none: R's decode, 2.05 ÷ 3 ms/MP, is slower than V's 0.50 at any rate (*corrected 2026-12-06*, M1, from 1 093–2 152) | none (from 1 811–2 925) | 590–1 592 |

Read with the goodputs measured so far: §12's fast relay link reached 84–90 Mbit/s and its LTE form 12–21 (*measured*,
not a radio). **V's fill wins below about 100 Mbit/s on every volume and every software profile at the faster pack; R's
needs 93–192 Mbit/s of one session's goodput on a 10-bit volume and 154–261 on a 12-bit one**, and no 12-bit volume of the
fixtures gets R on a phone at all. A hardware view decode at its declared rate leaves R no fill crossover at all, R's own decode the bind (fewer than five
HTJ2K decoders; the downloader runs at most three): no link would choose R (*corrected 2026-12-06*, M1, from "would put
the boundary above a gigabit").

**The first picture** (*derived*, `dbts_b1`-sized frame, phone, software warm, R ÷ V at 5 · 10 · 20 · 50 · 100 · 200 Mbit/s):

| round trip | R ÷ V | read |
| --- | --- | --- |
| 5 ms | 1.06 · 0.93 · 0.76 · 0.52 · 0.37 · 0.29 | R from ~10 Mbit/s: V's 8.5 MP software decode is the bind |
| 20 ms | 1.07 · 0.96 · 0.80 · 0.59 · 0.59 · 0.59 | slow start caps the wire from ~50 Mbit/s |
| 60 ms | 1.12 · 1.03 · 0.88 · 0.88 · 0.88 · 0.88 | the gain shrinks to a round trip's size |
| any, hardware as declared | 1.28–1.40 | V everywhere |

On the 10-bit desktop volumes (4.6–4.9 MP) R ÷ V *first* falls to 0.85–0.94 at the host's faster pack above ~50 Mbit/s
(`dbt10_d`, 1.8 MP, stays 1.11);
on the 12-bit ones it stays 1.16–1.39 (their view is 7–12 % of the bytes against R's 27 %, and the decode saved is small).
§13.1's measured `dbts_b1` CLEAN cell (*first* 0.56) sits near the 5–20 ms rows, LTE (0.87) near the 60 ms row.

**What moves the boundary most** (*derived*, `general.txt` §Sensitivity, about `dbts_b1` on the phone's measured fill,
*G*_R 97 Mbit/s): the level's share across its range ×1.1 (92–104); the exact frame's bits a pixel across the fixtures ×2.7
(97–259); the view's decode across today's software profiles (host faster pack, phone fill, phone warm) ×1.05 (93–98).
**With the decoders usable today the content's compressibility moves it most** (bit depth and noise: 12-bit volumes
compress worse lossless, so R's prefix is more bytes while the view, cut to 10 bits, stays small); the level's share and
the view's software decode barely move it. The view's decode moves it most only once a hardware decoder is usable (§14.1:
refused today): at level 5.0's floor *G*_R reaches 150, and at the declared rate R has no crossover (R's decode bound).
*Corrected 2026-12-06* (PREVIEW-MODEL-GENERAL-FIX, B1): this paragraph first read "the view's decode across the software
profiles ×2.1 (45–93); with the hardware decoder ×11.7 (to 1 093). The view's decode rate moves it most": its 45 came from
the host's profile before the faster pack, 24.3 ms/MP with our copy inside it, which §14.1 supersedes (kept in
`general.txt`, labelled superseded: ×2.17, 45–98), and its 1 093 had no bound for R's own decode (M1).
For the first picture the round trip comes next to the decode.

### 14.4 Verdict (theory, this scope)

**§13.5's verdict generalizes.** R can win only on a frame at least twice the screen, on a session above about 100 Mbit/s
of goodput (10-bit) or 160 (12-bit), with the view decoded in software; on a phone that leaves the 10-bit large-paddle
planes on a fast Wi-Fi. Everywhere else the view gives the faster fill, by ×1.2–4. A view decoded in hardware at its declared rate removes R's region (R's own decode then binds its fill); a
faster software decoder narrows it only a little (×1.05 across today's software profiles, *corrected 2026-12-06*, B1); a link above the boundary and a slower decoder (a warm, older phone) widen it.
The first picture is closer: R saves a frame's software decode on a large frame at a short round trip (0.3–0.8 of V's time
at 5–20 ms), which is §13's one-cell ceiling seen from the inputs. **Feeds**: NOISE-Q-PREVIEW (a higher Q lowers *v*, which
lowers *G*_V and widens V's fill lead by *ℓ* ÷ *v*; *G*_R does not move with *v*); the phone round (§13.6: a frame at shrink ≥ 2 on the phone, the exact frame's bits a pixel, its software decode rate and the session's
goodput are the numbers its cell must record; the bits a pixel are the input to take over more than one volume, and the
decode rate a megapixel over more than one phone once a hardware view decoder is usable; *corrected 2026-12-06*, B1 and B2,
from "a phone at ≥ 2.2 shrink, its software decode rate and the session's goodput … the decode rate a megapixel is the one
the round should take on more than one phone").

Scope: the fixtures' 19 DBT volumes of one public dataset (three systems; shares measured on them), the vendors'
plane matrices from technical evaluations (no shares, no bits a pixel of their own; Selenia's derived from its detector area), screens from usage tables and
three phones' specifications, decode rates from one cloud host and one phone, hardware rates from a codec's declarations
only. *ℓ* per volume not measured here (one value and the 15-volume range). No reader, no radio, nothing run.

## Fixtures and limits

Three DBT volumes of one dataset and one lossy-sourced breast ultrasound clip of 512 × 512; only `dbts_b1` has frames
about two times a phone screen, and R differs from E on three (fixture, screen) cells; one level (*L* = 1) built. One
4-core cloud container, SwiftShader, headless Chromium; no phone, no GPU, no Firefox or Safari; a userspace relay at
≤ 90 Mbit/s with forms scaled from profiles, none a radio. Screens assumed (1080 × 2100, 1920 × 1080, DPR 1). V
decoded in software at full precision, not as a phone's hardware returns it. Quality by PSNR, SSIM and the noise rule
(a proxy for visibility, *theory*); no reader. LOSS runs on four cells only (§3); the timing model's lone-frame decode
and *d*_L are theory, unmeasured on any device.
