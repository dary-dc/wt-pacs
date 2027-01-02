# Which way of setting W costs least over the six links

*Question, one:* of the ways to set the QUIC send window W that bound what is ahead of a wanted frame (a fixed 2, 4 or
6 MiB, or W from the handshake's round trip), which costs the reader least over the six links, today's controller and
with PR 1108's BBR fix as a second factor? Protocol written 2027-01-02 by this row's session, before any counted row; a
host check runs uncounted beside its writing. The cause and the ways are the ledger's
`docs/queue/LIST-W-CAUSE/page.md` (theory and the lists-only trial's rows, no run; reviewed "holds",
`docs/queue/LIST-W-CAUSE-REVIEW.md`). The trial whose rig, fixtures and corrections this reuses:
[`lists-only-against-today.md`](lists-only-against-today.md).

**The decision it informs.** W is 6 MiB, fixed, today (the owner, 2027-01-01). Outcomes, and what each leads to:

* every other way the same as 6 MiB within the spread, or faster only where a loss elsewhere outweighs it: **6 MiB
  stands**;
* 4 MiB faster at c55 and f140 and the same elsewhere, its fill at f140 within 10 % of 6 MiB's: **4 MiB proposed back to
  the owner**, with the server places it would no longer fill (LINKS-BY-WHERE-THE-SERVER-IS's six cells);
* 2 MiB faster at c55, slower at f140: **the trade named** (cellular near against fast far), the owner's;
* the handshake rule faster than every fixed W where the fixed ones differ: **the rule named as the option** for a
  server far from its readers;
* with PR 1108, the arms the same within the spread where they differ today: **the W cost at c55 is the controller's**,
  and lands with PR 1108, not with a W.

## 1 · Arms, rig, fixtures

| arm | tree | server flags (each also `--congestion bbr-bound --initial-window-bytes 240000`) |
| --- | --- | --- |
| **T**, today | `claude/release-v0` at `8f4e57e668`, `--release` | none more |
| **L6**, **L4**, **L2** | `claude/list-w-arms` (the trial's tree, `27eebeff2a`, with a lab lever), `--release --features lab-levers` | `--send-window-bytes` 6, 4, 2 MiB |
| **LH**, W from the handshake | the same | `--send-window-from-handshake 400`: W = 400 Mbit/s × (h + 25 ms) + 128 KiB, set once as the session's link is built, h quinn's round trip then |
| **B6**, **B4**, **B2**, **BH** | `claude/list-w-arms-with-1108`: that tree with PR 1108's branch (`claude/bbr-bandwidth-sample`, `172c116c81`) merged; one conflict, `scripts/patch_crate.sh`, resolved by applying both patches, `delivery-rate-sample` last (`--check` applies) | as L6, L4, L2, LH |

The B arms run on **c55, c725 and f140** only (the cause's §3: where PR 1108 changes C, and f140 where it says it does
not); every other arm on every link. The handshake rule's W, **theory** (the cause's §4): r40 3.38, r150 8.88, c725
2.68, c55 4.13, f230 1.88, f140 8.38 MB; the rows record the W and h each visit set.

**Rig.** The trial's, [`against-today.mjs`](../../../lab/want-message/against-today.mjs), run per round by
[`w-arms.sh`](../../../lab/want-message/w-arms.sh), with its corrections (the relay's queue log; arms interleaved by
`lab/order.mjs`'s Williams rows seeded by round, over the arms each link runs; one relay a visit;
`lab/scripts/link_impair.py` and its lateness rule; one 4-core cloud container, node, Chromium and the servers on cores
0–2, the relay on core 3). **One change, for the host:** one server process alive at a time, started before its visit
and stopped after it (the trial kept every arm's server up, three then, nine here). The static hosts, one per tree,
stay up. **And one after the host check, before any counted row:** node and the Chromium it launches pinned to cores
0–2 (`w-arms.sh`; the trial pinned the servers and the relay but not the browser, which ran on the relay's core too).

**Links** the trial's six: r40 and r150 (20 Mbit/s, 20 and 75 ms one way, 170 packets), c725 and c55 (103 Mbit/s, 13
and 27.5 ms, 725 ms), f230 and f140 (230 Mbit/s, 5 and 70 ms, 200 ms). No loss but the queue's. **Fixture:** `dbts_b1`'s
50 frame sizes padded to 2.08–2.20 MB (`series.mjs`), trivial decode. **Cells:** FLICK, JUMPS, BURST, OPEN-SCROLL,
RETURN, as the trial's `CELLS`. SMALL and the exact press are not run (the brief's cells; small frames are another
question).

**Measures, per visit:** the trial's (every step's wait, from memory or from the server, link idle while waiting,
bytes, frames twice), read by [`against_today.py`](../../../lab/want-message/against_today.py) `--pairs`; the frames
landed between a stop's input and its wanted frame (the cause's `ahead.py`, copied beside the rows); the visit's end
`path.cwnd` and `rtt_us`.

## 2 · Host, rounds, rule

**Where the host saturates.** A visit is VOID when the relay was late (p99 over 1 ms); kept and reported by arm, never
counted. A link or a cell-and-arm past one in four VOID is where the host saturates: nothing is claimed there. The
one-in-ten reading is reported beside it. *The host check* (uncounted, round 900, FLICK and OPEN-SCROLL at f230 and
f140, arms T, L6, L2, B6 where run): its VOID count against the trial's (f230 4 of 9, f140 0 of 9 in its check; 9 % and
11.3 % counted) says whether one server a visit helped; a link past one in four in it is not run.
*Run 2027-01-02 12:27–12:50 UTC* ([`rows/w-arms-host-check.jsonl`](../../../lab/want-message/rows/w-arms-host-check.jsonl),
**measured**, arms T, L6, L2, LH and B6 at f140). Round 900, one server a visit, browser unpinned: f230 VOID 5 of 8,
f140 6 of 9 (relay p99 up to 5.9 ms), worse than the trial's check on this container's slower host: one server a visit
did not help. Round 901, the browser pinned off the relay's core: **f230 2 of 8, f140 0 of 10** (p99 under 1 ms in
every f140 visit). Both links run, every claim there with its VOID count by arm.

**Rounds.** No pilot: the trial's pilot and counted rounds on these cells, links and the arms it shared (L6, L2, T) are
the spread; its pilot asked 6 rounds for 458 of 487 pairs and its ten rounds carried every claim above. **Ten rounds,
0–9**, about 2.4 h each (210 visits of about 40 s), cut at **2027-01-03 16:00 UTC**; a round that cannot end by then is
not started, and the rounds run are reported. Fewer than six: nothing is claimed.

**Rule** (the trial's). For each pair and judged step (the stop; JUMPS's three and BURST's six apart; RETURN both), the
difference by round (a step never shown counted at 15 s), its median and 95 % t-interval: a **gain** when wholly under
0, a **loss** when wholly over, else **the same within the spread**. Pairs, each against 6 MiB: **L4 − L6, L2 − L6,
LH − L6, T − L6**; and at c55, c725, f140 **B4 − B6, B2 − B6, BH − B6**, and the factor **B6 − L6, B4 − L4, B2 − L2,
BH − LH**. *Which way costs least:* the way with no loss against 6 MiB on any claimed step and the most gains; a way
with a gain and a loss names both, with their links.

## 3 · Predictions, before any counted row

The cause's §5 (**derived** there from the trial's rows and quinn's code), against 6 MiB:

1. **r40, r150, f230:** every arm the same within the spread on every cell, under either controller. *Refuted by* a
   difference over the spread not traced to the host.
2. **c725:** every arm the same within the spread; 3 frames ahead in at most one visit in five of L6 and L4, none of L2.
   *Refuted by* a difference over the spread.
3. **c55, today's BBR:** on FLICK, JUMPS's second and third and BURST's later bursts, L2 −0.11 s on average (−0.17 s as
   a median by round), L4 and LH −0.03 s (within the spread); L2 never more than 2 frames ahead, L6 up to 4. *Refuted
   by* L2 not faster, or L4 more than one frame (0.17 s) faster.
4. **c55 with PR 1108:** every B arm the same within the spread, each faster than its own L: B6 −0.16 s, B4 −0.13 s,
   B2 −0.05 s on those steps; end rtt about 110 ms, in flight about 2 × R·m. *Refuted by* B6 − B2 a loss beyond the
   spread, or an end rtt over 165 ms in most visits (then the rig's acknowledgements differ from PR 1108's model).
5. **f140, either controller:** JUMPS's second and third and FLICK, L4 −0.07 s (−0.04 s if its fill falls short), L2
   −0.00 to −0.03 s, LH +0.07 s. BURST's later bursts and OPEN-SCROLL: L2 slower by 0.19–0.34 s, L4 the same as L6
   within 10 %. PR 1108 changes no f140 difference. *Refuted by* L4 not faster than L6 on JUMPS, or slower on the fill by
   over 10 %.
6. **RETURN:** the same within the spread everywhere but f140, where L2 is the slowest.
7. **T − L6** as the trial measured: T slower on the gestures that wait on the wire at r40, r150, c725, c55 and f230,
   the same at f140.
