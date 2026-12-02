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

**Links** (`lab/delivery/plan.mjs`'s forms, *source*; none is a radio):

| link | form | in this run |
| --- | --- | --- |
| CLEAN | 1 ms one way, 90 Mbit/s, 300 pkts | as FIT-SWITCH |
| LTE | 19 ms, 50 Mbit/s, 3 300 pkts, iid 0.1 % | as FIT-SWITCH (no blackouts) |
| LOSS | 20 ms, 20 Mbit/s, 200 pkts, Gilbert–Elliott 1 % | the lossy link |

**Cells.** Phone: the four fixtures; desktop: `dbts_b1` and `dbts_c1` only (on `dbts_a1` and `usb_cine` R is E on both
screens and the screen changes only the paint, so the desktop adds no comparison there). Six (fixture, screen) pairs × three links = 18 cells. **Order**: a Williams
square over V, V′, E, R (`lab/order.mjs`, *n* = 4, a period of 4 rounds), **8 rounds** a cell, the cells' order
rotated each round. Each row carries round, arm and predecessor. A load is capped at 90 s, kept with `capped: true`.

**Clocks**, all from navigation, so the extra metadata round trip `level` and `exact` take before the dial is counted
against them as a reader would pay it (round 2's finding that the page's own clock starts late does not touch a
paired ratio on one clock; both clocks recorded, as FIT-SWITCH's rows do):

* **first**: the first frame painted;
* **viewable**: every frame of the memory window (256 MiB: `dbts_b1` 15–16 of 50) painted at least once, in any form
  (view, level or whole) — *new*: R's FIT-SWITCH fill ended on the wholes, not on the previews;
* **exact**: every frame of the window whole and digest-checked (E, R); V records none;
* **bytes**: received on each session, and dial → last byte.

Per load also: decoder routes, errors, CPU per core at 1 s (the relay's core over 95 % for 3 s or more marks the load
`saturated`, counted apart and reported, never dropped silently).

**Before any counted row** (calibration, not counted, its output pushed first): each series' bytes and, for V, the
bytes up to the end of frame 0's group's keyframe (*k*_V); for R, the level-1 prefixes' share *ℓ* on `dbts_b1` and
`dbts_c1`; one E load a cell to read the relay's start cost *C* and goodput *G* (dial → last byte); `predict.mjs`
writes the §5 predictions from them and is not changed after.

**Budget** (*derived* from FIT-SWITCH's medians): about 2 h of loads; LTE and LOSS E fills dominate.

## 4 · Quality, offline

`lab/resolution-preview/quality.py` extended. Deterministic, so not interleaved; every frame of every fixture, both
screens.

**Pictures.** R: `ll.py`'s clamped 5/3 low band at level 1, which `client/decode/level.test.mjs` shows the product's
decoder equals (FIT-SWITCH, *measured*). V: the view decoded in software (dav1d) at its own depth; a phone's hardware
returns 8-bit RGBA (`phone-decode-route.md` §3, *measured*), which this does not model. W: the exact frame.
S (`dbts_b1` desktop only, lab only): level 2 (640 × 832) placed up to the screen.

**Two placements**, each applied alike to the arm and to W:

* **P**, the painter as built: bilinear at pixel centres, `gl.LINEAR`, no mipmaps (`client/paint/paint-worker.js`
  line 114; `quality.py`'s `placed`). The brief's reference: what the reader sees.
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
  placement weights four samples, which averages an uncorrelated coding error to about 4/9 of its variance (+3.5 dB),
  so V under P sits at or above the quality study's full-size Q 8 reading (52.05 dB all-sample), while R's difference from P is the noise and detail P keeps by
  aliasing and the low band removed. Refuted if V − R < 4 dB on either screen.
* **Q3** (theory): V's e_N ÷ σ under P is within ±15 % of its own full-size value (placement scales a white error
  and a white noise alike); R's stays above 1.03 under P (Q1).
* **Q4** (theory): under M, R's PSNR rises by ≥ 3 dB over its P value and its e_N ÷ σ falls, on every R cell; V's moves
  by less than R's. If so, most of R's Q1 gap is the painter's, not the preview's (the painter then also aliases the
  exact frame itself: §8).
* **Q5** (theory): on `usb_cine` (enlarged, never R) V against W is its full-size PSNR within 1 dB under either
  placement (enlargement interpolates, it averages little); E is W.

**Timing**, as paired ratios (arm ÷ V, the round's pair), median and range over 8 rounds:

* **T1** (derived from FIT-SWITCH *measured*, same harness and host class): `dbts_b1` phone **first**, R ÷ V
  ≤ 0.85 on CLEAN (measured ×0.59 [0.46–0.77]) and 0.80–1.00 on LTE (measured ×0.92 [0.86–0.96]).
* **T2** (derived, same source): where R falls back (`dbts_a1`, `dbts_c1` phone), R ÷ E within V′ ÷ V's range; E ÷ V
  first ×0.9–1.25 on CLEAN, ×1.2–1.6 on LTE (measured ×1.04–1.10 and ×1.32–1.39).
* **T3** (theory, the calibration's *k*_V, *ℓ*, *C*, *G*): on LOSS, **first** ≈ *C* + 8·bytes before the first
  paint ÷ *G* + one decode; R ÷ V < 1 on `dbts_b1` if and only if *ℓ* · 2.148 MB (0.58 MB, *derived*) < *k*_V.
* **T4** (derived from `link-profiles.md` §5 on `claude/link-profiles-map`: *v* 0.2161, *ℓ* 0.271, the cloud host's
  *d*_V 103.6 ms, *d*_E 23.1 ms, *d*_L = *d*_E ÷ 4 *theory*): **viewable** on `dbts_b1`, R ÷ V ≈ 0.5 on CLEAN (V
  decode-bound: 16 × 103.6 ms against R's level bytes at 90 Mbit/s) and ≈ *ℓ* ÷ *v* = **1.25, V faster**, on LTE and
  LOSS (both wire-bound below *G*_R = 45 Mbit/s on this host). This is the rule's weak point (§6). It assumes the fill
  asks the window's prefixes before their rests (the level series' order, entries below *F* first); if the run shows
  them interleaved, R's viewable is E's and T4 is read so.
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
| the rule (R by geometry) | shrink ≥ 2 | fast links: first and viewable (T1, T4 CLEAN); always ends exact | slow links: V shows the whole window sooner by *v* ÷ *ℓ* (T4) |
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
3. **The rule** is kept as Friday's R setting if (1) holds; if T4 holds as predicted (V viewable sooner on LTE and
   LOSS), the recommendation for next week is the geometry-and-link rule of §6, measured on a phone; if (1) fails, the
   recommendation is V where R would apply, until a phone says otherwise.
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

None.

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

## Fixtures and limits

Three DBT volumes of one dataset and one lossy-sourced breast ultrasound clip of 512 × 512; only `dbts_b1` has frames
about two times a phone screen, and R differs from E on three (fixture, screen) cells; one level (*L* = 1) built. One
4-core cloud container, SwiftShader, headless Chromium; no phone, no GPU, no Firefox or Safari; a userspace relay at
≤ 90 Mbit/s with forms scaled from profiles, none a radio. Screens assumed (1080 × 2100, 1920 × 1080, DPR 1). V
decoded in software at full precision, not as a phone's hardware returns it. Quality by PSNR, SSIM and the noise rule
(a proxy for visibility, *theory*); no reader.
