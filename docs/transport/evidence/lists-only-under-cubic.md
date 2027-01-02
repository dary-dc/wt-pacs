# Lists only under Cubic, on links with a long network queue

*Question, one:* does lists only (`docs/WIRE.md` §The list) keep the gains it measured against today under
`bbr-bound` ([`lists-only-against-today.md`](lists-only-against-today.md) §4) when the controller is Cubic and the
network queue is long (c725, c55), at a send window W of 2, 4 and 6 MiB? The design may not depend on the controller.
Protocol, theory and predictions written 2027-01-02 by this page's session before any counted row; one smoke visit a
side (T and L6, FLICK, c725, round 900) and the pilot (rounds 100–101) run uncounted beside its writing.

**The decision it serves:** W, and whether lists only can be adopted without a controller it relies on.

* *Every W keeps its gains under Cubic* (no step that gained under `bbr-bound` is worse than the same within the
  spread): W is chosen on the far links alone (f140 wants 6 MiB).
* *The gain shrinks as W grows, no W loses to today* (the theory below): the design holds under Cubic, but what it
  gains there is bought by a small W. W is then a trade between far fast links and long Cubic queues, which favours a
  W set from the round trip.
* *Some W loses to today on some step:* at that W the design depends on the controller and is not adoptable as a fixed
  value; the loss gets its fix row before this page's row ends.

## 1 · Arms, emulator, rig, fixtures

| arm | tree and binary | server flags |
| --- | --- | --- |
| **T**, today under Cubic | `claude/release-v0` at `8f4e57e668`, `--release`, default features | `--congestion cubic-restart --initial-window-bytes 240000` |
| **L2**, **L4**, **L6**, lists only at W = 2, 4, 6 MiB | `claude/ordered-list-only-trial` at `382e57a91e` (the trial's tree; this branch adds the rig's arms only), `--release --features lab-levers` | T's and `--send-window-bytes` 2, 4 or 6 MiB |

`cubic-restart` is the Cubic the first trial ran (quinn's Cubic, slow start restarted after an outage only;
`server/src/transport/restart.rs`). 4 MiB is the branch's own default (`UNDER_WAY`) and never ran before.

**The emulator (checked 2027-01-02 11:58 UTC, before any row).** The kernel's `tc netem` is not available in this
container: with `CAP_NET_ADMIN` held and `iproute2` installed for the check, `tc qdisc add dev lo root netem delay 1ms`
answers `Error: Specified qdisc kind is unknown.` (kernel 6.18; `tbf`, `htb` and `pfifo` are accepted, none of which
delays). So the links are the trial's user-space relay (`lab/scripts/link_impair.py`), one a visit on core 3, with its
lateness rule: a visit whose relay was late by p99 over 1 ms is **VOID**, kept and reported by arm, never counted.
The first trial found that this relay cannot carry today's Cubic queue on FLICK at c725 (all VOID); the pilot says
where it stands here.

**Rig.** The trial's, unchanged but for the arms ([`against-today.mjs`](../../../lab/want-message/against-today.mjs),
`CONGESTION` and `L4`; `against-today.sh`, `ARMS`): arms interleaved by `lab/order.mjs`'s Williams rows seeded by
round, one 4-core cloud container, node, Chromium and the servers on cores 0–2, nothing else running. Read by
[`against_today.py`](../../../lab/want-message/against_today.py), which now also pairs L4.

**Links:** c725 (103 Mbit/s each way, 13 ms one way, a 725 ms network queue) and c55 (the same, 27.5 ms one way). No
loss but the queue's. **Fixtures:** the trial's: `dbts_b1`'s 50 frame sizes padded to 2.08–2.20 MB, the view's memory
window 15 frames; for SMALL 600 frames of 50 000 B. The decode is trivial.

**Cells:** the trial's FLICK, JUMPS, BURST, RETURN and SMALL, unchanged: the ones where lists only gained on today at
c725 or c55. Left out, because every arm painted them from memory there in the trial (4 ms) or they gained nothing on
these links: JUMP, NORMAL, RUN, TURN-CLOCK, OPEN-SCROLL.

**Measures:** the trial's (§1 there): every step's wait, a paint from memory or from the server, frames handed twice,
bytes arrived for each byte of the frames landed, dials, the server's `path` (round trip, `cwnd`, losses) at the
session's end.

## 2 · Theory: what is ahead of a wanted frame (before any counted row)

**Derived** from the list's theory page on the ledger (`claude/work-ledger`; §1, §2.1, §4, reviewed and fixed). R = 12.875 MB/s,
m = 26 ms (c725) and 55 ms (c55), a = 25 ms (the receiver's acknowledgement delay bound), F ≈ 2.15 MB, the network's
buffer B = 0.725 s × R = 9.33 MB, today's W_t = 10 MB (quinn's default).

*Today at a stop* is in its asks mode: four frames owed, the new one behind the other three. What is ahead is 3F
whatever the controller, because the page counts it: **F/2 ÷ R + 3F ÷ R + F ÷ R = 4.5 F ÷ R = 0.75 s on both links**,
as under `bbr-bound` (the trial measured 728–799 ms).

*Lists only at a stop:* ahead of the wanted frame are the rest of the frame being written (F/2) and every byte already
written, which the shallow send buffer (64 KiB) puts in the network at once. Under a controller that keeps the queue
short that is little. **Cubic grows its window until the network's buffer overflows, so the only bound is W:** bytes
written and not freed are at most W, of which R (m + a) are on the wire or awaiting their acknowledgement, so the
network queue holds Q = min(B, W − R (m + a)), and W is never large enough here to reach B (so no loss and no cut):

| | R (m + a) | Q at W = 2 MiB | 4 MiB | 6 MiB |
| --- | --- | --- | --- | --- |
| c725 | 0.66 MB | 1.44 MB, 112 ms | 3.54 MB, 275 ms | 5.63 MB, 438 ms |
| c55 | 1.03 MB | 1.07 MB, 83 ms | 3.16 MB, 246 ms | 5.26 MB, 409 ms |

The stop's wait is m + (F/2 + Q + F) ÷ R: **0.39 s at 2 MiB, 0.55 s at 4 MiB, 0.71 s at 6 MiB, on both links**; m
cancels against R (m + a). So against today (0.75 s): **L2 −0.36 s, L4 −0.20 s, L6 −0.04 s**, and each 2 MiB of W
costs 2 MiB ÷ R = 0.163 s. Under `bbr-bound` the trial measured L2 and L6 both about 0.42 s at c725: there W is not
reached (BBR keeps about one bandwidth-delay product queued), here it is. Today loses its gain to nothing under Cubic
at these stops; lists only loses it to W.

*This assumes W is full when the stop comes:* the list keeps writing while the window has frames unsent (FLICK,
JUMPS's later steps, BURST's later bursts and RETURN's return all come while a fill runs), and Cubic's window, grown
in the opening fill, is at least W (quinn stops growing it only when the sender is held back by W). The rows' `path`
(round trip at the session's end: m + Q ÷ R) checks it: **L6's about 0.46 s at c725**.

*At rest* (JUMPS's first step, BURST's first four, RETURN's first, 3 s after the opening fill) nothing is queued in any
arm: every arm waits m + F ÷ R, the same.

*SMALL's jump* (1 s after the first picture, in the opening fill, frames of 50 kB): today is in its fill mode and its
ask passes every unsent fill byte but not the network queue Q_t = min(B, cwnd − R (m + a)), which grows with Cubic's
slow start (at 1 s into the fill, between about 4 and 9 MB: 0.3 to 0.7 s). Lists only waits m + Q ÷ R, Q as the table
but for what slow start has reached by then: at most 0.14, 0.30 and 0.46 s. *SMALL's every frame viewable* is the
fill's throughput: W binds nowhere (R (m + a) + 128 KiB is under 2 MiB on both links), so the three W are the same,
and today sends frames twice in its fill.

## 3 · Host, pilot, visits, rule

**Where the host saturates.** A link with more than one visit in four VOID is where the host saturates and nothing is
claimed there; so is a cell whose arm has more than one in four VOID (the trial's correction, by cell and arm).

**Pilot** (uncounted, rounds 100–101, every cell, link and arm). For each cell, link and pair on each judged step, with
`s` the paired differences' standard deviation and δ the larger of 100 ms and a tenth of the second arm's median, a
cell needs `n = ⌈(2.1·s/δ)²⌉` rounds, at least 6. Rounds run whole, as many as the largest `n` asks, cut at **2027-01-02
23:30 UTC** (no round starts that cannot end by then); a cell short of its `n` is reported as it stands and says so.

*The pilot restarted pinned (2027-01-02 12:20 UTC).* Its first 19 visits ran with node and Chromium free to use core 3,
where the relay runs (`against-today.sh` pinned only the servers and the relay; the trial's session pinned node by
hand): 5 of 19 VOID, relay p99 up to 1.36 ms. They are kept apart
([`rows/under-cubic-pilot-unpinned.jsonl`](../../../lab/want-message/rows/under-cubic-pilot-unpinned.jsonl)), counted
nowhere; the script now runs node on cores 0–2, as §1 says, and the pilot reran from round 100.

**After the pilot, before any counted row** (this page's session). The pinned pilot's two rounds
([`rows/under-cubic-pilot.jsonl`](../../../lab/want-message/rows/under-cubic-pilot.jsonl), read by
`against_today.py --visits` into `under-cubic-pilot.txt`) ask for 6 rounds on every one of their 138 judged pairs, so
**6 counted rounds (0–5)** run. VOID visits: c725 2 of 40, c55 1 of 40 (L2 and L6 one each at c725, L2 one at c55),
under one in ten: both links run.

**Rule** (the trial's). For each pair (L2 − T, L4 − T, L6 − T, L4 − L2, L6 − L4, L6 − L2) and judged step, the
difference by round (a step never shown counted at 15 s), its median and a 95 % t-interval: a **gain** when wholly
under 0, a **loss** when wholly over, otherwise **the same within the spread**. *The gains kept at W:* every step
where the trial found L2 − T or L6 − T a gain at c725 or c55 is a gain of L_W − T here. *A failure of the design at
W:* any step a loss of L_W − T.

## 4 · Predictions, before any counted row

From §2 (**derived**). A predicted size holds when the measured median is within 0.1 s of it.

1. **The stops that wait on the wire** (FLICK's stop, JUMPS's 2nd and 3rd, BURST's 5th and 6th, RETURN's 2nd): T
   about 0.75 s; L2 about 0.39 s, L4 0.55, L6 0.71. L2 − T and L4 − T gains (−0.36, −0.20 s); L6 − T the same within
   the spread or a gain under 0.1 s; **never a loss**. L4 − L2 and L6 − L4 losses of about 0.16 s, L6 − L2 of about
   0.33 s. *Refuted by* an L_W − T loss, L2 − T not a gain, or L6 − L2 not a loss (W then not reached under Cubic).
   BURST's later bursts are the least sure (under `bbr-bound` their L waits were 0.30–0.47 s, not the formula's).
2. **At rest** (JUMPS's 1st, BURST's 1st to 4th, RETURN's 1st): every pair the same within the spread.
3. **SMALL's jump:** L2 − T a gain; L6 − L2 a loss of at most 0.33 s; L4 − T and L6 − T: theory does not fix the sign
   (it rests on how far Cubic's slow start has gone at the jump). *Refuted by* L2 − T not a gain.
4. **SMALL's every frame viewable:** L2, L4, L6 the same within the spread pairwise; each a gain on T (the trial: −1.3
   and −3.4 s). Today lands frames twice, lists only none.
5. **`path`:** L_W's round trip at the session's end about m + Q ÷ R (c725: 0.14, 0.30, 0.46 s); no loss in any L arm
   after the opening fill; T's losses in its opening fill at c725 (10 MB written against the 9.67 MB the link, R m, and its
   buffer hold), none or few at c55 (10.04 MB).
6. **VOID:** T's at c725 the most, as in the first trial, because its queue is the deepest.
