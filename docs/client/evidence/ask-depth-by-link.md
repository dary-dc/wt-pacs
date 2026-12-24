# Does the want's ask depth follow the link?

The question: does the browser's `askDepth` set by the link, `D = ⌈U(1 + RTT/Tf)⌉`, `U` 0.95
([`../../adr/client-window-depth.md`](../../adr/client-window-depth.md), accepted), shorten a reader's wait where the fixed
4 leaves the link idle, and cost nothing where 4 already fills it?

## Built (2026-12-24)

`client/transport/downloader.js` `askDepth()`, the default when the lab's `askDepth` key is unset:

* **`Tf`**: the median of the last 8 gaps between frame arrivals, the ADR's. *Measured, calibration:* the first build took
  `Tf` from the opening run's goodput and reached depth 5, not 9, on the small-frame cell below: that run's goodput is the
  congestion window opening, not the link.
* **`RTT + Tf`**: the shortest wait of an ask sent while nothing was owed (no ask, no run), its whole trip.
* Within [4, 16]: 4 is the old constant, the floor until 8 gaps and one such ask are timed; 16 is what the server takes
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

**Rig.** `lab/want-message/` at `claude/ask-depth-by-link-metrics` (the far jump's rig: one viewer a visit, Chromium headless,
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
DOWN 684 ms at A4, 639 at L, depth 5. On `Tf` from the gaps: DOWN 688 ms at A4, 519 at L, depth 9. Rows: `lab/want-message/rows/ask-depth-calibration.jsonl` on `claude/ask-depth-by-link-metrics`.
