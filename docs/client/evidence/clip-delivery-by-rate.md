# A clip's delivery, decided by the link's rate against its exact bytes a second

The question (`docs/decisions/us-dbt-carry.md` item 4 on `claude/reviews-2026-11-28`, as theory to be tested): for an ultrasound
clip, does one rule pick the delivery with no device table, **the exact series alone where the goodput *G* is at least an exact
frame's bytes times the clip's rate, *G*\* = *b*<sub>E</sub> × *r*, and the view first below it**? A clip is played, not scrolled, so
the time that matters is **the time to stall-free play**: the earliest moment from which the clip plays at its own rate with every
frame already decoded when its turn comes (the same item's 5). Every line is labelled **source**, **theory**, **derived** or
**measured**.

## 1. Theory (written 2026-12-06, before any run)

A clip of *N* frames at *r* frames a second, frames delivered in order over a link of goodput *G*, frame *i* ready at *a*<sub>i</sub>
(from the page's first ask). Playing from *t* needs *a*<sub>i</sub> ≤ *t* + *i* / *r* for every *i*, so

  *T*<sub>sf</sub> = max<sub>i</sub> ( *a*<sub>i</sub> − *i* / *r* ).

With a fixed start cost *T*<sub>0</sub> (the session's dial and the first ask's round trip) and *a*<sub>i</sub> ≈ *T*<sub>0</sub> +
(*i* + 1) *b* / *G* for frames of *b* bytes, the maximum sits at the first frame when *b* / *G* ≤ 1 / *r* and at the last otherwise
(**derived**):

  *T*<sub>sf</sub> ≈ *T*<sub>0</sub> + *b* / *G*                                    where *G* ≥ *b* × *r*
  *T*<sub>sf</sub> ≈ *T*<sub>0</sub> + *b* / *G* + (*N* − 1) ( *b* / *G* − 1 / *r* )     where *G* < *b* × *r*

So above *G*\* = *b*<sub>E</sub> × *r* the exact series plays stall-free one exact frame after the start, and the view (*b*<sub>V</sub>
< *b*<sub>E</sub>) can only gain (*b*<sub>E</sub> − *b*<sub>V</sub>) / *G*, under one frame time; below it the exact series' wait grows
with the clip's length, while the view stays stall-free down to *b*<sub>V</sub> × *r* (**theory**). The model leaves out the
transport's ramp (the initial window and slow start), the decode (0.6–1.2 ms a 512² grey frame, **derived on theory** in
`us-dbt-carry.md` §4.1) and any frame out of order.

**What is built** (**source**, `client/README.md` §Deliveries): `?delivery=exact` fetches the exact series whole; `?delivery=view`
(the default) fills the AV1 view and asks an exact frame only on request. *The view first with the whole exact clip behind it,
unasked* (option U2 of `us-dbt-carry.md` §3) is **not built**, so this cell times the rule's two sides as they exist: exact alone,
and the view alone. What the view-first side would add, the exact clip after the view's fill, is the exact arm's fill time started
later by the view's (**theory**, not timed here).

## 2. Protocol (pre-registered 2026-12-06 by row US-CLIP-CELLS, before any load was timed)

**Fixtures.** `uscine_crc1`–`3` (sound; grey liver B-mode, one patient, one scanner, 552 × 421, 8-bit, 21, 25 and 28 frames at 32 a
second, [`../../FIXTURES.md`](../../FIXTURES.md)); `usb_cine` (lossy-sourced, an MPEG-4 file's first 64 frames at 25 a second,
512², breast) as a **function check only**: its numbers enter no verdict. Each made by `scripts/demo-series.sh` as the product makes
it: the exact HTJ2K series, and the view at Q 8 G 8 (4:0:0). No breast clip stored without loss exists here: a verdict claims
these clips' sizes and rates, not ultrasound in general.

**The link.** `lab/scripts/link_impair.py` in front of both series' UDP and the page's TCP: 19 ms one way, a 3 300-packet queue, no
loss (the LTE form of `client/README.md`'s *Deliveries, timed* without its 0.1 % loss, so the rate alone moves), at four rates per
clip, **k × *G*\*** with *k* in 0.5, 0.8, 1.25, 2 and *G*\* = the exact series' mean frame bytes (its bundle's frame table) × the
clip's rate × 8.

**Arms and order.** `E` = `?delivery=exact`, `V` = `?delivery=view`, each load a fresh headless Chromium context (Playwright's
build, software decode) at 1080 × 2100, `?check=1` so the lab's check reads the store once the fill is whole. Five rounds a (clip,
rate), the arms in ABBA order across rounds. The relay on core 3, everything else on cores 0–2.

**Read.** From the controller's store, each frame's `arrived` (decoded and stored), less the controller's `issuedAt` (the first
ask): *a*<sub>i</sub>. Per load: *T*<sub>sf</sub> by §1's maximum with *r* the metadata's `cineRate`; the first picture
(`firstShownMs`) and the fill (`fillMs`), the product's own; the **wait after the first picture**, *T*<sub>sf</sub> − first picture
(what a reader pressing play at once would wait in stalls, in total, **derived**); and §1's prediction for the same load from the
series' frame bytes and the link's rate (with *T*<sub>0</sub> taken as the load's own first picture less *b* / *G*).

**Verdict rules, fixed now.**

1. **The rule holds above *G*\*** if, at *k* = 1.25 and 2 on each sound clip, `E`'s median wait after the first picture is at most
   1 / *r* + 50 ms (the clip plays once its first exact frame is shown).
2. **The rule is needed below *G*\*** if, at *k* = 0.5 on each sound clip, `E`'s median wait after the first picture is at least a
   quarter of the clip's duration while `V`'s meets rule 1's bound.
3. **The threshold sits where theory puts it** if at *k* = 0.8 `E`'s median wait lies within ±30 % of §1's prediction.
4. A load whose relay prints `VOID`, whose fill is not whole, or whose frames fail their digest is left out and counted; a cell
   with fewer than three loads left an arm says *not known*.
5. Nothing is claimed past 45 Mbit/s or on a phone: one 4-core cloud host, a userspace relay
   ([`../../rig-limits.md`](../../rig-limits.md) §3), headless software decode.

**Amended 2026-12-06, after a dry run of 8 loads on `uscine_crc1` and before the timed run** (its rows are not counted): the
controller's `firstShownMs` counts exact frames only, so the view arm has none; **the first picture is frame 0's ready time
*a*<sub>0</sub> in both arms**, and the wait after it is *T*<sub>sf</sub> − *a*<sub>0</sub>. The relay runs at `chrt -f 50`, as
`lab/window-v0/jump.mjs` runs it (one dry (clip, rate) read `VOID` at p99 1.15 ms without it). The dry run also showed frame 1
ready before frame 0 in both arms: the downloader keeps several frames in flight, which §1's in-order model does not; rule 3 tests
how much that moves the threshold.

Commands, rows and script: [`lab/clip-switch/`](../../lab/clip-switch/README.md).
