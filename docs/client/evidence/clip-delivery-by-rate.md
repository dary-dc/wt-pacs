# A clip's delivery, decided by the link's rate against its exact bytes a second

The question (`claude/reviews-2026-11-28:docs/decisions/us-dbt-carry.md` item 4, as theory to be tested): for an ultrasound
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

Commands, rows and script: [`lab/clip-switch/`](../../../lab/clip-switch/README.md).

## 3. Results, 2026-12-06 (**measured**)

**Host and fixtures.** One cloud container, 4 vCPU, 15 GB; Playwright's Chromium 158 headless, software decode; the two servers
(`series-server` at `main` `ab2cc0fb0`, release build), the static host and the browser on cores 0–2, the relay on core 3 at
`chrt -f 50`. The series by `scripts/demo-series.sh` at `main`: `uscine_crc1`–`3` exact 1 485 691, 1 786 083 and 1 979 372 bytes
(70 692–71 443 a frame), the view at Q 8 G 8 0.194–0.205 of them; `usb_cine` exact 4 995 028 bytes (78 047 a frame), its view 0.094.
*G*\* = 18.1, 18.3, 18.1 and 15.6 Mbit/s; the rates timed 7.8–36.5 Mbit/s, under the relay's 100 Mbit ceiling. `main`'s demo series
carry no clip rate (CLIP-RATE's fix is on the release branches), so *r* is the manifest's (32 and 25 frames/s); no cine was played:
the rate enters only the reading.

**Loads.** 160 timed, then the three (clip, rate) cells whose relay read `VOID` run once more (30 loads): 40 left out, all by `VOID`
(the first run's `uscine_crc1` at 0.5 and 2, `uscine_crc2` at 0.5 twice); none failed, every exact frame checked by its digest.
`uscine_crc2` at 0.5 is therefore *not known*. Rows: [`cell-2026-12-06.jsonl`](../../../lab/clip-switch/rows/cell-2026-12-06.jsonl),
[`rerun-void-2026-12-06.jsonl`](../../../lab/clip-switch/rows/rerun-void-2026-12-06.jsonl); the full table with ranges:
[`summary-2026-12-06.md`](../../../lab/clip-switch/rows/summary-2026-12-06.md).

Medians of five loads, ms from the first ask; *wait* is *T*<sub>sf</sub> − *a*<sub>0</sub>, the stalls a reader pressing play at the
first picture would sit through in all:

| clip | k | E: first · *T*<sub>sf</sub> · wait (§1 predicts) | V: first · *T*<sub>sf</sub> · wait | E's *T*<sub>sf</sub> − V's |
| --- | --: | --- | --- | --: |
| `uscine_crc1` | 0.5 | 711 · 1 142 · **427** (624) | 543 · 610 · 42 | 532 |
| | 0.8 | 625 · 658 · 33 (155) | 521 · 536 · 9 | 122 |
| | 1.25 | 588 · 594 · 0 (0) | 515 · 540 · 25 | 54 |
| | 2 | 528 · 564 · 36 (0) | 509 · 515 · 0 | 49 |
| `uscine_crc2` | 0.5 | *not known* (`VOID` twice) | | |
| | 0.8 | 627 · 689 · 61 (187) | 534 · 577 · 24 | 112 |
| | 1.25 | 585 · 593 · 0 (0) | 520 · 533 · 0 | 60 |
| | 2 | 542 · 554 · 13 (0) | 518 · 520 · 10 | 34 |
| `uscine_crc3` | 0.5 | 714 · 1 371 · **658** (842) | 546 · 595 · 50 | 776 |
| | 0.8 | 632 · 718 · 83 (210) | 551 · 551 · 9 | 167 |
| | 1.25 | 579 · 579 · 0 (0) | 522 · 527 · 0 | 52 |
| | 2 | 530 · 560 · 37 (0) | 518 · 518 · 0 | 42 |
| `usb_cine` (function check) | 0.5 | 756 · 3 116 · 2 355 (2 523) | 533 · 594 · 70 | 2 522 |
| | 0.8 | 648 · 1 177 · 533 (631) | 512 · 549 · 42 | 628 |
| | 1.25 | 590 · 590 · 0 (0) | 500 · 554 · 61 | 36 |
| | 2 | 540 · 540 · 0 (0) | 503 · 596 · 80 | −56 |

**The verdict, by the rules fixed before the run:**

1. **Above *G*\* the exact series alone plays at once: holds** on the three sound clips. At 1.25 and 2 × *G*\* E's median wait
   is 0–37 ms, under one frame (31 ms) + 50; the view's first frame comes 12–73 ms earlier, its stall-free start 34–60 ms
   earlier, and it shows no exact frame.
2. **Below *G*\* the view is needed: holds on two clips, not known on the third.** At 0.5 × *G*\* E waits 427 and 658 ms on
   `uscine_crc1` and `uscine_crc3` (65 % and 75 % of their 656 and 875 ms), the view 42 and 50 ms.
3. **The threshold where theory puts it: fails as registered, and the rows place the threshold where theory puts it.** At
   0.8 × *G*\* E waits 33, 61 and 83 ms after frame 0 where §1 predicts 155, 187 and 210 (0.2–0.4 of it). **Corrected
   2026-12-06 by the review** (US-CLIP-CELLS-REVIEW); this item first read "the exact series plays nearly stall-free already
   at 0.8 × *G*\*", "an in-flight lead", "*G*\* overstates the rate the exact series needs": the rows say otherwise (**derived**
   from the rows, script and table in `claude/work-ledger:docs/queue/US-CLIP-CELLS-REVIEW/`). Fitting each load's start
   *T*<sub>0</sub> from frames 5 onward (*a*<sub>i</sub> − (*b*<sub>0</sub> + … + *b*<sub>i</sub>) / *G*), E's *T*<sub>sf</sub>
   counted from the first ask is §1's in-order prediction at 0.5 and 0.8, within 1 % on the sound clips and 2 % on `usb_cine` (655 against 658, 684
   against 689, 712 against 718 ms at 0.8): the clip is playable no sooner than theory says. What moves is frame 0:
   about four frames share the link at once (**derived** from frame 0's lag; whether the client, the server's sending or the
   transport's stream scheduling sets that depth is not isolated), so frame 0 is ready 4.1–4.4 frame times after *T*<sub>0</sub> instead of one,
   and a wait counted from it is shorter by that delay, (lag − 1) × *b* / *G* (§1's wait less it: 29, 56 and 78 ms against the
   33, 61 and 83 measured). Frame 0 is ready about 130 ms after the in-order model would have it at 0.8, so the wait is not saved but moved before the first
   picture.
   The wait after the first picture is nil from (*N* − lag) / (*N* − 1) × *G*\*: 0.84–0.88 on these 21–28-frame clips, 0.96 on
   the 64-frame `usb_cine`, tending to *G*\* as a clip lengthens. So rule 3 fails because amending the first picture to
   *a*<sub>0</sub> also moved §1's *T*<sub>0</sub> by the in-flight delay, not because the threshold is lower.

**Scope.** Three sound grey clips of one series (liver, one scanner, 21–28 frames, 552 × 421, 32 a second) and one lossy-sourced
breast clip as a check; one host, headless software decode, a clean 19 ms link with a deep queue, no loss. Not a phone, not a lossy
or varying link, not a long clip (the in-flight lead's share shrinks with length), not the view-first-then-exact delivery (not built).
The rule's form stands (a goodput against the clip's exact bytes a second, no device table), and so does its threshold: counted
from the first ask, the exact clip's stall-free start follows §1 below *G*\* (0.5 and 0.8, within 1 % on the sound clips); above it
the start is frame 0's, later than §1 by its in-flight share (75–83 ms at 1.25 and 38–49 ms at 2 × *G*\*, medians, **derived**, the
fit less sure there since the link is not full) (item 3, corrected; the re-review's table in
`claude/work-ledger:docs/queue/US-CLIP-CELLS-FIX-REVIEW/fixcheck.out`).

## 4. The colour view's sizing (the same item's 6)

Answered since by other rows, so not measured here: COLOUR-PIXELS (`claude/work-ledger:docs/queue/COLOUR-PIXELS.md`)
read 182 clips of the public archive's 979 colour-typed ones, chosen before any pixel was read: "**Grey in truth: 0 of 182 clips, and
0 of 2 895 frames** at the pre-registered tolerance" (**measured**, one archive, no breast collection), so the grey-as-colour
shortcut applies to none of them. COLOUR-VIEW-MEASURE timed the two colour forms on the six sound colour still sets
(`claude/colour-view:lab/av1/colour-view/`), and its blind review re-derived the verdict: "rule 1 holds 6/6, rule 2 fails 6/6,
rule 3 (a fails) 6/6, rule 4 holds; *not worth building* by the pre-registered rule", the 4:2:0 form blurring coloured edges and
marks one and two pixels wide (COLOUR-VIEW-REVIEW). So *colour clips: exact only* stands, now on measurement.

## 5. For the owner, in plain words

An ultrasound clip is played, not scrolled, so the question is when it can start playing without stopping. A simple rule says:
if the link brings an exact frame's bytes faster than the clip shows frames (about 18 Mbit/s for our liver clips at 32 frames a
second), send the exact clip alone; below that, send the light preview first. I timed both deliveries on the three good clips
through an emulated link at half, 0.8, 1.25 and 2 times that rate, five loads each, interleaved. Above the rate, the exact clip
played at once from its first frame; the preview was only 30 to 60 ms quicker to a playable start and shows no exact frame, so
sending the exact clip alone costs nothing that matters. At half the rate the exact clip would stall for 0.4 to 0.7 s in total, the
preview for under 0.05 s, so the preview is needed there. At 0.8 times the rate the exact clip seemed to play almost without a stall after its first
frame; the review showed why: about four frames travel at once (which part sets that number, the page, the server or the
transport, is not known), so they share the link and the first frame arrives later, about when the fourth would have. Counted
from the moment the page asks, the clip is ready to play when the simple theory says below that rate, no sooner, and a little
later above it (about 40 to 85 ms, for the same first-frame reason); only the first picture came later, which hid part of the wait. So the rule's threshold is
right, not too cautious (this page first said "about a fifth too cautious", which was wrong). It is measured on one computer, a clean link and
three short grey liver clips, not on a phone or a breast clip. The colour half of the question was already answered by the colour
rows: no archive clip is grey in disguise, and the half-resolution colour preview blurs marks, so colour clips stay exact-only.
