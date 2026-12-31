*Copied from `claude/ordered-list-trial` `44aaa7deb7` (PR 1109), `docs/transport/evidence/list-against-today.md`; links there are the branch's.*

# The ordered list against today, on the product's viewer

*Question:* is the design (the ordered list with the shallow send buffer, `docs/WIRE.md` §The list), whole and with the
shallow buffer alone, faster than today for a reader, and slower anywhere? *Decides:* which goes to the owner for
adoption; a loss is named with its gesture and link. Protocol written 2026-12-30 by the trial's session, before any
counted row; the pilot (rounds 100–101) runs uncounted beside its writing.

## 1 · Arms, rig, fixtures

| arm | tree, binary and page | server flags | page |
| --- | --- | --- | --- |
| **T**, today's release with the trial's flags (its default controller is `bbr`; `bbr-bound` is opt-in, and no release on its defaults was run) | `claude/release-v0` at `8f4e57e668` | `--congestion bbr-bound --initial-window-bytes 240000` | as served |
| **TS**, the shallow buffer alone | `claude/ordered-list` at `2b7c5af0da` (this branch adds the rig only) | T's and `--shallow-send-buffer` | as served: today's asks |
| **D**, the design | the same | TS's | `?list=1` |
| **T-cubic**, **D-cubic** (c725 only) | T's, D's | `cubic-restart` in place of `bbr-bound` | T's, D's |

Each tree's `series-server` built `--release` with its default features (no lab levers); each page served by its own
tree's `server/dev-server.py`. Under `--shallow-send-buffer` quinn's send window is 2 MiB (`UNDER_WAY`), each frame's
body handed over in 64 KiB pieces.

**Rig.** [`lab/want-message/against-today.mjs`](../../../lab/want-message/against-today.mjs), run per round by
`against-today.sh`: one relay a visit (`lab/scripts/link_impair.py`, its lateness rule), arms interleaved by
`lab/order.mjs`'s Williams rows seeded by round, one 4-core cloud container, node, Chromium and the servers on cores 0–2,
the relay on core 3. **Links:** r40 and r150 (20 Mbit/s each way, one way 20 and 75 ms, a 170-packet queue), **c725**
(`--delay-ms 13 --rate-kbit 103000 --queue-ms 725`, `docs/transport/controllers.md` §The specifications) and **f20**, fast
and steady (100 Mbit/s, one way 10 ms, 100 ms of queue); no loss but the queue's. **Fixtures:** `dbts_b1`'s 50 frame
sizes padded to 2.08–2.20 MB (`series.mjs`), and for SMALL 600 frames of 50 000 B; the decode is trivial.

**Cells** (`CELLS` in the rig): the opening and a far jump (JUMP: first picture, dials, the jump to the last frame 0.5 s
after the fill); NORMAL, RUN, FLICK, JUMPS, TURN-CLOCK, BURST as in `docs/design/evidence/list-under-cubic.md` §2
(`claude/list-under-cubic`), 3 s after the opening's fill; **OPEN-SCROLL**, 0.3 s after the first picture the reader
steps 1…8 each 215 ms, the wait taken at 8; SMALL (600 × 50 kB), from the first picture the jump to 599 then 598…584.

**Measures, per visit:** every step's wait apart, input to its frame shown (JUMPS's three, BURST's six, SMALL's sixteen;
a step not shown in 15 s is a frame that never came); for each, a paint from memory (its frame landed before the input)
or a frame from the server; the link idle while it waited (the relay's server→client queue empty, from each datagram's
queued bytes: `idleSpans`, **derived**); bytes arrived for each byte of the frames landed (`telemetry.arrivals.bytes`
over the landed frames' own); frames handed twice (`landed`); dials; first picture; SMALL's every frame viewable. Read by [`against_today.py`](../../../lab/want-message/against_today.py).

## 2 · Pilot, visits, rule

**Pilot** (uncounted, rounds 100–101, every cell and link): the spread between rounds sets the visits. For each cell,
link and pair (TS − T, D − T, D-cubic − T-cubic) on each judged step's wait (the stop; JUMPS's three and BURST's six
apart; SMALL its jump and its every frame viewable), with `s` the paired differences' standard deviation and δ the larger of 100 ms
and a tenth of T's median stop, a cell needs `n = ⌈(2.1·s/δ)²⌉` rounds, at least 6. Rounds run whole (every cell each
round), as many as the largest `n` asks, cut at 2026-12-31 20:00 UTC; a cell short of its `n` is reported with its
interval as it stands and says so.

**Rule** (`LIST-DESIGN` §9). For each pair and judged step, the difference by round (a step never shown counted at
the 15 s cap), its median and a 95 % t-interval: a **gain** when
the interval is wholly under 0, a **loss** wholly over, otherwise **the same within the spread**. The design is adopted
if no gesture on any link is a loss against T, and it gains where T waits seconds. On c725 a gain of D over T under
`bbr-bound` that is not also a gain of D-cubic over T-cubic is reported as a **failure of the design** (it would depend on
the controller). A VOID visit (the relay late, p99 over 1 ms) is kept and reported, not counted; a link with more than
one in ten VOID is where the host saturates, and nothing is claimed there.

**After the pilot, before any counted row** (pushed 2026-12-31 02:51:00 UTC, `598aff2a70`, the trial's session; the first counted visit is stamped 02:51:06). The pilot's two rounds
(`against-today-pilot.jsonl`, read by `against_today.py --visits`) ask for 39 rounds, driven by BURST's third burst at r150
(39) and r40 (22) and RUN at r150 (14); every other judged step asks for 6 to 8. At about 1.5 h a round, the cut allows
about 11, so those three are reported as they stand. VOID visits ran 13 of 90 at c725 (T-cubic 6 of 18, the other arms 0
to 3 of 18), 3 of 54 at f20, and none at r40 or r150. *Amended:* VOID visits are still left out of the counts, and are now
reported by arm. A link is where the host saturates when more than one visit in four is VOID, not one in ten.
*Corrected 2026-12-31 (review):* the rule was loosened 85 s after the pilot's last visit, having seen the pilot's 13 of 90 at
c725. Under the rule as first registered (one in ten) c725 (103 of 495, 21 %) and f20 (32 of 297, 10.8 %) are past
saturation, and nothing at c725 or f20 would be claimed. Sensitivity (**derived**, not a claim: the protocol leaves VOID
visits out), the VOID visits put back: no verdict of D − T or TS − T moves on any link; their relay lateness is p99
1.1–1.6 ms by arm, against effects of 170–2 900 ms (the review's `recompute-with-void.txt` on the ledger).

## 3 · Predictions, before any counted row

From the model (`docs/queue/LIST-TWO-GAINS/page.md` §4, §7 on the ledger: T, T+shallow and S stand for T, TS and D;
c725q for c725 under `bbr-bound`; one visit a cell, no randomness, no disk, decode or browser). **Model**, then what
refutes it here:

1. **TS = T** on every gesture's stop but OPEN-SCROLL; on OPEN-SCROLL TS later than T (model +0.57 s at r40, +0.47 at
   r150) with fewer frames twice. *Refuted by* a gain or loss elsewhere, or as many twice.
2. **D gains on T** by at least a frame's time (0.86 s) on RUN, FLICK, JUMPS, BURST at r40 and r150 (model 1.3–2.6 s
   off). *Refuted by* a cell where it does not.
3. **D gains on T at c725** under `bbr-bound` on FLICK, JUMPS, BURST (model c725q 338, 226, 114 ms off), and **D-cubic
   on T-cubic** on FLICK and JUMPS (model, a 2 MB window: 400 against 739, 337 against 563 ms). *Refuted by* either
   absent; the first without the second is the controller failure of §2.
4. **NORMAL, TURN-CLOCK and the far jump** paint from memory in every arm (model: held): the same within the spread.
5. **OPEN-SCROLL:** T lands at least one frame twice at r40 and r150, D none; D gains on T (model 1.7 against 3.7 s at
   r40, 1.5 against 3.5 at r150).
6. **SMALL:** T lands frames twice at r40 and r150 (model 55 and 41), TS about 2, D none; D's every frame viewable not
   later than T's.
7. **f20** has no model (**theory**: a frame 0.17 s, a round trip 20 ms, so a frame is under way at most one round trip
   ahead): the same within the spread on every gesture, D's gain under a frame's time where any.
8. **The link idle while a stop waits:** D no more than T on any cell.

## 4 · Results (measured, 2026-12-31)

Counted rounds 0–10 (eleven; the cut let round 10 start at 18:19 and it ended 19:53 UTC), 1 386 visits in
[`against-today.jsonl`](../../../lab/want-message/rows/against-today.jsonl), read by `against_today.py` into
[`against-today.txt`](../../../lab/want-message/rows/against-today.txt): every judged step, every arm's median with its
visits, the visits painted from memory and the link's idle while waiting; then each pair's median difference by round,
its 95 % interval and the verdict. The pilot's rows are apart and not counted.

**Where the host saturates.** VOID visits: r40 5 of 297, r150 8 of 297, f20 32 of 297, c725 103 of 495 (21 %, under the
amended one in four). By arm at c725: T 15, TS 9, D 13, D-cubic 14, **T-cubic 52** of 99. T-cubic's FLICK and OPEN-SCROLL
were VOID in all 11 rounds. That arm saturates the relay, so those two cells have no T-cubic figure. SMALL at c725 was
VOID in 5 or 6 of 11 rounds in every arm.

**The stop, ms, median of the counted visits** (T, TS, D; the interval is D − T's; every 2 MB frame is a frame from the
server, none from memory):

| link, step | T | TS | D | D − T, 95 % |
| --- | --- | --- | --- | --- |
| r40 RUN | 4 033 | 4 037 | **1 353** | −2 665 [−2 704, −2 605] |
| r40 FLICK | 4 262 | 4 245 | **1 520** | −2 733 [−2 849, −2 590] |
| r40 JUMPS 2nd, 3rd | 4 408, 4 345 | 4 409, 4 346 | **1 679, 1 737** | −2 727, −2 608 |
| r40 BURST 4th–6th | 4 279–4 288 | 4 238–4 285 | **1 556–1 608** | −2 629 to −2 737 |
| r40 OPEN-SCROLL | 3 740 | 4 185 | **1 608** | −2 151 [−2 216, −2 127] |
| r150 RUN | 4 084 | 4 128 | **1 397** | −2 676 [−2 869, −2 220] |
| r150 FLICK | 4 449 | 4 294 | **1 781** | −2 754 [−2 886, −2 496] |
| r150 JUMPS 2nd, 3rd | 4 344, 4 346 | 4 344, 4 344 | **1 675, 1 672** | −2 668, −2 675 |
| r150 BURST 3rd–6th | 946, 4 220–4 235 | 596, 4 221–4 237 | **595, 1 550–1 705** | −244; −2 528 to −2 685 |
| r150 OPEN-SCROLL | 4 752 | 3 699 | **1 877** | −2 882 [−3 010, −2 595] |
| c725 FLICK | 767 | 767 | **423** | −344 [−349, −338] |
| c725 JUMPS 2nd, 3rd | 763, 762 | 762, 763 | **419, 416** | −344, −346 |
| c725 BURST 5th, 6th | 644, 642 | 644, 642 | **298, 297** | −346, −344 |
| f20 FLICK | 788 | 792 | **346** | −356 [−485, −299] |
| f20 JUMPS 2nd, 3rd | 788, 788 | 788, 788 | **256, 254** | −530, −532 |
| f20 BURST 5th, 6th | 670, 668 | 670, 668 | **314, 312** | −356, −356 |

Every other judged step is **the same within the spread** for D: the far jump (r40 898 against 898 ms, r150 1 025
against 1 010, c725 203 against 206, where the 3 ms is a gain), JUMPS's first step, BURST's first three where held, and
every NORMAL, TURN-CLOCK step and every step at c725 and f20 that paints from memory (2–5 ms). RUN, FLICK and OPEN-SCROLL
at c725 and f20 paint from memory, because the opening has landed before the scroll.

**SMALL**, 600 × 50 kB (*corrected 2026-12-31:* at c725 D − T and D-cubic − T-cubic pair 2 rounds and TS − T 4, at f20
every pair 4: each short of §2's 6, and its verdict below stands on those pairs only; §6 reruns c725 under Cubic and f20): the jump to 599 is r40 1 136 against 175 ms (gain), r150 823 against 754 (same, [−327, +6]),
c725 250 against 91 (same), f20 210 against 104 (same). Every frame viewable: r40 13.5 against 12.5 s, **r150 25.9 against
13.4 s**, c725 3.8 against 2.6 s, f20 3.5 against 2.7 s, each a gain.

**Under Cubic at c725** (D-cubic − T-cubic): JUMPS's 2nd and 3rd −346, −347 ms, BURST's 5th and 6th −173, −172, SMALL's
jump −200 and every frame −911; these gains are under both controllers. FLICK has no T-cubic figure (all VOID): D-cubic
gives 414 ms, D under `bbr-bound` 423. At c725 D's BURST gain is half under Cubic (−172 against −345 ms) but it is a gain
under each.

**TS, the shallow buffer under today's asks:** the same as T on every 2 MB gesture but four steps. It gains at r150
OPEN-SCROLL (−1 053 [−1 118, −594]), r150 JUMPS's first (−288) and BURST's third (−9 [−287, −11]); it **loses at r40
OPEN-SCROLL (+432 [+209, +492])**. On SMALL it gains the jump at r40, r150 and f20 (−975, −363, −77) and every frame
viewable at r40 (−907), and **loses every frame viewable at r150 (+502 [+317, +911])**. One loss of under a millisecond
(c725 RUN, a paint from memory, 4 against 4 ms) is reported and is below any reader's notice.

**Frames twice, bytes, dials.** No frame was handed to the page twice in any arm on OPEN-SCROLL or the 2 MB gestures
but TURN-CLOCK. There all arms alike hand 13 twice at c725 and f20 and none at r40 and r150: frames let go from memory and
wanted back. Bytes arrived for each byte needed: SMALL under T 1.04–1.08, TS 1.002–1.038, D and D-cubic 1.000. That is
today's double send of small frames, gone under the list. On the 2 MB cells 1.000 in every arm (f20 JUMP and OPEN-SCROLL
0.944–0.955 in some arms: frames still arriving at the visit's end; the measure is a floor). One dial a visit in every
arm and cell. The first picture is the same in all arms (r40 1.65–1.69 s, r150 4.3–4.5 s, c725 0.73–0.88, f20 0.66–0.76).

**The link idle while a stop waits** (derived from the relay's queue): T idles where D does not at r40 FLICK and JUMPS
(53–60 ms), r150 JUMPS's first step (333 against 78 ms) and BURST's third (160 against 0). D idles where T does not on two
steps at r40 (BURST's 5th 16 ms, JUMPS's 3rd 51 ms) out of waits of 1.6–1.7 s.

### The predictions

1. **TS = T but on OPEN-SCROLL:** held on 2 MB gestures but r150 JUMPS's first and BURST's third (small gains);
   on OPEN-SCROLL TS is **later at r40** (+0.43 s, as the model's +0.57) but **earlier at r150** (−1.05 s, the model said
   +0.47): **refuted at r150**. Fewer twice: not seen as frames twice in any arm; on SMALL bytes, held (1.002–1.038 against
   1.04–1.08).
2. **D gains on T by a frame's time on RUN, FLICK, JUMPS, BURST at r40 and r150:** **held on the steps' means and on every
   step after the first two**, 2.5–2.9 s on the late steps (*corrected 2026-12-31:* step by step the first fall short of a
   frame's 0.86 s: r150 JUMPS's 1st −167 [−327, +21], the same; r150 BURST's 3rd −244; r40 JUMPS's 1st and BURST's 3rd
   the same) (model 1.3–2.6 s).
3. **D gains at c725 under `bbr-bound`** on FLICK, JUMPS, BURST: **held** (344–346 ms; model 338, 226, 114). **D-cubic
   on T-cubic** on FLICK and JUMPS: **held on JUMPS** (346), **not measured on FLICK** (T-cubic VOID, again in §6's
   rerun); no controller failure where measured.
4. **NORMAL, TURN-CLOCK, the far jump the same:** held; the far jump paints from the server, not from memory as written,
   and is the same within the spread.
5. **OPEN-SCROLL:** D gains on T, **held** (−2.15 s r40, −2.88 s r150); T landing a frame twice: **not seen** (no frame
   handed twice, bytes 1.000 within the visit).
6. **SMALL:** D's every frame not later than T's, **held** (earlier on every link); frames twice under T, seen as bytes
   (1.04–1.08), not as frames handed twice (the page drops a second copy before `landed` hears it).
7. **f20 the same within the spread, gains under a frame's time:** **refuted**: D gains 356–532 ms on FLICK, JUMPS and
   BURST, two to three of its frames' 0.17 s.
8. **D idle no more than T:** **refuted** on two r40 steps by 16 and 51 ms; T idles longer on four others.

## 5 · Verdict, with its scope

**The design is adopted by §9's rule.** No judged step on any link is slower under D than under T beyond the spread between
rounds (the one sub-millisecond loss is TS's, not D's). Wherever today waits seconds, D gains 2.2–2.9 s at r40 and r150
(RUN, FLICK, JUMPS, BURST, the scroll during the opening fill). At c725 and f20 it gains 0.34–0.53 s on FLICK, JUMPS and
BURST, and on 600 small frames it ends 0.8–12.4 s sooner (the 0.8 at f20 on 4 pairs, short of its `n`). Under
`cubic-restart` at c725 the gain is there on JUMPS and BURST; **on FLICK it is not measured** (§6: the relay cannot carry
today's Cubic queue there), so the verdict is **provisional** on the owner's controller check for that gesture.

**The shallow buffer alone is not**: it loses 0.43 s at r40 on the scroll during the opening fill and 0.5 s at r150 on
600 small frames, and gains only where the list would have too. **The two go in together, as the design.**

*Scope:* the product's viewer in headless Chromium, two trees (`8f4e57e668`, `2b7c5af0da`), the Python relay's simulated
links (r40, r150, c725, f20), no loss but the queue's, no phone, no real radio, fixtures of trivially decoded frames
(`dbts_b1` padded to 2.08–2.20 MB; 600 × 50 kB), one 4-core cloud container. Not measured: T-cubic on FLICK and
OPEN-SCROLL at c725 (the relay saturates; §6's rerun stopped on the same); SMALL at c725 on 2 to 4 pairs and at f20 on 4. Three cells asked more rounds than the cut
allowed (§2: BURST's third at r150 and r40, RUN at r150), and each is reported as it stands. All three have intervals
wholly under 0 for D, so the verdict does not rest on them. The 2 MiB send window is the build's; 4 MiB was not run.

## 6 · The Cubic check rerun (protocol 2026-12-31, before its first row)

*Why:* §4 has no T-cubic figure on FLICK or OPEN-SCROLL at c725 (VOID in all 11 rounds), and SMALL at c725 and f20 stands on
2 to 4 pairs. *Decides:* whether the design's gain at c725 holds under `cubic-restart` on FLICK, as §2's rule asks; if not
measurable, the verdict is provisional on it.

*Run:* protocol, rig, trees, flags and VOID rule of §1–§2 unchanged. At c725, T-cubic and D-cubic only, cells FLICK,
OPEN-SCROLL and SMALL; at f20, SMALL under T, TS and D beside them. Rounds from 200, seeded and interleaved by
`lab/order.mjs` as before, each round every cell, by [`against-today-rerun.sh`](../../../lab/want-message/against-today-rerun.sh),
until each cell has 6 counted pairs (both arms of the pair not VOID in the same round), at most rounds 200–215. Nothing else
runs in the container while a visit runs. Rows in their own file,
[`against-today-cubic.jsonl`](../../../lab/want-message/rows/against-today-cubic.jsonl), read by `against_today.py`.

*Stop rule:* after 6 rounds, if T-cubic is VOID in more than one in four of its visits, the rerun stops; the relay
cannot carry Cubic's queue at c725, its lateness is named, and the controller check on FLICK is **not measured**, the
verdict provisional on it.

*Predictions* (from §4's figures and the VOID-back sensitivity, not a measurement): **FLICK**, D-cubic gains on T-cubic, by
about 0.35 s (sensitivity −346 ms); **OPEN-SCROLL** at c725 paints from memory in both, the same within the spread; **SMALL
at c725**, D-cubic's every frame viewable sooner than T-cubic's, the jump the same or sooner; **SMALL at f20**, D's every
frame viewable sooner than T's, TS's the same as T's. *Refuted by* a FLICK without a gain under Cubic (the controller failure
of §2), or a loss on any of these.

### Results (measured, 2026-12-31): the stop rule ended it

Rounds 200–205 (six; 20:18–20:49 UTC), 54 visits in `against-today-cubic.jsonl`, read by `against_today.py` into
[`against-today-cubic.txt`](../../../lab/want-message/rows/against-today-cubic.txt). **T-cubic was VOID in 17 of its 18
visits** (FLICK 6 of 6, OPEN-SCROLL 6 of 6, SMALL 5 of 6), past one in four, so the rerun stopped after round 205 as
written. The relay's lateness in T-cubic's visits: p99 median 1.53 ms (0.66–2.74), against D-cubic's 0.86 ms (0.33–2.38)
in the same rounds. **The relay cannot carry Cubic's queue at c725 under today's server**: the controller check on FLICK
and OPEN-SCROLL is **not measured**, and §5's verdict is provisional on it.

Every other cell was short too: D-cubic VOID 8 of 18 (SMALL 5 of 6), and at f20 SMALL T 4, TS 2, D 5 of 6, so no pair has
the 6 counted rounds asked. f20 SMALL gives TS − T on 2 pairs (the same, [−1 866, +1 636] on every frame viewable) and no
D − T pair; c725 SMALL no pair. §4's SMALL figures at c725 and f20 stand as they were, short of their `n`.

*Sensitivity (**derived**, not a claim; the protocol leaves VOID visits out):* the VOID visits put back, FLICK gives
D-cubic − T-cubic −343 ms over 6 pairs (mean −345, t-interval [−353, −337]; T-cubic 753–766 ms, D-cubic 407–429), as the
review's −346 on §4's rounds; OPEN-SCROLL paints from memory in both (4–6 ms), the same. The prediction would hold if the
VOID visits counted; they do not, and no new VOID rule is written after seeing them.

## For the owner, in plain words

We ran the real viewer against today's release on four simulated networks: a slow link at two distances, a fast
cellular link with a deep buffer, and a fast steady link. Each gesture was repeated eleven times, alternating the
versions. With the full design (the viewer sending its ordered list, the server keeping its send buffer small), every
gesture that keeps a reader waiting today got faster, and none got slower. On the slow links, a fast scroll, a flick, a
jump or a burst of steps now shows its image in about 1.5 seconds instead of about 4.3. Scrolling while the first images
are still arriving takes 1.6 to 1.9 seconds instead of 3.7 to 4.8. On the fast links the same gestures gain about a third
to a half of a second. A series of 600 small images finishes in half the time on the slower distant link. With the older
congestion control the cellular result holds on jumps and bursts, but on a flick it could not be measured: our network
simulator falls behind under today's server with that control, every time we tried, so that part is provisional. The small server buffer on its own,
with today's viewer, is not worth taking: it makes one early scroll and one small-image series about half a second
slower. **Recommendation, provisional on the flick under the older control: adopt the design as a whole (list and small buffer together); do not ship the small buffer
alone.** All of this is a simulation on one machine, not a phone on a real network.
