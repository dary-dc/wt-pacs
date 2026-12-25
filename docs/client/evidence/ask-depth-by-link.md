# Does the want's ask depth follow the link?

The question: does the browser's `askDepth` set by the link, `D = ⌈U(1 + RTT/Tf)⌉`, `U` 0.95
([`../../adr/client-window-depth.md`](../../adr/client-window-depth.md), accepted), shorten a reader's wait where the fixed
4 leaves the link idle, and cost nothing where 4 already fills it?

## Built (2026-12-24)

*Replaced 2026-12-25 by §Rerun 2's estimator: the two estimates below overshot on large frames.*

`client/transport/downloader.js` `askDepth()`, the default when the lab's `askDepth` key is unset:

* **`Tf`**: the median of the last 8 gaps between frame arrivals, the ADR's. *Measured, calibration:* the first build took
  `Tf` from the opening run's goodput and reached depth 5, not 9, on the small-frame cell below: that run's goodput is the
  congestion window opening, not the link.
* **`RTT + Tf`**: the shortest wait of an ask sent while nothing was owed (no ask, no run), its whole trip.
* Within [4, 16] (*since 2026-12-25 [2, 16] once timed: §The floor below four*): 4 is the old constant, the floor until 8 gaps and one such ask are timed; 16 is what the server takes
  before the control stream backs up (`ASKS_AHEAD` 8 in hand and a channel of 8, `server/src/transport/planner.rs`, `server.rs`).
* **Limits, by design:** the shortest trip is kept across a network change (a stale short trip gives a shallower depth,
  never below 4); no damping. A run's choice reads the same depth (`inRun >= askDepth()`): a run is taken once it
  ascends D frames.

Checked by `theAskDepthFollowsTheLink` in `downloader.test.mjs` (a stand-in: 50 kB frames at 20 Mbit/s, 150 ms; depth 9
and 9 asks in flight); its mutant, the depth fixed at 4, fails it.

## Protocol (pre-registered 2026-12-24, by the row's session, before the first counted run)

**Decision.** Whether the depth by the link replaces the fixed 4 as the product's default (this branch). Outcomes:

| outcome | leads to |
| --- | --- |
| small r150 DOWN's wait at L ≤ 0.90 of A4's, and no cell's at L over 1.10 of A4's | the depth by the link ships: this branch goes to review |
| no gain on small r150 DOWN (ratio > 0.90) | the 4-asks cost is not what the reader waits on: the branch is closed, `protocol-metrics.md` §4 says so |
| a cell at L over 1.10 of A4's | a fix row: the depth's bound or its estimator, named from the rows |

**Rig.** `lab/want-message/` at `claude/ask-depth-by-link-metrics` (its rows' `a62850fe5`; the far jump's rig: one viewer a visit, Chromium headless,
`series-server` with `lab-levers`, the relay `lab/scripts/link_impair.py --self-timing`), with this branch's downloader.
Links: `r150` (75 ms each way, 20 Mbit/s each way, 170-packet queue, no loss) and `r40` (20 ms each way, else the same).

**Fixtures.** *small*: 50 frames of 50 000 B (`SIZE=50000 COUNT=50 series.mjs`), *big*: `dbts_b1`'s 50 sizes,
2.08–2.20 MB. Both are 16×16 HTJ2K codestreams padded to their size, decode trivial, metadata `dbts_b1`'s (a 15-frame
window). A stand-in: it lacks a real decode and real pixels; its waits are the wire's, never a reader's on a phone.

**Arms.** `A4` (`opts={"askDepth":4}`, today's), `L` (no key: by the link). Interleaved by `lab/order.mjs`, 4 rounds.

**Cells.** `DOWN`: 3 s after the opening fill, jump to the last frame, then step down 14 frames at once (dwell 0): the
window is asked as asks. `SCROLL`: the series up, one frame each 100 ms after it is shown. The wait is the sum of steps.

| fixture | link | cells |
| --- | --- | --- |
| small | r150, r40 | DOWN, SCROLL |
| big | r150 | DOWN, SCROLL |

**Predictions (derived).** small r150: `Tf` 20 ms, D = ⌈0.95 × 170/20⌉ = 9. DOWN at A4 takes ⌈15/4⌉ = 4 rounds of about
170 ms; at L the first round is at 4 (no idle ask timed yet), the 11 left at 9 take 2: 3 rounds, **L/A4 ≈ 0.75**;
refuted at > 0.90. small r40: D = ⌈0.95 × 60/20⌉ = 3, so 4: **tie** (0.90–1.10), depth 4. big r150: `Tf` ≈ 860 ms,
D = ⌈0.95 × 1010/860⌉ = 2, so 4: **tie**, depth 4. SCROLL asks one new frame a step: **tie** on every fixture.
The depth each visit reached is read from the telemetry (`askDepth`).

**Misses.** Every visit is reported. The relay's `VOID` (its packets' lateness p99 over 1 ms) marks a row; calibration
voided 9 of 10 here at p99 1.0–1.6 ms, max 5 ms, against round trips of 40 and 150 ms. Medians are given over all rows
and over the non-`VOID` ones; a verdict that differs between the two is given as not decided.

## Calibration (not counted, 2026-12-24)

One pair of each cell, small r150, on the first build: JUMP, RETURN and SCROLL ask one or few frames at a time and tie;
DOWN 684 ms at A4, 639 at L, depth 5. On `Tf` from the gaps: DOWN 688 ms at A4, 519 at L, depth 9. Rows: `lab/want-message/rows/ask-depth-calibration.jsonl` on `claude/ask-depth-by-link-metrics` `a62850fe5`.

## Results (2026-12-24, counted)

48 visits, 4 rounds, at the rig `a62850fe5` (client `29dd17f7f`, this branch's `ab59b66af` downloader), interleaved; none
failed. `VOID`: 26 of 32 on small, 1 of 16 on big (relay p99 1.0–1.6 ms). Container: 4 cores, server, page host and
browser on 3, the relay on the 4th; times are between arms on this machine only. Wait = sum of steps, ms, median of 4.

| fixture | link | cell | A4 | L | L/A4 (all) | L/A4 (non-VOID) | depth at L |
| --- | --- | --- | --- | --- | --- | --- | --- |
| small | r150 | DOWN | 681 | 505 | **0.742** | — (all VOID) | 9 |
| small | r150 | SCROLL | 228 | 220 | 0.965 | 1.017 (1 row) | 4 |
| small | r40 | DOWN | 294 | 297 | 1.009 | — | 4 |
| small | r40 | SCROLL | 233 | 231 | 0.994 | — | 4 |
| big | r150 | DOWN | 14 859 | 14 755 | 0.993 | 0.993 | 4, 5, 7 |
| big | r150 | SCROLL | 26 832 | 27 021 | 1.007 | 1.007 | 16 |

Rows: `lab/want-message/rows/ask-depth.jsonl` on `claude/ask-depth-by-link-metrics` (`fcf85e6ef`, `6f5e5f6da`).

**Measured against the predictions.** Small r150 DOWN: 0.742 against 0.75 derived, depth 9 as derived; each A4 visit
shows its 4-ask rounds as a ~105 ms step every fourth frame. Small r40 and every SCROLL tie, as predicted. **Refuted:**
big r150's depth, predicted 4, reached 4–7 on DOWN and 16, the server's bound, on SCROLL, with no wait moved by it here.
Every row's verdict is the same over all rows and over the non-`VOID` ones where any are left; small r150 DOWN has none
left, and its effect (176 ms) is over 30 times the relay's worst lateness.

**Why the big frames overshoot (measured, a debug build, 4 visits, `ask-depth-diagnosis.jsonl`).** The idle ask's trip
on 2.1 MB frames was 3.5–3.7 s against 1.0 s for a round trip and a frame at 20 Mbit/s, and the 8 arrival gaps ran
42–1660 ms against 860 ms, their median 500–900 ms on one visit and lower on another: frames on several streams at
once end close together, so a gap is not a frame's time. Requiring the idle ask to see no other arrival left the trip
at 3.5 s (not kept). Over-depth on large frames costs nothing measured here; what it costs a reader who jumps while 16
large frames are owed is not measured.

**Verdict, scope: this rig, 16×16 stand-in frames, two shaped links, headless Chromium in a container.** By the
pre-registered rule the depth by the link ships: on 50 kB frames at 150 ms it cuts the window's refill after a jump by a
quarter, and it ties wherever 4 already filled the link. Its estimator is not yet right on large frames, where it
should stay at 4 and reached 16; its fix is owed before this merges.

## Rerun: the estimator fixed (pre-registered 2026-12-24, by the fixing session, before its first counted run)

**The fix (575b09006).** *Derived from the code and the rows above:* the ask sent "with nothing owed" leaves in the same
turn as the D − 1 asks after it, and asks share the link, so its trip on 2.1 MB frames held four of them:
0.15 + 4 × 0.84 = 3.5 s, the trip measured. Frames sharing the link end together, so arrival gaps run short. Now:

* **`Tf`**: the second shortest of the last 8 gaps between frames of one run, which comes down one stream and has the
  link to itself: the run's fastest, but for one frame read late with the next. A run shared with asks gives longer
  gaps, so a shallower depth. *Amended after calibration, before the first counted run:* the median, first pre-registered,
  gave depth 7 on small r150 (the opening run's last 8 gaps 19.7–29.3 ms, median 26.7: still ramping), and DOWN 0.80;
  the second shortest gave 9 and 0.73.
* **`RTT`**: the shortest wait from an ask to its frame's head (its first bytes), which no frame's size and no sharing
  lengthens.
* `D = ⌈0.95 (1 + RTT/Tf)⌉` within [4, 16], 4 until 8 gaps and one head are timed; the arrival gaps and the idle ask's
  trip are gone. Tests: `bigFramesSharingTheLinkKeepFour` (2 MB frames, asks sharing the link and ending together; the
  replaced estimator gives 16 and fails it) and `theAskDepthStopsAtTheServersSixteen` (the clamp at 64 fails it).

**Decision.** Whether this estimator replaces the replaced one in PR 839. Outcomes:

| outcome | leads to |
| --- | --- |
| small r150 DOWN's wait at L ≤ 0.80 of A4's, big's depth ≤ 5 at every reading, no cell's wait at L over 1.10 of A4's | the fix stands: PR 839 goes to its fix review |
| small r150 DOWN at L > 0.80 of A4 | ruled out (the brief's rule): the gain is lost, the next option (the ADR's damping) is tried |
| big's depth > 5 at any reading | ruled out: the next option |
| a cell's wait at L over 1.10 of A4's | a fix row named from the rows |

**Rig.** As above, at `claude/ask-depth-by-link-metrics` `1ca3f144c` (this fix in the rig's downloader, a `SCROLL-JUMP`
cell, `summary.py --all`). Arms `A4` and `L`, interleaved by `lab/order.mjs`, 4 rounds, link `r150` only.

**Cells.** *small*: `DOWN`. *big*: `DOWN`, `SCROLL`, and `SCROLL-JUMP`: 3 s after the opening fill, up 16 frames one
each 100 ms after it is shown, then the jump to the last frame; its wait is the jump's step: what a reader pays while
the depth's frames are owed (asks are served in order and none is withdrawn).

**Predictions (derived).** small r150: `Tf` 20 ms (50 kB at 20 Mbit/s), RTT 150 ms, D = ⌈0.95 × 8.5⌉ = 9; DOWN
**L/A4 ≈ 0.75**, as measured above. big r150: `Tf` ≈ 860 ms, D = ⌈0.95 × 1.17⌉ = 2, so **4** at every reading; DOWN,
SCROLL and SCROLL-JUMP **tie** (0.90–1.10). The SCROLL-JUMP's step: between one frame's trip, about 1.0 s, and four
owed frames before it, about 4.4 s, on both arms. Bytes the server wrote for each byte the downloader took (`x taken`):
the same on both arms in each cell, big DOWN about 1.07–1.13 as above.

**Calibration (not counted, 2026-12-24).** One pair small r150 DOWN at each statistic (above); big r150 at L, one visit
each: DOWN depth 4 at both readings, 14 527 ms; SCROLL-JUMP depth 4, the jump 4 107 ms. Rows not kept (a debug build
read the gaps).

**Readings and misses.** The depth from the telemetry before the gesture and at the visit's end (two readings, not its
peak). Every visit reported; medians over all rows and over the non-`VOID` ones; a verdict that differs between the two
is given as not decided.

### Results (2026-12-25, counted): ruled out

32 visits at the rig `1ca3f144c`, A4 against L interleaved, 4 rounds, none failed; `VOID` 8 of 8 on small, 1 of 24 on
big. Container as above; times between arms only. Wait = sum of steps (SCROLL-JUMP: the jump), ms, median of 4; `x taken`
= bytes the server wrote for each byte the downloader took, median.

| fixture | cell | A4 | L | L/A4 (all) | L/A4 (non-VOID) | depth at L (end) | x taken A4, L |
| --- | --- | --- | --- | --- | --- | --- | --- |
| small | DOWN | 681 | 507 | **0.744** | — (all VOID) | 8, 9, 8, 9 | 1.000, 1.000 |
| big | DOWN | 14 701 | 14 376 | 0.978 | 0.970 | 4, 5, 4, 4 | 1.131, 1.133 |
| big | SCROLL | 26 868 | 26 756 | 0.996 | 0.996 | 4, 6, 5, 4 | 1.000, 1.000 |
| big | SCROLL-JUMP | 4 760 | 4 448 | 0.934 | 0.934 | 4, 7, 4, 4 | 1.163, 1.170 |

Rows: `lab/want-message/rows/ask-depth-fix-small.jsonl`, `ask-depth-fix-big.jsonl` on `claude/ask-depth-by-link-metrics`
(`8cf590138`, `25135d1da`). **Verdict by the pre-registered rule: ruled out**, big's depth read 6 and 7 (over 5),
though no wait moved: every big cell ties, the jump behind a scroll included. *Measured, a debug build, 4 visits at L:*
the shortest ask-to-head wait was 153 ms on every visit (the round trip, as built for), but a run's gaps on 2.1 MB frames
ran 3–2 308 ms: a run's frames also go out on several streams at once and end close together, so a short gap reached the
second shortest. The mean of any 4 consecutive gaps in those visits was 587–1 105 ms (depth 4).

## Rerun 2: `Tf` as the mean of a run's last 4 gaps (pre-registered 2026-12-25, by the fixing session, before its first counted run)

**The change.** `Tf` is the mean of the last 4 gaps between frames of one run: frames that end together give one short
gap and one long, and the mean keeps their sum; 4, not 8, so the opening run's last gaps (still ramping on small r150:
19.7–29.3 ms over its last 8) weigh as the link now is. Test: `bigFramesSharingTheLinkKeepFour`'s run now ends its frames
two at a time; the second shortest gives 16 and fails it, the replaced estimator too. RTT is unchanged.

**Decision, rig, arms, cells, readings, misses:** as in the rerun above, at the rig `2ac73cea5`; no
calibration. **Predictions (derived).** small r150 DOWN: the last 4 opening-run gaps ≈ 21.5 ms, D = ⌈0.95 × (1 + 152/21.5)⌉ = 8;
L/A4 ≈ 0.75 (11 frames after the first 4 asks take 2 rounds at 6 or more), refuted over 0.80. big r150: mean of 4
gaps 587–1 105 ms, D = 4 at every reading; every cell ties (0.90–1.10). `x taken` as in the rerun above.

### Results (2026-12-25, counted): the fix stands

32 visits at the rig `2ac73cea5`, A4 against L interleaved, 4 rounds, none failed; `VOID` 8 of 8 on small, 0 of 24 on
big. Measures as in the rerun above.

| fixture | cell | A4 | L | L/A4 | depth at L (before, end) | x taken A4, L |
| --- | --- | --- | --- | --- | --- | --- |
| small | DOWN | 679 | 509 | **0.750** (all VOID) | 4, 8 every visit | 1.000, 1.000 |
| big | DOWN | 14 184 | 14 324 | 1.010 | 4, 4 every visit | 1.131, 1.131 |
| big | SCROLL | 26 850 | 26 808 | 0.998 | 4, 4 every visit | 1.000, 1.000 |
| big | SCROLL-JUMP | 4 172 | 3 986 | 0.956 | 4, 4 every visit | 1.170, 1.170 |

Rows: `lab/want-message/rows/ask-depth-fix2-small.jsonl`, `ask-depth-fix2-big.jsonl` on `claude/ask-depth-by-link-metrics`
(`186c61f19`, `50e771a93`). Every prediction held: depth 8 on small r150 and DOWN at 0.750 (refuted over 0.80); 4 at
every reading on 2.1 MB frames; every big cell ties. The jump behind a scroll on 2.1 MB frames waits about 4 s on both
arms: four owed frames and its own, as derived; that is the fixed 4's cost and this change does not add to it. The big
DOWN's 1.13 bytes written for each byte taken is the same on both arms: frames written past an ask ending the fill.

**Verdict, scope: this rig, 16×16 stand-in frames at 50 kB and at `dbts_b1`'s 2.08–2.20 MB, link r150 at 20 Mbit/s,
headless Chromium in a container, the depth read twice a visit (not its peak).** The estimator — the round trip from an ask
to its frame's head, `Tf` the mean of a run's last 4 gaps — keeps the small-frame gain (a jump's window refill at 0.75)
and stays at the floor of 4 on large frames, where the replaced one reached 16. Not measured: r40 on this estimator
(the formula gives 3, so 4), a real decode, a phone, a link whose rate changes within a session.

## A clock coarser than the trip (2026-12-25, the fixing session)

*Found by the fix's review (measured, node, the tests' served link):* when the clock's step is longer than both the ask's
trip and the frames' spacing, the trip and the 4 gaps all read 0, the depth is 0/0, `NaN`, and a want gets no asks. *Fixed:*
each of the two times reads as at least 1 ms before the division, so the depth is a whole number in [4, 16] on every input
(*derived*: both are then finite and at least 1, the trip's `Infinity` returning 4 before). No flag added.

*Checked (measured, node in a container, the served link at 0.3 ms round trip and 0 ms a frame, a run of 16 then a want of
32):* on a clock rounded to 4 ms all 48 land at depth 4; without the floors the want stops at 20 of 48, depth `NaN`, in 4 of
4 runs. On a 1 ms clock this container stopped none of 6 (one read `NaN` after the want had landed), so the test uses 4 ms.
The three depth tests still read 9 ±1, 4 and 16: rerun 2's times (trips about 150 ms, gaps 20 ms and up) are above 1 ms, so
its depths cannot move (*derived*). Which browsers and links give a 0 trip is not measured.

*Scope of the verdict above, from the same review.* The depth is read twice a visit and the first reading is 4 by
construction (nothing timed yet): one informative reading a visit, not the peak, which only the fake link's test pins at 16.
The mean of 4 gaps was chosen from rerun 1's visits on the same fixtures and confirmed on them: in-sample; a fixture not used
to choose it (r40, other frame sizes) is the out-of-sample check, not run. The trip and the gaps are kept across a network
change (*theory*: a longer new trip gives too shallow a depth, never one over 16), not measured.

## The floor below four (pre-registered 2026-12-25, by the floor's session, before its first counted run)

*Found (derived from the code and the rows):* the list trial's A\* (`docs/design/evidence/list-without-a-hold.md` `a209e6339` §2–§3 on
`claude/list-unheld-trial`), `askDepth` fixed at D_min, 1 at r40 and 2 at r150 on 2.15 MB frames, waited 0.90 against
1.73 s on r40's jump and 1.88 against 3.54 s on r150's; the depth above, clamped to [4, 16], is 4 on those frames at
every reading. So the halved jump is not what this branch builds.

**Decision.** The depth's floor once 4 gaps and one head are timed: 4 (as built), 2, or 1 (the formula unclamped). Before
that the depth stays 4 in every arm. *4 gaps, not the brief's 8 (the fixing session, 2026-12-25, its review's m2):* the
floor applies where the formula does, once rerun 2's 4 gaps (`Tf` their mean) and one head are timed; 8 would add a second
count for the floor alone, one more constant for the same timing. Outcomes:

| outcome | leads to |
| --- | --- |
| F2 survives and its r150 SCROLL-JUMP is at most 0.90 of F4's | the floor is 2, one constant |
| F1 survives too and its SCROLL-JUMP on both links is at most 0.90 of F2's | the floor is 1 |
| no floor under 4 survives, or none is at most 0.90 of F4's on r150 SCROLL-JUMP | the floor stays 4; this branch closes, the reason here |

A floor **is ruled out** when, in any cell: its slowest step at r40 is over 1.10 of F4's; its `x taken` (bytes the
server wrote for each byte the downloader took) is over F4's by more than 0.01; or its wait is over 1.10 of F4's. A
choice between F1 and F2 inside 0.90 goes to the higher floor, which moves the product less.

**Rig.** `lab/want-message/` at `claude/ask-depth-below-four-metrics` `b07970606`: rerun 2's rig with this branch's
downloader (the coarse clock's 1 ms floors) and a lab key `askFloor` that only the rig carries. Links r40 and r150 as
above (20 Mbit/s each way, 170-packet queue, no loss). Fixture *big*: `dbts_b1`'s 50 sizes, 2.08–2.20 MB, 16×16 HTJ2K
padded, decode trivial. A stand-in: no real decode, no real pixels, its waits the wire's and never a reader's on a phone.

**Arms.** `F4`, `F2`, `F1`: `opts={"askFloor":4|2|1}`, interleaved by `lab/order.mjs`, 4 rounds.

**Cells.** `JUMP` (500 ms after the opening's decode part, to the last frame), `RETURN` (up 30, one each 100 ms after
shown, then back to frame 3), `SCROLL` (the series up), as the trial's; and `SCROLL-JUMP` (rerun 2's: up 16, then the
far jump). *Derived, why the fourth:* `JUMP`'s asks are the visit's first, so no head is timed and every arm asks 4:
the floor cannot reach it. `SCROLL-JUMP`'s jump comes once the scroll's asks have timed the link, which is the jump a
floor changes. Measures: the jump (JUMP, SCROLL-JUMP), the sum of steps (RETURN, SCROLL), the slowest step, `x taken`;
the depth read before the gesture and at the visit's end.

**Predictions (derived).** The formula on these frames: `Tf` 587–1 105 ms (rerun 2's gaps), the head's trip 43 and
153 ms, so r150 ⌈0.95 (1 + 153/Tf)⌉ = 2 and r40 ⌈0.95 (1 + 43/Tf)⌉ = 1 when `Tf` is over 0.86 s, 2 under it.

* `JUMP`: **tie** on both links (0.90–1.10), depth 4 before it in every arm. Refuted by any ratio outside.
* r150 `SCROLL-JUMP`: F4 about 4.2 s (rerun 2: 4.17, four owed frames and its own); F2 and F1 at depth 2, one owed and
  its own, **F2/F4 0.45–0.65**, F1 ties F2. Refuted for the floor at F2/F4 over 0.90.
* r40 `SCROLL-JUMP`: F2/F4 0.45–0.65 as on r150; F1 at 1 or 2, so at most F2's.
* r40 `RETURN`, `SCROLL`: F2's slowest step within 1.10 of F4's; F1's over 1.10 when it reads depth 1, as A\* did
  (1 452 and 1 512 against 990 and 853 ms). r150: the slowest step lower at 2 (A\*: 1 800 and 1 778 against 2 535 and
  3 145); the sums within 1.10, A\* having given 1.08 on r150 SCROLL.
* `x taken`: the same on every arm in each cell (rerun 2: 1.000 on SCROLL, 1.170 on SCROLL-JUMP).

**Then.** The 50 kB r150 `DOWN` cell once (one round, F4 against `A4`) on the chosen floor: its depth at the end must be
8, as rerun 2's.

**Readings and misses.** Every visit reported; medians over all rows and over the non-`VOID` ones; a verdict that differs
between the two is given as not decided. The host: 4 cores, the server, page host and browser on 3, the relay on the 4th;
times between arms on this machine only. The relay at 20 Mbit/s overruns its queue on r150 (the trial's §3), the same for
every arm.

*Calibration (not counted):* one visit each of F2 and F1, r40 `SCROLL-JUMP`: both ran, depth 4 before and 2 at the end
(F1's `Tf` under 0.86 s); the jump 2 580 and 3 317 ms. Rows not kept.

### Results (2026-12-25, counted): ~~the floor is 2~~ not settled, the floor stays 4 (corrected below, §Rerun: the two margins)

96 visits at the rig `b07970606` (rows from `5905eb1c2`), F4, F2, F1 interleaved, 4 rounds, two links, four cells; none
failed, none `VOID`, so the medians over all rows and over the non-`VOID` ones are the same. Host as above; times between
arms on this machine only. Wait: JUMP and SCROLL-JUMP the jump, RETURN and SCROLL the sum of steps; ms, median of 4;
`x taken` the median, rounded.

| link | cell | F4 | F2 | F1 | F2/F4 | F1/F4 | slowest F4 · F2 · F1 | x taken F4 · F2 · F1 | depth at the end F4 · F2 · F1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| r40 | JUMP | 2 170 | 898 | 2 416 | 0.414 | **1.113** | 2 170 · 898 · **2 416** | 1.231 · 1.115 · 1.110 | 4 · 2 · 1–2 |
| r40 | RETURN | 13 180 | 12 326 | 12 036 | 0.935 | 0.913 | 1 692 · 1 377 · 854 | 1.077 · 1.047 · 1.062 | 4 · 2 · 1 |
| r40 | SCROLL | 26 507 | 26 518 | 26 690 | 1.000 | 1.007 | 860 · 846 · 854 | 1.000 each | 4 · 2 · 1–2 |
| r40 | SCROLL-JUMP | 4 170 | 2 602 | 2 176 | 0.624 | 0.522 | the jump | 1.170 · 1.093 · **1.266** | 4 · 2 · 1 |
| r150 | JUMP | 3 468 | 3 466 | 3 577 | 0.999 | 1.032 | the jump | 1.208 · 1.104 · 1.104 | 4 · 2 · 2 |
| r150 | RETURN | 13 680 | 12 962 | 12 974 | 0.947 | 0.948 | 2 492 · 1 773 · 1 740 | 1.090 · 1.065 · 1.065 | 4 · 2 · 2 |
| r150 | SCROLL | 26 861 | 29 205 | 29 095 | 1.087 | 1.083 | 3 151 · 1 758 · 1 807 | 1.000 each | 4 · 2 · 2 |
| r150 | SCROLL-JUMP | 4 134 | 3 544 | 3 589 | **0.857** | 0.868 | the jump | 1.170 · 1.093 · 1.093 | 4 · 2 · 2 |

Rows: `lab/want-message/rows/ask-floor.jsonl` on `claude/ask-depth-below-four-metrics` `5905eb1c2`; `summary.py` prints the table's
medians. The depth before every gesture read 4 in every arm.

~~**By the pre-registered rule: the floor is 2.**~~ *Corrected 2026-12-25 (its review's B1; the rerun below):* the rule's two
margins for F2 rest on four rounds that settle neither, and twelve do not settle them either: the floor stays 4. F2 survives every rule-out: no slowest step at r40 over F4's, no `x taken`
over F4's, no wait over 1.10 of F4's (the closest r150 SCROLL, 1.087); and its r150 SCROLL-JUMP is 0.857 of F4's. F1 is
ruled out twice: r40 JUMP at 1.113 of F4's (wait and slowest step), and r40 SCROLL-JUMP's `x taken` at 1.266 against 1.170.
*How settled (measured, per visit):* r150 SCROLL-JUMP F2 3 360–3 778 ms against F4 3 911–5 526, no overlap, but the
median's margin to the 0.90 bar is 0.04; r150 SCROLL F2 28 752–29 863 against F4 26 663–27 253, every F2 visit slower;
F1's `x taken` at r40 SCROLL-JUMP 1.266 on all four visits against 1.170 on all four. F1's r40 JUMP is bimodal on every
arm (898 ms or 2–3.4 s a visit), so that rule-out alone would not settle it; the bytes one does.

**Against the predictions (derived above).** *Held:* r150 JUMP ties; r40 SCROLL-JUMP F2/F4 0.624, in 0.45–0.65; r40
RETURN and SCROLL within 1.10 at F2; the r150 sums within 1.10; the slowest step lower at 2 on r150 (1 758 against 3 151
on SCROLL). *Refuted:* r40 JUMP did not tie (F2 0.414; the depth read 4 before the jump, so the floor reached the jump's
own asks once the first head landed: not explained further here); r150 SCROLL-JUMP gained less than predicted (0.857
against 0.45–0.65); F1 did not lose r40's slowest step (854 against 1 692 ms on RETURN) — at depth 1 a want is taken as
a run (`inRun >= askDepth()`), 3 messages up against 18 — and lost on bytes instead; `x taken` was not the same on
every arm: lower at 2 where a jump ends a fill (1.093 against 1.170).

**The cost, measured:** at r150 the scroll's sum rises by 8.7 % (2.3 s over 27 s, every visit), while its slowest step
falls from 3.2 to 1.8 s: fewer frames owed at once spread the same bytes more evenly over the scroll. The list trial's A\*
gave 1.08 there too.

**The 50 kB r150 DOWN, once (rows `ask-floor-small.jsonl`):** A4 678 ms, F4 513, F2 510; depth at the end 8 on F4 and
F2, as rerun 2's: the floor does not reach small frames, where the formula is over 4. F2's visit is the only non-`VOID`
one.

*Withdrawn 2026-12-25 for the rerun's verdict below; kept as written:* **Verdict, scope: this rig, 16×16 stand-in frames at `dbts_b1`'s 2.08–2.20 MB, links r40 and r150 at 20 Mbit/s with a
170-packet queue and no loss, headless Chromium on a 4-core container, the relay overrunning its queue on r150 for every
arm.** With its floor at 2 once the link is timed, the depth by the link takes 2 on large frames on both links: a jump
behind a scroll waits 0.62 (r40) and 0.86 (r150) of the fixed 4's, the server writes fewer bytes past it (1.09 against
1.17 for each byte taken), and r150's scroll takes 8.7 % longer in sum with its slowest step halved. A floor of 1 sends
more bytes for each byte taken on r40. Not measured: a real decode, a phone, a link whose rate changes, the opening's
asks before the link is timed (4 in every arm), groups of 8.

### Rerun: the two margins (pre-registered 2026-12-25, by the floor's fixing session, before its first counted row)

*Why (measured, the four rounds above):* F2 is admitted on r150 SCROLL-JUMP at 0.857 (bar 0.90) and kept on r150 SCROLL at
1.087 (bound 1.10), and four rounds settle neither: one round crosses each bar (0.916, 1.120), and the resampled interval
below crosses each (0.641–0.931, 1.064–1.113). *Decides:* whether the floor is 2 or stays 4.

**Rig and fixtures** as above, unchanged: `lab/want-message/` at `claude/ask-depth-below-four-metrics` `8b82f3c20` (the
counted rig `b07970606` and `interval.py`, nothing else). Link r150 only; cells SCROLL-JUMP and SCROLL only; arms F4 and F2
interleaved by `lab/order.mjs` (F1 stays out, ruled out on bytes); 8 new rounds, numbered 4–11, rows
`lab/want-message/rows/ask-floor-rerun.jsonl`, pooled with the 4 counted rounds' r150 rows of those cells. Another
container than the first four rounds (4 cores, the same split: server, page host and browser on 3, the relay on the 4th).

**The rule, fixed before any row.** For each cell, the ratio is F2's median wait over F4's over the 12 pooled rounds (the
jump on SCROLL-JUMP, the sum of steps on SCROLL). Its interval: the 2.5th and 97.5th percentiles of 20 000 draws, each the
median of F2's waits resampled with replacement over the median of F4's resampled the same way, each arm resampled on its
own, Python's `random.Random(1)` (`interval.py`). A cell is **settled F2's way** when the interval lies wholly under its bar
(SCROLL-JUMP 0.90, SCROLL 1.10), **against F2** when wholly over, else **not settled**. F2 is kept only if both cells settle
its way; settled against F2 or not settled after these 12 rounds, the floor stays 4: `ASK_FLOOR` is removed, PR 874 closed,
the reason here. No round past 12. Every visit reported; a failed visit is left out and not replaced; the verdict on all
rows and on the non-`VOID` ones (`--all`) must agree, else not settled. The 8 new rounds alone are reported, not deciding.

**Predicted (derived, from the four rounds' spread):** with three times the rounds the interval narrows by about √3;
SCROLL-JUMP's upper end near 0.88–0.90, so it may settle F2's way; SCROLL's interval near 1.07–1.10, its upper end at the
bound, so likely not settled, which keeps the floor at 4.

#### Results (2026-12-25, counted): not settled, the floor stays 4

32 new visits, rounds 4–11, F4 and F2 interleaved (rows `ask-floor-rerun.jsonl`, all at `5cd51786c` on
`claude/ask-depth-below-four-metrics`), pooled with the 16 r150 rows of these cells from the four counted rounds; none
failed, none `VOID`, so all rows and the non-`VOID` ones give the same. The depth read 4 before every gesture, and at the
end 4 on F4 and 2 on F2 in every visit. `python3 lab/want-message/interval.py rows/ask-floor.jsonl rows/ask-floor-rerun.jsonl`
prints the table (measured; the interval derived as pre-registered):

| r150 cell | bar | F2/F4, 12 rounds | 95 % interval | per round 4–11 | the 8 new alone | settled? |
| --- | --- | --- | --- | --- | --- | --- |
| SCROLL-JUMP (the jump) | 0.90 | 0.861 | 0.742–**0.936** | 0.819 · 0.688 · 0.776 · 0.883 · **1.042** · 0.711 · **0.950** · **0.991** | 0.846 (0.713–0.985) | no |
| SCROLL (the sum) | 1.10 | 1.079 | 1.075–**1.102** | 1.074 · 1.096 · 1.064 · **1.115** · 1.096 · 1.088 · 1.075 · 1.091 | 1.079 (1.076–1.102) | no |

Per visit, rounds 4–11 (measured, ms): SCROLL-JUMP F2 3 520–3 600, F4 3 444–5 129; SCROLL F2 28 891–29 659, F4
26 588–27 274. F2's jump is steady at about 3.56 s; F4's spreads from 3.4 to 5.1 s, so the ratio is set by F4's spread,
and three of the eight new rounds have F2 within 0.10 of F4 or over it.

**By the pre-registered rule: not settled on either cell, so the floor stays 4.** `ASK_FLOOR` is removed (the downloader
and its tests are PR 839's again) and PR 874 closed. What does hold, measured on every visit: F2 makes r150's scroll
slower in sum (every F2 visit 28.9–29.7 s against F4's 26.6–27.3 s) while halving its slowest step (1.8 against 3.2 s), and
its jump behind the scroll is steadier, not reliably shorter. *Against the prediction:* SCROLL-JUMP did not settle F2's way
(its interval's upper end 0.936, not 0.88–0.90); SCROLL was not settled, as predicted.

*A limit of these rows (measured):* the m1 test below ran three times, about 08:07–08:09 UTC, on the same 4 cores during
round 4's SCROLL pair. Without round 4: SCROLL-JUMP 0.883 (0.708–0.958), SCROLL 1.080 (1.076–1.106), the same verdict.

*m1, the floor's own test (2026-12-25, `65d60f13e`, removed with the floor):* a 15 ms trip with 400 ms frames, where the
formula gives ⌈0.95 × (1 + 15/400)⌉ = 1, held the depth at 2; `ASK_FLOOR = 1` failed it (depth 1), `ASK_FLOOR = 4` failed it
and the two other floor tests (depth 4); unmutated, `downloader.test.mjs` exit 0.

**Verdict, scope: this rig, 16×16 stand-in frames at `dbts_b1`'s 2.08–2.20 MB, link r150 at 20 Mbit/s with a 170-packet
queue and no loss, headless Chromium on two 4-core containers (rounds 0–3 and 4–11), the relay overrunning its queue on
r150 for every arm.** A floor of 2 under the depth by the link is not shown to shorten the jump behind a scroll by a tenth,
and it lengthens the scroll's sum by about 8 %, near the 10 % bound: twelve rounds settle neither, so the depth keeps PR 839's
floor of 4. Not measured: r40 past the four rounds, a real decode, a phone, a link whose rate changes.
