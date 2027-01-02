*Copied from `claude/ordered-list-only-trial` `382e57a91e` (PR 1114), `docs/transport/evidence/lists-only-against-today.md`, corrected in place 2027-01-02 by ORDERED-LIST-ONLY-TRIAL-FIX and ORDERED-LIST-ONLY-TRIAL-FIX-2 (first copied at `25abf4bb7f`); links there are the branch's.*

# Lists only against today, on the product's viewer

*Question, one:* does the version with lists only (`docs/WIRE.md` §The list: the list is the only message that asks for
frames) keep the gains the first trial measured against today (`docs/transport/evidence/list-against-today.md` on
`claude/ordered-list-trial`, `44aaa7deb7`, §4), and does a send window W of 6 MiB cost any of them against 2 MiB, the
first trial's? Protocol written 2027-01-01 by the trial's session before any counted row; the host check and the pilot
(rounds 100–101) run uncounted beside its writing.

## 1 · Arms, rig, fixtures

| arm | tree and binary | server flags |
| --- | --- | --- |
| **T**, today as deployed with the first trial's flags | `claude/release-v0` at `8f4e57e668`, `--release`, default features | `--congestion bbr-bound --initial-window-bytes 240000` |
| **L6**, lists only at W = 6 MiB | `claude/ordered-list-only` at `27eebeff2a` (this branch adds the rig only), `--release --features lab-levers` | T's and `--send-window-bytes 6291456` |
| **L2**, lists only at W = 2 MiB, the first trial's | the same | T's and `--send-window-bytes 2097152` |

`lab-levers` is built only for `--send-window-bytes`; every other lever stays at its default (`lab_levers.rs`, read). W
of 6 MiB is the one sized by where the server may be (`docs/transport/link-conditions.md` §By where the server is on `claude/link-data-audit`, reviewed); the branch's own default is 4 MiB and is not run. Each page is
served as its tree's `server/dev-server.py` serves it, with no query but the cell's.

**Rig.** [`lab/want-message/against-today.mjs`](../../../lab/want-message/against-today.mjs), run per round by
`against-today.sh`: the first trial's, with its corrections (the relay's server→client queue log; arms interleaved by
`lab/order.mjs`'s Williams rows seeded by round; one relay a visit, `lab/scripts/link_impair.py` and its lateness rule;
one 4-core cloud container, node, Chromium and the servers on cores 0–2, the relay on core 3; nothing else runs in the
container while a visit runs). The messages the page writes up now carry each list's `resend`.

**Links** (the six of that study, its review done before this protocol):

| link | rate each way | one way | network queue |
| --- | --- | --- | --- |
| r40 | 20 Mbit/s | 20 ms | 170 packets |
| r150 | 20 Mbit/s | 75 ms | 170 packets |
| c725 | 103 Mbit/s | 13 ms | 725 ms |
| c55 | 103 Mbit/s | 27.5 ms | 725 ms |
| f230 | 230 Mbit/s | 5 ms | 200 ms |
| f140 | 230 Mbit/s | 70 ms | 200 ms |

No loss but the queue's. **Fixtures:** `dbts_b1`'s 50 frame sizes padded to 2.08–2.20 MB (`series.mjs`; its stated size
sets the view's memory window at 15 frames), and for SMALL 600 frames of 50 000 B; the decode is trivial.

**Cells** (`CELLS` in the rig): the first trial's JUMP, NORMAL, RUN, FLICK, JUMPS, TURN-CLOCK, BURST, OPEN-SCROLL and SMALL,
unchanged, and one new:

* **RETURN**, a return to a frame let go on a page with no store: the page opened with `opts={"cache":null}` (the
  lab's lever, `lab/viewer/levers.js`: no kept copy, on disk or in memory), 3 s after the opening's fill the jump to
  the last frame, then back to frame 0, which the view let go past its 15-frame window. Judged: the return's wait. On
  L6 and L2 frame 0 landed on this connection, so the list that wants it again names it in `resend`; the rig records
  each list's `resend`, and a return whose list names no 0 is reported.

**The exact press is not run** (decided before any counted row): it needs an optimal-quality view in AV1 paired with
its exact HTJ2K series under `--root`, and this container holds no such pair and none of the data or the ingest build
`scripts/demo-series.sh` makes one from (`lab/av1/data`, `ingest/.build`: absent). A synthetic pair would be a new
fixture, built and checked here first; it is left to a row that builds it. The press is reported **not measured**.

**Measures, per visit:** the first trial's: every step's wait apart (input to its frame shown; a step not shown in
15 s is a frame that never came), a paint from memory or a frame from the server, the link idle while it waited
(**derived**, from the relay's queue log), bytes arrived for each byte of the frames landed, frames handed twice,
dials, first picture, SMALL's every frame viewable. Read by
[`against_today.py`](../../../lab/want-message/against_today.py). On RETURN frame 0 lands twice by design; its
second landing is the ask, not a waste, and is reported apart.

## 2 · Host, pilot, visits, rule

**Where the host saturates.** A visit is VOID when the relay was late (p99 over 1 ms) and is kept and reported by arm,
never counted. A link with more than one visit in four VOID is where the host saturates and nothing is claimed there;
the one-in-ten reading the first trial first registered is reported beside it. **The host check owed before f230 and
f140** (owed by that study) is the pilot's VOID count on those two links with a 230 Mbit/s fill measured
beside it; a link the pilot finds past one in four is **not run** in the counted rounds and is reported as not
measured.
*The host check, run 2027-01-01 04:19–04:30 UTC before the pilot* (round 910, JUMP, FLICK and OPEN-SCROLL, each arm once,
[`rows/lists-only-host-check.jsonl`](../../../lab/want-message/rows/lists-only-host-check.jsonl), **measured**): f230
VOID 4 of 9 (relay p99 0.48–12.2 ms), f140 0 of 9 (p99 under 0.6 ms). The opening fill of 15 frames (32 MB) took
1.23–1.27 s at f230, against 1.12 s at 230 Mbit/s with nothing else, so the relay carries the rate; it is late at it.
The pilot decides.

**Pilot** (uncounted, rounds 100–101, every cell, link and arm): for each cell, link and pair (L6 − T, L2 − T, L6 − L2)
on each judged step (the stop; JUMPS's three and BURST's six apart; SMALL its jump and its every frame viewable; RETURN
both steps), with `s` the paired differences' standard deviation and δ the larger of 100 ms and a tenth of the second
arm's median, a cell needs `n = ⌈(2.1·s/δ)²⌉` rounds, at least 6. Rounds run whole, as many as the largest `n` asks,
cut at **2027-01-02 08:00 UTC**; a cell short of its `n` is reported with its interval as it stands and says so.

**Rule** (the list's specification, §9, on the ledger). For each pair and judged step, the difference by round (a step never shown counted at
15 s), its median and a 95 % t-interval: a **gain** when wholly under 0, a **loss** when wholly over, otherwise **the
same within the spread**. *The gains kept:* where the first trial found D − T a gain, L2 − T and L6 − T are each a gain.
*W at 6 MiB costs nothing:* no gesture on any link is a loss of L6 − L2. A loss is named with its gesture and link.

**After the pilot, before any counted row** (pushed 2027-01-01 08:48:22 UTC, `09ef00f489`, the trial's session). The pilot's two rounds
(`lists-only-against-today-pilot.jsonl`, read by `against_today.py --visits` into `lists-only-against-today-pilot.txt`;
round 101 was cut by a restart of this session's container at f140 TURN-CLOCK, that cell's partial rows dropped and it
and the rest of the round rerun, 08:28–08:47) ask for up to 175 rounds, driven by r150 SMALL's jump (175), r150 JUMP
(73) and r150 FLICK's L6 − L2 (33); 458 of 487 judged pairs ask for 6, 16 more for 10 or fewer. At about 2.2 h a round
the cut allows about 10; the cells past it are reported as they stand. VOID visits: r40 0, r150 0, c725 1, c55 0,
**f230 6 and f140 9 of 60** (10 % and 15 %, under one in four, over one in ten): both fast links run; every claim there
carries the one-in-ten reading beside it.

## 3 · Predictions, before any counted row

From the list's theory page on the ledger (`claude/work-ledger`) (**theory** and **derived** there; BBR keeps about one
bandwidth-delay product queued, so under `bbr-bound` a W over R (m + a) + 128 KiB is never reached: §4). m the round
trip, R the rate, F ≈ 2.15 MB a frame, a = 25 ms.

1. **L2 keeps the first trial's gains** (it is the first trial's D, lists only): L2 − T a gain on RUN, FLICK, JUMPS,
   BURST's later bursts and OPEN-SCROLL at r40 and r150, by about 3F ÷ R − m (§3: 2.35 s at 20 Mbit/s; the first trial
   measured −2.15 to −2.88 s), and on FLICK, JUMPS and BURST at c725 (first trial −0.34 s; model 0.11 to 0.34 s).
   *Refuted by* any of them not a gain.
2. **W does not bind on r40, r150, c725, c55 or f230** (derived, §4: R (m + a) + 128 KiB is 0.29, 0.44, 0.66, 1.03 and
   1.14 MB, each under 2 MiB): L6 − L2 the same within the spread on every gesture there. The one place theory allows a
   cost: BBR's startup, during the opening fill, may queue up to W in c725's and c55's 725 ms buffer, so L6 − L2 on
   OPEN-SCROLL and SMALL there a loss of at most (6 − 2) MiB ÷ R = 0.33 s (**theory**, an upper bound). *Refuted by* a
   loss elsewhere, or one over 0.33 s.
3. **W binds at f140 at 2 MiB, not at 6** (derived: R (m + a) + 128 KiB = 4.87 MB): L2's rate at most
   (2 MiB − 128 KiB) ÷ 0.165 s ≈ 96 Mbit/s, so L6 − L2 a gain on every gesture that waits on the wire there, about one
   round trip a frame (0.1–0.2 s); the opening fill of 15 frames 2.7 s or more at L2 against about 1.1 s plus startup
   at L6. Against T (W 10 MB, not bound): L2 may lose to T by up to 0.27 s (§3, W binds), L6 the same or a gain of at
   most 3F ÷ R − m ≈ 0.08 s. *Refuted by* L6 − L2 not a gain on FLICK, JUMPS or BURST at f140.
4. **f230 and c55:** L6 and L2 gain on T on RUN, FLICK, JUMPS and BURST by at most 3F ÷ R − m (f230 0.21 s; c55
   0.45 s), the same where a frame is faster than a round trip's worth of asks.
5. **NORMAL, TURN-CLOCK and JUMP** paint from memory in every arm: the same within the spread.
6. **RETURN:** every arm asks frame 0 again; L's wait about F ÷ R + m (r40 0.9 s), T's behind the asks around the far
   frame, up to 3F ÷ R more (r40 2.6 s): L6 and L2 gain on T at r40 and r150, by less on faster links; each L return's
   list names 0 in `resend`. *Refuted by* an L return with no `resend`, or a loss.
7. **SMALL:** T lands frames twice at r40 and r150, L none; L's every frame viewable not later than T's.
8. **The link idle while a stop waits:** L no more than T on any cell.

## 4 · Results (measured, 2027-01-01 08:48 to 2027-01-02 05:55 UTC)

Counted rounds 0–9 (ten; round 9 ended 05:55, and no eleventh could end by the cut), 1 800 visits in
[`lists-only-against-today.jsonl`](../../../lab/want-message/rows/lists-only-against-today.jsonl), read by
`against_today.py --kept` into [`lists-only-against-today.txt`](../../../lab/want-message/rows/lists-only-against-today.txt):
every judged step, each arm's median with its visits, those painted from memory and the link's idle while waiting; each
pair's median difference by round, its 95 % interval and the verdict; then each step the first trial found a gain, with
L6 − T and L2 − T beside it ([`first-trial-against-today.txt`](../../../lab/want-message/rows/first-trial-against-today.txt),
copied from `claude/ordered-list-trial` `44aaa7deb7`). The pilot's rows are apart and not counted. Every cell has its 10
rounds less its VOID visits; the cells whose pilot asked for more (§2) are reported as they stand.

**Where the host saturates.** VOID visits: r40 1, r150 4, c725 3, c55 9 of 300; **f230 27 (9 %), f140 34 (11.3 %)** of
300; by arm at f140 T 8, L6 17, L2 9, at f230 T 9, L6 7, L2 11 of 100. Every link is under one in four, so every link is
claimed but in four cells, where an arm is past one in four (VOID T, L6, L2 of 10): SMALL at f140 (0, 7, 3) and at f230
(1, 2, 4), FLICK at f230 (1, 0, 3) and NORMAL at f140 (2, 5, 3). The host saturates there: nothing is claimed in SMALL
at f140 or f230 nor in NORMAL at f140, and at f230 FLICK only L6 − T, both its arms under one in four (*corrected
2027-01-02*: this said every link was claimed, f140 SMALL's L6 − L2 included; then that two cells were past one in
four, where by the same count four are). Under the one-in-ten reading first registered for the first trial, f140 is past
saturation: its figures below stand under this protocol's rule and not under that one.

**The gains kept.** Of the 28 steps the first trial found D − T a gain on r40, r150 and c725 (f20 is not run here), L6 − T
and L2 − T are both gains on 25, with medians within 0.1 s of the first trial's on every 2 MB gesture but r150 FLICK
(L6 −2.28 s against −2.75). Not kept: r150 BURST's third burst (first −0.24 s; here L6 +4 ms, L2 −133 ms, both the same
within the spread) and two gains of a few milliseconds (r150 NORMAL's third step, −1 ms; c725 JUMP, −4 ms, kept by L2,
the same for L6). The stop, ms, median of the counted visits, for the gestures that wait on the wire (every 2 MB stop
here is a frame from the server):

| link, step | T | L6 | L2 | L6 − T | L2 − T | L6 − L2, 95 % |
| --- | --- | --- | --- | --- | --- | --- |
| r40 FLICK | 4 263 | 1 524 | 1 530 | −2 739 | −2 732 | same |
| r40 OPEN-SCROLL | 3 736 | 1 628 | 1 629 | −2 112 | −2 112 | same |
| r40 RETURN | 4 231 | 1 608 | 1 608 | −2 632 | −2 622 | same |
| r150 OPEN-SCROLL | 4 894 | 1 686 | 1 831 | −3 156 | −3 033 | same |
| r150 RETURN | 4 166 | 1 607 | 1 606 | −2 559 | −2 563 | same |
| c725 FLICK, JUMPS 2nd | 767, 763 | 421, 417 | 423, 417 | −346 | −344, −346 | same |
| c725 RETURN | 728 | 397 | 397 | −331 | −331 | same |
| **c55 FLICK** | 799 | 618 | 446 | −186 | −351 | **+174 [+46, +207] loss** |
| **c55 JUMPS 2nd** | 762 | 504 | 417 | −259 | −345 | **+172 [+22, +210] loss** |
| c55 JUMPS 3rd, BURST 6th | 762, 642 | 418, 471 | 418, 470 | −344, −172 | −344, −172 | same |
| f230 FLICK | 329 | 173 | not claimed | −156 | not claimed | not claimed |
| f230 JUMPS 2nd, 3rd | 363, 364 | 132, 132 | 132, 132 | −231, −232 | −230 | same |
| f140 FLICK | 379 | 379 | 423 | same | **+46 loss** | −44 [−75, −30] gain |
| f140 BURST 4th–6th | 13–165 | 4–164 | 347–360 | same or −41 | **+193 to +331 loss** | −194 to −342 gain |
| f140 JUMPS 1st | 238 | 224 | 293 | −16 | **+56 loss** | −70 [−71, −69] gain |
| f140 JUMPS 2nd, 3rd | 366, 364 | 363, 364 | 340, 336 | −5, same | −28 | **+24, +27 loss** |

At f140 VOID is uneven by arm (T 8, L6 17, L2 9 of 100), so its L6 figures stand on fewer visits than T's and L2's.
f230 FLICK's L2 is where the host saturates (§4; *corrected 2027-01-02*: this row gave L2 174 ms, L2 − T −154 and
L6 − L2 the same).

**SMALL, every frame viewable** (ms): r40 T 13 452, L6 12 493, L2 12 561; r150 25 886, 13 446, 13 485; c725 3 932, 2 598,
2 641; c55 6 266, 2 924, 2 904. L6 − L2 is a gain at r40 (−66 ms), the same at r150, c725 and c55. Where the host
saturates, not claimed: f230 1 255, 1 167, 1 203 (L2 on 6 visits); f140 14 382, 3 059, 3 648 (L6 on 3, L2 on 7; L6 − L2
on 2 paired rounds) (*corrected 2027-01-02*: this claimed L6 − L2 a gain of −609 ms at f140).

**Losses against today** (the rule names every one): L2 at f140 on FLICK, JUMPS's first and BURST's fourth to sixth
(+46 to +331 ms), its window bound as §3.3 predicted; L6 at r150 on JUMPS's first (+84 ms [+4, +299], median 1 453
against 1 126, one visit in three slow), and at f230 on RUN (+0.4 ms [+0.0, +1.0]: a paint from memory of 4 ms).

**RETURN.** Every arm asks frame 0 again; on L6 and L2 the list that wants it names 0 in `resend` in every counted visit
(58 of 58 each), on T never (T has no `resend`). Frame 0 lands twice in every arm, as designed.

**Frames twice, bytes, dials, idle.** No frame is handed to the page twice in any arm but on RETURN (by design) and
TURN-CLOCK (13 at c55 and the fast links in every arm alike, as in the first trial). On SMALL, T's bytes are 1.07–1.08
for each byte needed at r40 and r150, L's 1.000: T's second copies are seen as bytes, not as frames handed twice, as in
the first trial. One dial a visit everywhere. The link idle while a stop waits (derived): L2 more than T at f140 on
every step (139–211 ms against 0–72), L6 more than T at r150 on FLICK (136 ms) and JUMPS's first (382 ms), and both
L arms 50–80 ms more on two r40 steps.

### Predictions against the results

1. **L2 keeps the first trial's gains: held** on 25 of 28 steps; r150 BURST's third burst (−0.24 s there) is the same
   within the spread here, and the other three were gains of 1 to 4 ms.
2. **W does not bind on r40, r150, c725, c55 or f230: refuted at c55, and on one step at r40.** L6 − L2 is a loss at c55
   on FLICK (+174 ms) and JUMPS's second step (+172 ms; its pilot asked 27 rounds, 9 pairs are counted, reported as it
   stands), and by 8 and 40 ms on RETURN's first step and SMALL's jump; at r40 on JUMPS's first step (median +4 ms,
   interval [+5, +110]: L6 135 to 151 ms slower in rounds 5–8, one frame landed in every visit of both arms); the same
   on every other step of those links that is claimed (§4). **Why, measured** (the frames landed between a step's input and its frame shown,
   per visit, from the rows' `landed`): at c55 FLICK L2 lands 3 frames in every visit (441–459 ms), L6 3 in 4 visits
   (451–462 ms), 4 in 5 (617–627 ms) and 5 in 1 (787 ms); on JUMPS's second step L2 lands 3 in all 9, L6 3 in 5
   (417–419 ms), 4 in 4 (589–590 ms) and 5 in 1 (763 ms). The frames more are frames of the gesture passed (the flick's
   earlier frames, those around the first jump), not the one wanted. Each adds about 170 ms, one frame's time at the
   link's rate (2.15 MB ÷ 103 Mbit/s = 0.167 s, **derived**): under W 6 MiB one or two more frames already written for
   gestures passed are delivered before the wanted one than under 2 MiB. At c725 on FLICK both arms land 3 frames (2 in one visit
   each); on JUMPS's second and third steps L6 lands 4 frames in 2 and 1 visits, L2 never, the same mechanism under the
   spread there (L6 − L2 +1 ms [−74, +108] and +1 [−64, +132]); L6 − L2 is the same on all three (*corrected
   2027-01-02*: this said both arms land 3 frames at c725, which holds for FLICK only). (*Corrected 2027-01-02*: this offered, as theory, BBR's start-up burst waiting in the
   725 ms buffer, and said no congestion window was logged. The window is logged, as `path.cwnd` at each visit's end;
   the frames landed refute the start-up theory, which is retracted.)
3. **W binds at f140 at 2 MiB, not at 6: held.** L6 − L2 is a gain on FLICK (−44 ms), JUMPS's first (−70) and BURST's
   later bursts (−194 to −342); SMALL is not claimed there (§4, *Where the host saturates*). L2 loses to T there, by up
   to 331 ms, past the 0.27 s §3 allowed. Against it, L6 − L2 is a loss of 24 and 27 ms on JUMPS's second and third
   steps, where L6 lands 5 frames in every visit and L2 3 (**measured**, as at c55); two frames more would be 0.15 s at
   the link's rate (2 × 2.15 MB ÷ 230 Mbit/s, **derived**), not 24–27 ms: **not explained.**
4. **f230 and c55, gains on T by at most 3F ÷ R − m: refuted in size, held in sign.** The gains are larger: f230 FLICK
   −0.16 s (L6; L2 not claimed there, §4) and JUMPS −0.23 s against 0.21 s allowed; c55 FLICK and JUMPS −0.35 s (L2) against 0.45 s. Today's asks cost
   it more than a frame's time here; the formula's bound is not a bound on the asks' queue.
5. **NORMAL, TURN-CLOCK and JUMP paint from memory: held for TURN-CLOCK, and for NORMAL where it is claimed (not f140,
   §4); refuted for JUMP.** The last frame is
   outside the opening's 15, so JUMP is a frame from the server in every arm; the arms are the same within the spread
   on every link (L2 gains 2–12 ms at c725 and c55).
6. **RETURN: held.** L6 and L2 gain on T on every link but f140 (where all three are the same within the spread): −2.6 s
   at r40 and r150, −0.33 s at c725 and c55, −0.15 to −0.22 s at f230; `resend` names 0 in every L visit.
7. **SMALL: held in time, refuted as written.** L's every frame viewable is earlier than T's or the same on every link
   where SMALL is claimed (r40, r150, c725, c55; not f230 or f140, §4);
   T's second copies are bytes (1.07–1.08), not frames handed twice.
8. **The link idle while a stop waits, L no more than T: refuted** at f140 for L2 (its window binds: the link waits on
   acknowledgements), and for L6 at r150 on FLICK and JUMPS's first step.

## 5 · Verdict, with its scope

**Lists only keeps the first trial's gains.** On every link and gesture where the first trial found the list faster than
today by a frame's time or more, L2 and L6 are faster by about as much (−2.1 to −3.2 s at 20 Mbit/s, −0.33 to −0.35 s
at c725), and the new return to a frame let go on a page with no store is faster by the same order (−2.6 s at
20 Mbit/s), each time asked with `resend`.

**W of 6 MiB costs something at c55, and 2 MiB costs more at f140.** Every loss of 6 MiB against 2 MiB: at c55 FLICK
+174 ms, JUMPS's second step +172 ms (9 pairs of the 27 its pilot asked), RETURN's first step +8 ms and SMALL's jump +40
ms; at f140 JUMPS's second and third steps +24 and +27 ms; at r40 JUMPS's first step (median +4 ms, L6 135 to 151 ms
slower in four rounds). At c55 the cost is one or two more frames, written for gestures passed, delivered before the
wanted one, about 0.17 s each (§4, prediction 2). 6 MiB is 17 ms to 0.34 s faster at f140 on six steps (FLICK, JUMPS's
first, RETURN's second, BURST's fourth to sixth), where 2 MiB also loses to today by up to 0.33 s; NORMAL
there is not claimed (§4). On r150, c725 and f230 (but f230 FLICK, not claimed) the two are the
same within the spread, and at r40 on every other step but SMALL's every frame viewable, where 6 MiB is 66 ms faster.
Neither W is loss-free against today: L2 loses at f140, L6 on one step at r150 (+84 ms) and, by under 1 ms, on a paint from memory
at f230.

**Scope.** Simulated links through one user-space relay, no loss but the queue's; synthetic fixtures (dbts_b1's sizes,
trivial decode; 600 × 50 kB); one 4-core container; Chromium headless; `bbr-bound` only; ten rounds, the pilot asking
up to 175 for the noisiest cells (r150 SMALL's jump, r150 JUMP, r150 FLICK's L6 − L2); f140 is past the one-in-ten
saturation reading; SMALL at f140 and f230, NORMAL at f140 and L2 on FLICK at f230 are where the host saturates and are not claimed. The exact press is **not
measured** (§1). No phone.

## For the owner, in plain words

I ran the version where the list is the only message that asks for frames against today's release, on the six
simulated links chosen for where our readers are, at two sizes of the send window: 6 MiB, the one proposed, and 2 MiB,
the one the first trial used. Ten interleaved rounds, 1 800 page visits. The lists-only version keeps everything the
first trial found: on a 20 Mbit/s line a fast scroll, a jump or a scroll during the opening shows its frame about
2.1 to 3.2 seconds sooner than today, and about a third of a second sooner on the fast cellular link. Going back to a
frame the page had to let go, with nothing stored, also comes about 2.6 seconds sooner on the slow lines, and the page
asks for it again exactly as designed. The window size matters by more than a few hundredths of a second on two links only. With the server a neighbouring country
away on cellular (55 ms), the 6 MiB window makes two gestures 0.17 s slower than 2 MiB: the rows show that it lets one
or two frames already sent for the part of the gesture the reader moved past arrive before the one they stopped on, each
costing a frame's time (I first guessed a start-up effect of the controller; the rows refute it); with the server in
North America on a fast line (140 ms), 2 MiB is too small and is up to a third of a second slower than today, while 6 MiB matches or beats today. So 6 MiB is
the better single choice for the far server and costs a little on the near-neighbour cellular link; I did not measure
the lossless press, because no paired test series exists here. These are simulated links on one machine, not phones.
