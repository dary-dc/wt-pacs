# Lists only against today, on the product's viewer

*Question, one:* does the version with lists only (`docs/WIRE.md` §The list: the list is the only message that asks for
frames) keep the gains the first trial measured against today ([`list-against-today.md`](list-against-today.md) on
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
of 6 MiB is LINKS-BY-WHERE-THE-SERVER-IS's (reviewed); the branch's own default is 4 MiB and is not run. Each page is
served as its tree's `server/dev-server.py` serves it, with no query but the cell's.

**Rig.** [`lab/want-message/against-today.mjs`](../../../lab/want-message/against-today.mjs), run per round by
`against-today.sh`: the first trial's, with its corrections (the relay's server→client queue log; arms interleaved by
`lab/order.mjs`'s Williams rows seeded by round; one relay a visit, `lab/scripts/link_impair.py` and its lateness rule;
one 4-core cloud container, node, Chromium and the servers on cores 0–2, the relay on core 3; nothing else runs in the
container while a visit runs). The messages the page writes up now carry each list's `resend`.

**Links** (LINKS-BY-WHERE-THE-SERVER-IS §6, its review done before this protocol):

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
f140** (LINKS-BY-WHERE-THE-SERVER-IS §6) is the pilot's VOID count on those two links with a 230 Mbit/s fill measured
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

**Rule** (`LIST-DESIGN` §9). For each pair and judged step, the difference by round (a step never shown counted at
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

From `docs/queue/LIST-IN-THEORY/page.md` on the ledger (**theory** and **derived** there; BBR keeps about one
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

## 4 · Results

*Rows land in [`rows/lists-only-against-today.jsonl`](../../../lab/want-message/rows/lists-only-against-today.jsonl)
as they are measured; this section is written after the last counted round.*
