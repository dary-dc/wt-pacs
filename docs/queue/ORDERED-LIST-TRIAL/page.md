*Copied from `claude/ordered-list-trial` `598aff2a70`, `docs/transport/evidence/list-against-today.md`; links there are the branch's.*

# The ordered list against today, on the product's viewer

*Question:* is the design (the ordered list with the shallow send buffer, `docs/WIRE.md` §The list), whole and with the
shallow buffer alone, faster than today for a reader, and slower anywhere? *Decides:* which goes to the owner for
adoption; a loss is named with its gesture and link. Protocol written 2026-12-30 by the trial's session, before any
counted row; the pilot (rounds 100–101) runs uncounted beside its writing.

## 1 · Arms, rig, fixtures

| arm | tree, binary and page | server flags | page |
| --- | --- | --- | --- |
| **T**, today as deployed | `claude/release-v0` at `8f4e57e668` | `--congestion bbr-bound --initial-window-bytes 240000` | as served |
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
over the landed frames' own); frames handed twice. Read by [`against_today.py`](../../../lab/want-message/against_today.py) (`landed`); dials; first picture; SMALL's every frame viewable.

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

**After the pilot, before any counted row** (2026-12-31 02:55 UTC, the trial's session). The pilot's two rounds
(`against-today-pilot.jsonl`, read by `against_today.py --visits`) ask for 39 rounds, driven by BURST's third burst at r150
(39) and r40 (22) and RUN at r150 (14); every other judged step asks for 6 to 8. At about 1.5 h a round, the cut allows
about 11, so those three are reported as they stand. VOID visits ran 13 of 90 at c725 (T-cubic 6 of 18, the other arms 0
to 3 of 18), 3 of 54 at f20, and none at r40 or r150. *Amended:* VOID visits are still left out of the counts, and are now
reported by arm. A link is where the host saturates when more than one visit in four is VOID, not one in ten.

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

## 4 · Results

*None yet.* Raw rows: [`lab/want-message/rows/`](../../../lab/want-message/rows/) (`against-today-pilot.jsonl`,
`against-today.jsonl`).
