# Option C in the lab: one session, the exact frame ranked first

Queue row EXACT-RACE-C (`claude/work-ledger:docs/queue-2026-11-30.md`): option C of
`claude/work-ledger:docs/queue/EXACT-PATH-OPTIONS/page.md`, built in the lab, held against its own floor stage by stage.
Branch `claude/exact-race`, from `claude/exact-levers` at `2e5918039`, whose runner, stamps and levers it reuses.
**The product is untouched**: no file under `server/`, `client/` or `common/` changes; EXACT-RACE-RUN races it against
A at its best by the page's protocol (§6).

## What it is

```
                         one QUIC connection, one congestion window
 page ─ view downloader (owner) ══ WebTransport ══ relay ── view series' server (4433)  ┐ loopback,
        exact downloader (guest) ─┘ BroadcastChannel  │  └─ exact series' server (4434) ┘ scripts/demo-pair.sh
                                                      └ exact media streams at a quinn priority above the view's
```

| part | what it does | where |
| --- | --- | --- |
| **relay** | the one peer the page dials. At a session's accept it dials both product servers (the view's with the session's query, so the opening fill rides through); each control stream the page opens is joined to a new control stream on the server its first byte names (0 the view, 1 the exact); each media stream a server opens is relayed on a page stream that starts with that byte, the exact one at `--exact-rank` (1; 0 is C unranked) above the view's 0. Its browser-facing connection takes `series-server`'s own tuning flags and defaults | `src/main.rs`, `one-session-relay` |
| **session module** | served in place of `client/transport/ts/dist/session.js` (the runner's route). The view downloader's session owns the WebTransport, reads the view's streams itself and opens the exact control stream when the guest first asks; the exact downloader's session is its guest, the FoD messages one way and the exact stream's bytes the other over a `BroadcastChannel` (a copy each chunk). A dial whose URL query holds `one=exact` is the guest | `one-session.ts`, `dist/session.js` by `build.sh` |
| **runner** | `lab/exact-levers/run.mjs`, its C arms: `C`, `Cunranked`, `Cpause`, `CwarmTile`, `Call`; the pair started as for A, then the relay, then both transport files pointed at it | `lab/exact-levers/run.mjs` |

What a product C would be and this is not: the series named inside the product's wire and one server session holding
both stores (here the relay holds two server sessions); the guest's hop (one worker would hold both series). The
relay's hop to the servers is loopback, outside the shaped link; its cost is a stage of its own (§Floors).

```bash
PATH=$PWD/lab/av1/.venv/bin:$PATH scripts/demo-series.sh OUT dbts_b1
lab/av1/.venv/bin/python lab/exact-levers/warm.py ingest/.build lab/av1/data/dbts_b1 lab/exact-levers/warm
cargo build --release -p series-server && lab/exact-race/build.sh
node lab/exact-levers/run.mjs OUT dbts_b1-q8-g1 --arms base,C,Cunranked --rounds 10 \
  --link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20" --out rows.jsonl
node lab/exact-levers/summary.mjs rows.jsonl
```

## Floors, written before the rows (2026-12-06)

The wire stage, from the downloader's ask to the exact frame's last byte, s (**derived**, `floors.py 2148202 6574218
1878348`, the model and the procedure of `lab/exact-levers/README.md`: one exact frame of 2 148 202 B, a jump's backlog
of 14 view frames, 1 878 348 B of four asks on the wire at the press). C at rest rides the window the view's download
grew (the product's controller restarts slow start only on a loss that closes a silence, `server/src/transport/restart.rs`,
not after idle); during a download, ranked, the bytes in flight stand in front, at most the link's rate times the loaded
round trip; unranked, it shares the link half and half with the backlog, its window grown.

| Mbit/s | RTT ms | queue ms | A rest, first | A during, first | A during, paused | C rest | C during, ranked | C during, unranked |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 | 46 | 20 | 1.10 | 2.11 | 1.98 | 1.00 | 1.02 | 1.98 |
| 18 | 46 | 800 | 1.10 | 7.61 | 7.61 | 1.00 | 1.80 | 3.38 |
| 18 | 46 | 0 | 1.10 | 2.02 | 1.89 | 1.00 | 1.00 | 1.98 |

The 800 ms row's C figures charge every round the full queue, which the view's flow keeps occupied (EXACT-LEVERS'
finding), so 1.80 s is C's floor there with the queue held full; with it empty, the 0 ms row. Two stages C adds and A
does not have, each with its floor: **the relay's hop** (a frame's bytes from the server to the relay on loopback, then
on; ~0, a copy-free hand-over of quinn's chunks) and **the guest's hop** (each chunk of the exact stream copied between
two workers by `BroadcastChannel`, ~1 ms for 2.15 MB, theory). The decode and paint stages are A's (same decoder, same
page).

## Predictions, written before the rows (2026-12-06)

* **During a download, 18 Mbit/s, 20 ms queue**, press 1: C ranked's wire 1.0–1.5 s (its floor 1.02 s, the rule's
  1.5 times), against A's base 3.19 s measured (EXACT-LEVERS): about −2 s. C unranked ~2 s, its floor 1.98 s: still under
  A, as the page's §1 says, because it needs no slow start. Press 2 the same (C's window is never cold).
* **800 ms queue**: C ranked 1.8–2.0 s against A's base 4.27 s and A paused 2.00 s; the pause adds nothing to C ranked
  (the queued view bytes are on the wire already; the unsent ones wait behind the rank anyway).
* **At rest**: C's first press ~1.0 s against A's 1.22 s (no slow start); the second press the same as A's (~1.0 s).
* **The view's refill** ends about where A's base does: the link carries the same bytes either way, and the exact frame
  takes F / R, ~0.95 s of it, in both. **Loopback**: C is the relay's and the guest's copies slower, under 20 ms on a
  press; the initial fill within its spread or a few per cent slower (the relay forwards 17 MB on the same four cores).
* **The first picture**: the relay dials both servers before it accepts the page's session, two loopback handshakes,
  under 10 ms later.

What would show the build at fault rather than C (the protocol's rule): a stage over 1.5 times its floor that the rows
do not explain, as the ask stream of 2026-10-22 was (2.25 s against 1.02 s).

## Fixtures and limits

One exact series (`dbts_b1`, 50 frames, 2560 × 3328 at 10 of 16 bits, one public dataset) and its view at Q 8, G 1.
One 4-core cloud container, headless Chromium, the servers, the relay and the browser on one host; the link is a userspace
relay (`docs/rig-limits.md` §3). No phone, no loss cell, no ultrasound clip; one view series a page.

## Results, 2026-12-06 (measured; every exact frame exact, no load failed)

Rows and summaries in `rows/` (`summary.mjs`, so a summary regenerates from its rows): `18m-46-20-after-1206.*` (base, C,
C unranked; 6 rounds, `--after 6000` so no refill is cut), `18m-46-800-1206.*` (base, C, C unranked, C with the pause; 6
rounds, `--after 6000`), `loopback-1206.*` (base, C; 6 rounds), and two kept for what they show: `18m-46-20-1206.*` (the
first 20 ms run at `--after 3000`: every C refill of press 1 was cut there, which is why `--after` exists; its last
round's during loads were lost to this session's own checkout of another branch under the runner) and the drop-log
diagnostic `18m-46-800-drops-1206.*`. Arms interleaved in a Williams order each round, both kinds of load. Wire is the
ask to the last byte, median, ms; Δ against A's base of the same round, median [95 % bootstrap interval].

| press | 18 Mbit/s, 20 ms queue: A base · C · C unranked | 18 Mbit/s, 800 ms queue: A base · C · C + pause · C unranked | loopback: A base · C |
| --- | --- | --- | --- |
| first, during | 3219 · **1091** · 2080 | 4269 · **1052** · 1052 · 2306 | 38 · 49 |
| second, during | 2282 · **1009** · 2100 | 3523 · **2184** · **1744** · 2492 | 21 · 58 |
| first, rest | 1216 · **1114** · 1108 | 1231 · **1042** · 1041 · 1042 | 16 · 20 |
| second, rest | 1009 · 1008 · 1007 | 1003 · 1004 · 1004 · 1004 | 11 · 18 |

**Δ total** (press to *✓ Lossless*), C against A's base: during a download −2124 [−2304, −1989] and −1274 [−1533, −1144]
on the 20 ms queue (first and second press), −3210 [−3258, −3183] and −1354 [−2894, −1061] on the 800 ms queue; at rest,
first press, −128 [−139, −98] and −192 [−203, −187]; second press at rest, within ±7 ms. On loopback +53 [+23, +84] on
the second press during and none resolved elsewhere.

**What it costs the view.** The view's refill of the jump ends **earlier** under C on the 20 ms queue: −438 [−562, −337]
(first press) and −322 [−1065, −262] (second); on the 800 ms queue later by +126 [+91, +353] (first) and +44 [−7, +539]
(second, not resolved). The initial fill: median 3695 ms against 3672 (20 ms), 3678 against 3663 (800 ms), 1385 against
1418 (loopback, 12 loads each): no cost resolved. The first picture was not timed here.

### Each stage against its floor (the protocol's rule: over 1.5 times is the build's fault until explained)

* **Wire, C ranked**: 20 ms queue 1.07 (1.09 s against 1.02) and 0.99 times during, 1.11 and 1.01 at rest; 800 ms queue,
  press 1 during, 1.05 against the queue-empty floor 1.00 s (the press comes at the jump after 1 s of quiet, so the queue
  is empty: `lab/exact-levers/README.md` §Procedure), press 2 during **1.21 times** the full-queue floor 1.80 s, at rest
  1.04 and 1.00. **No stage of C is over 1.5 times its floor**; the ask stream's 1.2 s trap of 2026-10-22 does not recur.
* **Wire, C unranked**: 1.05 and 1.06 times its 1.98 s on the 20 ms queue; 1.16 times on the 800 ms queue's press 1.
* **The guest's and the relay's hops**: at 18 Mbit/s the second press at rest is 1004–1008 ms in C against A's 1003–1009,
  so both hops together cost nothing resolved there; on loopback, where the host's four cores are the bottleneck, C's wire
  is +4 to +34 ms (the relay copies the 17 MB fill on the same cores and each exact chunk crosses a `BroadcastChannel`): a
  lab cost, which a product C (one worker, no relay) would not pay. Decode and paint are A's, as they should be.
* **The first press at rest, 0.11 s over the floor on the 20 ms queue** (1.11 times): A's first press at rest is 0.12 s over
  its own floor too, on both queues, and the second press of both is at its floor. *Theory*: on the 20 ms queue the
  view's fill ends in losses that leave C's window under the path's bandwidth-delay product (a 20 ms queue at 18 Mbit/s
  is 45 KB), so the exact frame regrows a little; on the 800 ms queue, where no loss cut it, C's first press is at 1.04.
* **Not explained, within the rule: C's press 2 during on the 800 ms queue**, 2.18 s, against 1.74 s with the pause
  (−0.44 s, tight in every load: 2146–2217 against 1720–1763). Ranked, the view's unsent bytes wait behind the exact
  stream whether paused or not, so theory gave the pause nothing here. Loss is not the difference: the drop log's first
  round shows 244 and 231 drops while the two frames were on the wire (`drops.py`; its second round logged no drop at all,
  the relay's log not flushed before it was killed, as in EXACT-LEVERS). Candidates not tested: the view's asks still
  going up the link beside the exact ask, its retransmissions, which quinn sends ahead of new data whatever the rank, and
  flow control. EXACT-RACE-RUN should count the pause into C's best (its press is under the full-queue floor with it).

## Verdict (scope: this host, `dbts_b1` and its view at Q 8 G 1, the cells above)

**C is built and runs at its floor**: every wire stage within 1.21 times its floor, most within 1.1, every exact frame
exact. Against A's base it is **−2.1 to −3.2 s on the first press during a download, −1.3 s on the second, −0.13 to
−0.19 s on the first press at rest, and equal at a grown window**, with the view's refill no later on the short queue
and +0.13 s on the deep one. Ranking is what buys it during a download: C unranked lands half way (2.1–2.5 s). What
this is not: the race. A at its best (EXACT-LEVERS' levers: the pause, the 38 400 B start, the warm decode) is
EXACT-RACE-RUN's other arm, on the page's cells and a loss cell, by a session that built neither; EXACT-LEVERS measured
A with all three at 2.23 s on the first press during on the 20 ms queue, so C's 1.09 s is a gap the race may confirm,
not one this row claims. Not measured here: a loss cell (the page's refutation 1), the 103 and 218 Mbit/s cells, the
first picture, memory, a phone.

## In plain words, for the owner

Today the lossless frame comes on a line of its own, which starts slow each time it has been quiet. This row built the
other design in the lab: one line for both the view and the lossless frame, with the lossless frame always sent first.
It needed no change to the product: a small relay in front of the two servers makes them look like one, and the page's
two downloaders share the one line. Measured on a simulated 18 Mbit/s phone link: pressing Lossless while the view is
downloading took 1.2 s instead of 3.3 s when the router's buffer is short, and 1.2 s instead of 4.4 s when it is deep,
because the lossless frame no longer waits for a cold start or for its share of the link. At rest it saves about a tenth
of a second; once both lines are warm it is the same. The view's other slices did not finish later on the short buffer
(0.4 s sooner) and finished 0.13 s later on the deep one. Each step was checked against what the arithmetic allows, and
none ran more than 1.21 times over, so the gain is the design's, not a fluke of this build. One thing is not explained:
on the deep buffer the second press is 0.44 s faster still if the view also pauses. This is not yet the decision: the
fair race against today's design with its own improvements switched on, and on a lossy link, is the next row's.

## The race, pre-registered (EXACT-RACE-RUN, 2026-12-06, written before any row)

Queue row EXACT-RACE-RUN, run by a session that built neither arm, by `EXACT-PATH-OPTIONS/page.md` §6. Branch
`claude/exact-race-run`, from `claude/exact-race` at `29dfdaa7a`.

**The arms.** `base` (A today, the anchor of every Δ); **A at its best**, `pauseIw` (the pause and the 38 400 B start on
the exact server); **C at its best**, `Cpause` (C ranked with the pause). The set is EXACT-LEVERS' for reading B
(`lab/exact-levers/README.md` §Verdict: a view delay bought by the exact frame is Amendment 12's order, not a cost); the
owner has not chosen a reading, so **the verdict is provisional and names reading B**. The warm decode is on neither: it
is outside the rule, not shown free, and the same code in both. Each lever alone was EXACT-LEVERS' (A) and EXACT-RACE-C's
(C); not rerun.

**The floors**, s, the wire stage (**derived**, `race_floors.py 2148202 1878348`, the model above; loss is outside it, so a
loss cell's floor is its loss-free cell's):

| Mbit/s | RTT ms | queue ms | A rest, first | A best rest, first | A best during, first | C rest | C best during | F / R |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 | 46 | 20 | 1.10 | 1.04 | 1.91 | 1.00 | 1.02 | 0.95 |
| 18 | 46 | 800 | 1.10 | 1.04 | 5.92 | 1.00 | 1.80 | 0.95 |
| 18 | 46 | 0 | 1.10 | 1.04 | 1.89 | 1.00 | 1.00 | 0.95 |
| 103 | 46 | 5 | 0.43 | 0.35 | 0.46 | 0.21 | 0.22 | 0.17 |
| 103 | 46 | 20 | 0.43 | 0.35 | 0.53 | 0.21 | 0.23 | 0.17 |
| 103 | 46 | 360 | 0.43 | 0.35 | 2.84 | 0.21 | 0.57 | 0.17 |
| 103 | 46 | 0 | 0.43 | 0.35 | 0.46 | 0.21 | 0.21 | 0.17 |
| 103 | 92 | 20 | 0.78 | 0.63 | 0.78 | 0.26 | 0.28 | 0.17 |
| 218 | 10 | 5 | 0.13 | 0.11 | 0.20 | 0.09 | 0.09 | 0.08 |
| 218 | 10 | 240 | 0.13 | 0.11 | 1.75 | 0.09 | 0.33 | 0.08 |
| 600 | 2 | 5 | 0.04 | 0.03 | 0.08 | 0.03 | 0.04 | 0.03 |

A deep queue's *during* figures (800, 360, 240 ms) charge every round the full queue: a bound, not a floor; the floor
there is the queue-0 row, as EXACT-LEVERS' review settled.

**The cells, in the order run**, 10 Williams-ordered rounds each, both kinds of load each round, `--after 6000` (no
refill cut at 18 Mbit/s, EXACT-RACE-C): (1) 18 Mbit/s 46 ms 20 ms queue; (2) the same, 800 ms queue; (3) cell 1 with 1 %
iid loss; (4) 103 Mbit/s 46 ms 20 ms queue; (5) cell 4 with 1 % iid loss; (6) 103 Mbit/s 92 ms 20 ms; (7) 103 Mbit/s 46 ms
360 ms; (8) 103 Mbit/s 46 ms 5 ms. The 218 and 600 Mbit/s cells only if this host first carries a second press at rest
within 1.2 times F / R at that rate through the userspace link (the last host saturated between 103 and 200 Mbit/s); a
cell the host does not carry is named and nothing is claimed there. The same check at 103 Mbit/s before cell 4.

**The rule** (the page's §6.5, written here unchanged): a stage over 1.5 times its floor plus the A/A spread is the
build's fault until explained, and the cell does not count until it is; **C is the candidate if its press is at least
20 % below A at its best in every download-time cell and no worse at rest, with the view's download within its spread**;
a loss cell where C is worse makes it a trade-off for the owner; anything else is **not decided**. "The press" is the
total, the key to *✓ Lossless*, its median over the rounds; "below" is the Δ's 95 % interval wholly under −20 % of A at its
best's median; "no worse at rest" is the interval's upper end at most +20 ms (the A/A spread at rest, EXACT-LEVERS:
second presses within ±8 ms); "the view's download within its spread" is the *view done* Δ's interval reaching 0 or below,
or a resolved cost named for the owner under reading A.

**Predictions** (theory, from the floors and the two rows' measurements):

* 18 Mbit/s, 20 ms queue, during: A at its best ~2.2 s wire on the first press (EXACT-LEVERS' `all` 2.33 s total, its warm
  share ~0.02 s), C at its best ~1.1 s: C about −50 %. Second press: A ~2.0 s, C ~1.0 s.
* 18 Mbit/s, 800 ms queue, during: A ~2.0 s on the first press (its pause empties the queue; 1.06 times the floor), C
  ~1.05 s: about −45 %. Second press A ~1.9 s, C ~1.75 s: **under 20 %**, so the deep queue's second press is where the
  rule may fail.
* At rest: first press A ~1.15 s (the wide start), C ~1.05–1.11 s: C no worse; second press equal within ±10 ms.
* 1 % loss, 18 Mbit/s: both slower; C's single window takes the view's losses too (the page's refutation 1), A's exact
  session only its own; during a download C still ahead, by less than without loss; at rest C may be worse.
* 103 Mbit/s: A ~0.6–0.9 s during against C ~0.25–0.35 s if the host carries the rate; at rest 0.40 against 0.25 s.
  The decode (~45–90 ms) is then a larger share of the total, so the total's ratio is smaller than the wire's.

**Fixtures and limits**: as above (one series, `dbts_b1` with its view at Q 8 G 1; one 4-core cloud host, headless
Chromium, the userspace link; the relay's lab hops in C). Not here: the smallest exact series (none other is fetched on
this host), the page's workers' memory, a phone.

## The race's results, 2026-12-06 (measured; 720 rows, every exact frame exact, none failed on the counted cells)

Rows and summaries `rows/race-<cell>-1206.*` (`summary.mjs`, each arm against `base`); the rule applied, C at its best
against A at its best, `rows/race-1206.race.md` (`race.py` over the six counted cells, so it regenerates from the rows).
Ten Williams-ordered rounds a cell, both kinds of load each round, `--after 6000`. Total is the press to *✓ Lossless*,
median ms; Δ is C at its best minus A at its best of the same round, median [95 % bootstrap interval]; *rule* is §The
race's, as `race.py` applies it. *Corrected 2026-12-06, after the review*: `race.py`'s *rule* applies the first two clauses
only; the third, the view's download within its spread, was checked by hand on the last column: no row marked *pass* has a
*view done* interval wholly above 0, so no mark moves.

| cell | press | A best | C best | Δ C − A | Δ % | rule | view done Δ C − A |
| --- | --- | ---: | ---: | --- | ---: | --- | --- |
| 18 Mbit/s, 46 ms, 20 ms | first, during | 2367 | 1196 | −1184 [−1393, −1067] | −50 | pass | −966 [−2084, −608] |
| | second, during | 2481 | 1184 | −1243 [−1520, −1017] | −50 | pass | −745 [−899, −684] |
| | first, rest | 1287 | 1228 | −68 [−75, −54] | −5 | pass | +5 [−35, +46] |
| | second, rest | 1081 | 1078 | −4 [−8, +1] | 0 | pass | −72 [−99, −48] |
| 18 Mbit/s, 46 ms, 800 ms | first, during | 2077 | 1165 | −906 [−927, −887] | −44 | pass | −196 [−204, −190] |
| | second, during | 1947 | 1904 | −54 [−616, −4] | −3 | **fail** | −46 [−584, +5] |
| | first, rest | 1270 | 1153 | −111 [−140, −99] | −9 | pass | −1 [−14, +15] |
| | second, rest | 1079 | 1081 | +1 [−10, +12] | 0 | pass | +4 [−5, +12] |
| 103 Mbit/s, 46 ms, 5 ms | first, during | 726 | 408 | −316 [−347, −289] | −43 | pass | −240 [−363, −91] |
| | second, during | 845 | 588 | −294 [−1585, −136] | −35 | **fail** | −216 [−1627, −5] |
| | first, rest | 530 | 382 | −157 [−175, −139] | −30 | pass | +106 [−6, +223] |
| | second, rest | 320 | 348 | **+30 [+9, +38]** | +9 | **fail** | −1 [−86, +79] |
| 103 Mbit/s, 46 ms, 20 ms | first, during | 741 | 374 | −346 [−410, −299] | −47 | pass | −211 [−296, −68] |
| | second, during | 747 | 545 | −212 [−311, −37] | −28 | **fail** | −19 [−89, +138] |
| | first, rest | 555 | 346 | −205 [−220, −200] | −37 | pass | −37 [−229, +159] |
| | second, rest | 325 | 297 | −28 [−37, −9] | −9 | pass | −89 [−138, −2] |
| 103 Mbit/s, 46 ms, 360 ms | first, during | 636 | 379 | −246 [−269, −206] | −39 | pass | −6 [−186, +181] |
| | second, during | 513 | 521 | +8 [−64, +68] | +2 | **fail** | **+37 [+28, +68]** |
| | first, rest | 511 | 334 | −175 [−186, −167] | −34 | pass | +20 [−115, +87] |
| | second, rest | 288 | 287 | −2 [−15, +2] | −1 | pass | −60 [−138, +60] |
| 103 Mbit/s, 92 ms, 20 ms (not counted, below) | first, during | 1577 | 594 | −969 [−2129, −222] | −61 | — | −917 [−2079, −140] |
| | second, during | 951 | 591 | −451 [−727, −55] | −47 | — | −9 [−115, +190] |
| | first, rest | 826 | 411 | −416 [−424, −409] | −50 | — | +18 [−57, +76] |
| | second, rest | 441 | 439 | +11 [−1, +19] | +2 | — | −21 [−61, +18] |

**Where the host saturates.** *Corrected after the rows (2026-12-06)*: §The race wrote the check as the second press at
rest "within 1.2 times F / R"; its wire includes the ask's own round trip, which F / R does not, so as written no cell at
46 ms would pass it (18 Mbit/s: 1.00 s against 0.95, 1.05, passes; 103 Mbit/s: 0.29–0.33 s against 0.17). The check meant,
and the one EXACT-LEVERS used, is that press against its grown floor, RTT + F / R: **at 103 Mbit/s and 46 ms the host
carries it** (A at its best 1.01–1.18 times on every queue, C at its best 1.02–1.06 on the 20 and 360 ms queues and 1.30 on the
5 ms queue, the unexplained +30 ms below), **at 103 Mbit/s and 92 ms it does not** (1.40–1.44 times in all three arms, `base`
1.40: a limit of this rig at that bandwidth-delay product, 1.4 MB, not of either arm). *Corrected 2026-12-06, after the
review*: the figures in this paragraph read "1.01–1.18 times, both arms, every queue" and "1.42–1.44 times in all three arms,
`base` included". **The correction decides which cells count, and the verdict is the same either way** (*derived*): read as
registered, the check cannot pass at 103 Mbit/s and 46 ms for any arm, since RTT + F / R = 0.046 + 0.167 = 0.213 s is
already 1.28 times F / R; cells 4, 7 and 8 would then be not carried and count for nothing, while corrected they are three of
the five counted cells. The 103 Mbit/s check at 04:36 (`race-103m-check-1206`, wire 252 ms, 1.18 times RTT + F / R) went on to
cell 4 under the corrected reading, written down only after the rows. Under either reading the rule fails on its own at
18 Mbit/s 800 ms, press 2 during (−54 [−616, −4] ms against a −389 ms bar), so the verdict is *not decided* both ways. The 218 and
600 Mbit/s cells were not run: the rig is already over its floor at 103 Mbit/s with a 92 ms round trip.

**Each stage against its floor** (`race.py`'s two ÷ floor columns, the wire): C at its best within 0.97–1.33 times on every
counted cell, A at its best within 0.92–1.33, so **no counted stage is over 1.5 times**. Two cells are not counted:

* **103 Mbit/s, 92 ms**: beyond the host (above), and A at its best's first press during is **bimodal**: 725–741 ms in five
  loads and 2204–2703 ms in five (1.88 times its floor at the median; its second press 331–397 or 1089–1167 ms in the same
  loads), while `base` sat at 973–1069 ms in nine of ten. **Not explained**: the 38 400 B start overshooting the 20 ms
  queue at a round trip twice as long is the candidate (the drop log was not taken). By the rule the cell does not count
  until it is.
* **18 Mbit/s, 20 ms, 1 % iid loss** (`rows/race-18m-46-20-loss1-cut-1206.*`, stopped after three rounds): **C failed
  every load it ran**, 6 of 6 (rounds 0–2), its opening fill never done; *corrected 2026-12-06, after the review*: this read
  "10 of 10", counting the 4 C rows of rounds 3–4, which are the runner stopped (`browser.newContext: ... closed`), not loads. The relay's log (`rows/race-18m-46-20-loss1-diag-1206.log`, one
  load run again with the page's console and the relay's stderr) shows the page closing the session (code 0) about 22 s
  in, then a second session ended 30 s later, at the relay's idle timeout. *Mechanism, from the code*: the downloader re-dials a
  session that has sent no byte for 3 s while frames are owed (`client/transport/downloader.js`, `deadlines.stallMs`),
  which 1 % loss does at this rate; in the lab's C that session is the shared one, and `one-session.ts` neither re-dials it
  for both nor re-attaches the guest's `BroadcastChannel`, which `gone` has closed. *Corrected 2026-12-06 by EXACT-RACE-C-REDIAL*:
  the owner did re-dial and the guest's downloader can re-attach; the faults were the exact bytes not counting against the
  view's stall, a cut stream read as a truncated frame, and the relay's idle exact backend (§The re-dial). **The lab build's
  fault, not C's**: a product C must re-dial one session for both series. The 103 Mbit/s loss cell was skipped for the same reason, so the
  page's refutation (1), one window taking the view's losses, is **not tested**. The A arms' loads of the three rounds
  stand, 11 of 12 (rounds 0–2; `base`'s load at rest in round 2 and every later row are this session stopping the runner).

**Unexplained within the rule**: C's second press at rest on the 103 Mbit/s 5 ms queue, +30 ms [+9, +38] (C's wire 1.30 times
its floor at rest, both presses, against A's 1.18–1.21). *Theory, not tested*: the relay's userspace hop at 103 Mbit/s on
four cores, the cost EXACT-RACE-C measured on loopback (+4 to +34 ms); a 5 ms queue (64 KB) leaves the least slack for its
jitter. A product C has no relay.

**Why the second press during converges** (theory, consistent with the rows): press 1 grows A's exact session's window and
quinn does not restart it after idle, so by press 2 A has no slow start left to lose; what remains is the bytes in front.
On the deep queues the pause in both arms has already let the view's queued bytes drain, so both arms meet the same queue
(18 Mbit/s 800 ms: 1947 against 1904; 103 Mbit/s 360 ms: 513 against 521). On the short queues C keeps a gain (−28 to −50 %)
whose interval reaches under 20 % at 103 Mbit/s.

## The race's verdict (provisional: reading B; scope below)

**Not decided by the protocol's rule.** C at its best is at least 20 % below A at its best on **every first press during a
download** (−39 to −50 %, all six cells, the five counted ones resolved: −0.25 to −1.18 s) and no worse at rest but on one
second press (+30 ms at 103 Mbit/s with a 5 ms queue, unexplained, likely the lab relay). It is **not** 20 % below on the
second press during on four of five counted cells: equal on both deep queues, −28 % and −35 % on 103 Mbit/s short queues
with intervals reaching above −20 %. The view's refill is resolved later under C once, by 37 ms (103 Mbit/s 360 ms, press 2; +106 ms
at rest on the 5 ms queue, not resolved) and **earlier by 0.2–1.0 s** where A's pause holds it (18 Mbit/s 20 ms, 103 Mbit/s 5 and 20 ms, press 1).
The loss cell, where the page puts C's one theoretical risk, could not be run: the lab C does not survive the downloader's
re-dial.

**What it means, labelled.** *Measured*: the first press during a download, the case the exact path exists for, is about
half as long under C on every link this host carries, with A's best levers on; at rest the first press is 5–37 % shorter,
and a press after the first equal or shorter once both are warm. *Not shown*: C under loss; C with a re-dial; anything at
92 ms or past 103 Mbit/s; a phone. *What would decide it*: (1) the lab C made to survive a re-dial, then the two loss cells;
(2) the rule's reading of "every download-time cell": if the first press is the decision's press (the page's floors are
the first press's), C meets it everywhere counted and only the +30 ms at rest stands between it and *candidate*.

Scope: one 4-core cloud host, headless Chromium, `dbts_b1` and its view at Q 8 G 1, the five counted cells above through
the userspace link; reading B (the view's delay the exact frame buys is the order, not a cost); A at its best is the pause
and the 38 400 B start, C at its best is C ranked with the pause, the warm decode on neither. No phone, no loss cell, no
ultrasound clip, no second exact series, no memory measured.

## The race in plain words, for the owner

The question was whether the lossless frame should keep its own line to the server (today's design, A) or share the view's
line and go first on it (C), each with its best cheap improvements switched on: for A, pausing the view and starting the
lossless line wider; for C, pausing the view. They took turns on the same simulated links, ten rounds each.

When you press *Lossless* while the view is still downloading the part you just jumped to, C showed the lossless frame in
about half the time on every link: 1.2 s instead of 2.4 s on an 18 Mbit/s phone-like link with a short router buffer, 1.2 s
instead of 2.1 s with a deep one, 0.4 s instead of 0.7 s on a 103 Mbit/s link. The reason is that today's lossless line has
been idle and starts slowly, while the view's line is already at speed. Pressing a second time, the two designs came closer:
equal on the deep buffers, about a third faster under C on the short ones. At rest C is faster on the first press and the
same afterwards, except one setting where it was 0.03 s slower, probably the test relay's own cost. The view's other slices
finished later under C once: by 0.04 s on the 103 Mbit/s link with the deepest buffer, on the second press. On three links
they finished 0.2 to 1.0 s sooner, because today's best version pauses them longer. *(Corrected 2026-12-06, after the review:
this paragraph said the view's other slices were not delayed by C; the rows show the one 37 ms delay above.)*

This is not yet a decision. The fair-race rule written before the run asks C to win by a fifth on every press during a
download, and it does not on the second press. And the case where theory says C could lose, a link that drops packets, could
not be measured: the test version of C breaks when the page reconnects after a stall, which such a link causes. That is a
fault of the test build, not of the design, and fixing it is the next step before a decision.

## The re-dial (EXACT-RACE-C-REDIAL, 2026-12-06)

The lab C made to survive the downloader's re-dial, the product untouched; no race rows. Fixtures: `dbts_b1` and its view at
Q 8 G 1, one 4-core cloud container, headless Chromium, arm `Cpause`, one round (a load during and a load at rest, two presses
each).

**What failed, read from the page** (*measured*, one 1 % loss round run again with a log line at each owner and guest event and
at the downloader's stall, resume and failed ask; that instrumentation is not committed). Three faults, each the lab's:

1. **The view's stall watch re-dialled the one session under a slow exact frame.** During the press the view's asks wait behind
   the ranked exact stream; the exact stream's bytes went to the guest without touching the owner's last-byte time, so the
   view saw 3 s of silence (`downloader.js` `deadlines.stallMs`) and re-dialled. Under 1 % loss the exact frame takes longer
   than that, so every press re-dialled and lost its frame, here at 1 159 400 of 2 189 112 bytes. In A the view's session is
   its own, and its re-dial costs the exact frame nothing.
2. **A stream cut by the closing session reached the guest as a clean end**, so its frame failed as *truncated*, before the
   guest heard the session close; the downloader takes a truncated frame as lost for good (`lost()` sees no closure) and
   never asked it again. The product's session lets a cut stream fail nothing and names the owed frames at the closure.
3. **The relay's connection to the exact server idled out after 30 s with no exact traffic** (quinn's default idle timeout)
   and ended the browser's session with it: a 20 s fill under loss and a press at rest pass 30 s. One session never idles
   while the other series moves.

**The fix** (`5db00ab6b`): the owner marks its last byte on every exact chunk too (a product C has one session and one
silence); the owner tells the guest a stream was `cut`, and the guest errors it, so the closure fails the frame and the
downloader resumes, re-attaches the guest to the re-dialled owner and asks the frame again; the owner tells its closure once
(the second `postMessage` on a closed channel was the page error of every failed load); the relay keeps both backend
connections alive every 5 s. `lab/exact-levers/run.mjs` gains `--freeze MS` (the relay stopped with SIGSTOP from the first
press for MS, past the 3 s stall: a forced re-dial) and `--relay-log FILE` (the relay's stderr and the page's console).

**Shown** (*measured*, every exact frame exact, no page error; press to *✓ Lossless*, ms):

| load | link | press 1 | press 2 | re-dial seen |
| --- | --- | ---: | ---: | --- |
| during | loopback, `--freeze 4000` | 4238 | 339 | the owner's: the relay logs the first session closed by the page; the press waited out the freeze |
| rest | loopback, `--freeze 4000` | 4145 | 129 | the guest's alone (the view owed nothing): its downloader re-dialled onto the live owner and asked again |
| during | 18 Mbit/s, 46 ms, 20 ms queue, 1 % iid loss | 6149 | 6769 | none: with fault 1 fixed the session did not stall |
| rest | the same | 6634 | 6948 | none |

Rows `rows/redial-loopback-1206.*` and `rows/redial-loss1-1206.*` (the `.log` the relay's and the page's lines). Before the fix,
the same loopback freeze survived (the owner's re-dial carried both on a link with no loss) and the 1 % loss round failed both
loads, as EXACT-RACE-RUN's three rounds did. In the diagnostic round with the fix, a re-dial under loss (fault 3, before the
keep-alive) re-attached the guest 0.6 s after the owner's dial, its owed ask asked again 0.2 s later and answered on the new session.

**Not shown, and not claimed**: any comparison with A under loss (one round, not interleaved, no `base`: EXACT-RACE-LOSS's);
the guest's re-dial while the owner lives leaves the old exact stream's tail to a guest that never saw its start (it passed
here, its mechanism not examined; a product C has no guest); the 103 Mbit/s loss cell; a phone.

In plain words, for the owner: the test version of the shared line broke on a lossy link for three reasons of its own, none of
them the design's. The page took the lossless frame's traffic for silence on the view and reconnected in the middle of it; a
reconnection then made the half-received frame look broken for good instead of asking for it again; and the test relay let its
quiet line to the lossless server time out after 30 s, closing everything. With those fixed, a forced reconnection and a lossy
link both delivered every lossless frame. The lossy link is slow for this test (6 to 7 s a press here, from one round); whether
it is slower or faster than today's design is the next row's question, measured fairly.

## The loss cells, pre-registered (EXACT-RACE-LOSS, 2026-12-06, written before any row)

Queue row EXACT-RACE-LOSS, by a session that built neither arm nor the re-dial. Branch `claude/exact-race-run` at `3aa0d7bcc`
(the re-dial's fix in). §The race's cells 3 and 5, unchanged: arms `base,pauseIw,Cpause`, 10 Williams-ordered rounds, both kinds
of load each round, `--after 6000`; (3) `--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1`, then (5) the same at
`--rate-kbit 103000`. The rule is §The race's; a loss cell's floor is its loss-free cell's (1.02 and 0.23 s for C at its best
during, 1.91 and 0.53 s for A at its best), so "over 1.5 times its floor" is not applied to a loss cell's stage: loss is outside
the model. **A loss cell where C is worse makes it a trade-off for the owner** (the page's refutation 1).

**Predictions** (theory). The servers' controller is CUBIC with the restart (`server/src/transport/restart.rs`); at 1 % iid
loss a loss-based window is bounded by the loss, not the link: about `1.22 · MSS / (RTT · √p)` (the Mathis bound), 1 200 B ×
8 / 0.046 s × 12.2 ≈ 2.5 Mbit/s a connection at 46 ms, under both links' rates. So the press is loss-bound on both cells:

* **A has two windows, C one.** In A the exact session's window is its own, so during a download it gets its own ~2.5 Mbit/s
  beside the view's; in C ranked the exact frame gets first call on the one window, which the view's losses also cut. Both are
  ~2.5 Mbit/s for the exact frame if the rank holds, so during a download C ≈ A, not C ahead by half as without loss: the
  2.15 MB frame in ~6–7 s on both cells (EXACT-RACE-C-REDIAL's one round: C 6.1–6.9 s at 18 Mbit/s). C may be worse by the view's
  retransmissions, which quinn sends ahead of new data whatever the rank.
* **At rest** the same bound: C's grown window gives it no edge once the window is loss-bound; A's slow start reaches the
  bound within a few round trips. C ≈ A within the loads' spread, which loss makes wide.
* **103 Mbit/s** is no faster than 18 for either arm (the bound is the loss's, not the link's), within the spread.
* **The view's download** is longer under loss in both; in C the view's window is the exact frame's, so the view waits for the
  press's whole loss-bound transfer; in A the view keeps its own window: C's *view done* may be later, a cost named under
  reading A.

If C is resolved worse on any press, the cell makes C a trade-off (rule); if neither is resolved, the cell is *not decided*.
Fixtures and limits as §The race's: `dbts_b1` with its view at Q 8 G 1; one 4-core cloud container, headless Chromium, the
userspace link (`lab/scripts/link_impair.py`, iid loss both ways); the relay's lab hops in C; no phone.

## The loss cells' results, 2026-12-06 (measured; 240 rows, every exact frame exact, no load failed)

Rows and summaries `rows/race-18m-46-20-loss1-1206.*` and `rows/race-103m-46-20-loss1-1206.*` (`summary.mjs`, each arm against
`base`); the rule applied, C at its best against A at its best, `rows/race-loss1-1206.race.md` (`race.py` over both). Ten
Williams-ordered rounds a cell, both kinds of load each round, `--after 6000`, run 07:49–09:35 UTC on the host of §The race's
fixtures. Total is the press to *✓ Lossless*, median ms; Δ is C at its best minus A at its best of the same round, median
[95 % bootstrap interval].

| cell | press | base | A best | C best | Δ C − A | Δ % | rule | view done Δ C − A | view frames C / A |
| --- | --- | ---: | ---: | ---: | --- | ---: | --- | --- | ---: |
| 18 Mbit/s, 46 ms, 20 ms, 1 % loss | first, during | 5888 | 4712 | 5863 | **+1334 [+342, +2747]** | +28 | fail | +976 [+348, +2584] (cut) | 4 / 7 |
| | second, during | 4543 | 3957 | 6481 | **+2408 [+1547, +3554]** | +61 | fail | +2156 [+1408, +2794] | 9 / 11.5 |
| | first, rest | 4781 | 4823 | 7064 | **+1991 [+924, +3110]** | +41 | fail | −4691 [−5298, −3130] (cut) | 6.5 / 10.5 |
| | second, rest | 5553 | 3760 | 6898 | **+3373 [+1644, +4403]** | +90 | fail | −3253 [−4805, −2271] | 12 / 14.5 |
| 103 Mbit/s, 46 ms, 20 ms, 1 % loss | first, during | 5633 | 4298 | 5956 | **+1389 [+1190, +2795]** | +32 | fail | +1257 [+297, +2425] (cut) | 4 / 7.5 |
| | second, during | 3943 | 4240 | 6252 | **+1823 [+514, +4501]** | +43 | fail | +1575 [+1099, +3758] | 9 / 12 |
| | first, rest | 5539 | 4238 | 5845 | **+1663 [+1231, +3700]** | +39 | fail | −3682 [−4766, −1479] (cut) | 7 / 9.5 |
| | second, rest | 4256 | 2695 | 5959 | **+3123 [+1541, +4550]** | +116 | fail | −2305 [−3927, −1356] | 12.5 / 15 |

*(cut)*: in 9 or 10 of a press's 10 loads per arm the view's refill was still running at the next jump, so its *view done* is a
lower bound (`summary.mjs`'s *cut*) and that Δ is not read. *View frames C / A*: the view frames counted in the jump's window,
median of the 10 loads (`docs/queue/EXACT-RACE-LOSS-REVIEW/owed.py` on `claude/work-ledger`, run on the rows, *derived*); loss-free, 15 in every arm and press.
**Under loss the arms did not carry the same view work** (corrected 2026-12-06, EXACT-RACE-LOSS-REVIEW M3): C's windows count
fewer view frames on every press, so every *view done* Δ above compares unequal work. Why is not known (frames arriving before
the jump or after the next one; a different ask pattern through `one-session.ts`).

The initial fill under loss, median over the 20 loads an arm (*measured*, no interval taken): 18 Mbit/s `base` 19.6 s, A best 18.8 s, C best 20.9 s; 103 Mbit/s 18.6, 19.5, 18.9 s.

**Against the predictions.** *Confirmed*: every press is loss-bound, 103 Mbit/s no faster than 18 for any arm (C best
5.8–6.3 s on both; A best 2.7–4.8 s on both). *Refuted*: "C ≈ A". **Corrected 2026-12-06 (EXACT-RACE-LOSS-REVIEW M4)**: the
Mathis line (2.15 MB at 1.22 · 1 200 B · 8 / 0.046 s / √0.01 ≈ 2.55 Mbit/s, 6.75 s, *derived*) is not a bound for these transfers:
A at its best and `base` beat it on every press, so C sitting near it does not show C loss-bound by its one window, and may be
coincidence. *Was*: "*Confirmed*: … C at its best sits where the Mathis bound puts one loss-bound connection (2.15 MB at
~2.5 Mbit/s ≈ 6.9 s; C 5.9–7.1 s)". **C at its best is resolved slower than A at its best on
all eight presses, by 1.3 to 3.4 s (+28 to +116 %)**, at rest as much as during a download. A at its best beats the one-connection
bound (2.7–4.8 s), and so does `base` on every press (3.9–5.9 s). Stages against floors are not applied (§The loss cells: loss
is outside the model); for the record `race.py`'s wire ÷ loss-free floor is A 2.0–4.5 and C 5.6–6.9 at 18 Mbit/s, A 7.9–12.3 and
C 25–28 at 103.

**Why A is faster under loss** (*theory, not tested*; no drop log was taken). **Corrected 2026-12-06 (EXACT-RACE-LOSS-REVIEW
B1, M1)**; the paragraph as first written follows as *Was*. Candidate (1) is **excluded by the code**: the restart treats an idle
spell as no outage, `server/src/transport/restart.rs` `on_sent`: "Nothing was owed before this send: an idle spell is no outage."
A first press runs on a fresh exact session's first slow start, no restart needed; a second press starts from press 1's window
(§The race: quinn does not restart it after idle). Candidate (2) cannot explain C losing alone: under loss the *rest* presses were
not at rest for A (`owed.py` on the rows, *derived*): the press comes about 10 s (first) and 16–17 s (second) after the jump, and
A's refill under 1 % loss took 13–21 s, so the view still owed frames at the press in **10 of 10** loads of `base` at both rates
and of `pauseIw` (8 of 10 on the first at 103 Mbit/s), and in **0 to 2 of 10** of `Cpause`'s, whose refill ended first; loss-free,
0 of 10 in every arm. So A's rest presses shared the link with the view's tail (`base`) or paused it (`pauseIw`) and
still won, while C's lost with the link to itself. Left: (3) **the lab's C** (the relay's second QUIC leg and its forwarding, the
guest's `BroadcastChannel` hop, the re-dial logic, EXACT-RACE-C-REDIAL; a product C would have none of them), and a window-state
difference not named (C's one window has run the 20 s fill under loss; A's exact session starts each load fresh). The control that
separates them: A's own exact session routed through the relay with no ranking (A's traffic on C's path), one round of the
18 Mbit/s loss cell, beside `--congestion cubic` on both; `--drops` alone would not, since `link_impair.py --drop-log` counts every
flow's drops (`drops.py` takes no flow), so a per-flow tally is needed. Until then "C is a trade-off" is the lab C's.

*Was* (2026-12-06, EXACT-RACE-LOSS): Three candidates, none separated by these rows:
(1) **A's exact session is idle before each press**, and the servers' controller restarts slow start on a loss that closes a
silence (`server/src/transport/restart.rs`): each press may run in slow start's exponential growth, which 1 % loss cuts later
than a steady CUBIC window regrows, while C's one window is always in the loss-bound steady state; (2) **two windows against
one**: during a download A's exact frame has its own window beside the view's, and C's ranked frame shares one window that the
view's losses also cut, with quinn's retransmissions sent ahead of new data whatever the rank; (3) **the lab's C**: the relay's
second QUIC leg is loopback and lossless, but the guest's `BroadcastChannel` hop and the owner's re-dial logic are lab code
(EXACT-RACE-C-REDIAL), and a product C would have neither. (2) does not explain the rest presses, where the view owes nothing;
(1) and (3) do. What separates them: the drop log (`--drops`) and the exact session's window over a press, in A and C, and the
same cell with `--congestion cubic` (no restart) on both.

**The view's refill.** On the presses whose refill is not cut, the view finishes **later under C during a download** (+1.6 s
at 103 Mbit/s, +2.2 s at 18, the second press) and **earlier at rest** (−2.3 and −3.3 s). **Corrected 2026-12-06 (EXACT-RACE-LOSS-REVIEW
M2)**: the rest figure is no C gain and no press effect. Under C the refill ended before the press (medians 9.6 and 9.6 s against a
press at 10.0 s; 16.0 and 15.8 s against 16.9 and 16.5 s); under A it ran past the press and, with the pause, waited behind the
exact frame, so the Δ compares a refill that finished with one the press held. *Was*: "The rest
figure is not explained: at rest the view owes nothing when the press comes, so the frame's own transfer should not move it; it
is reported, not read."

## The loss cells' verdict (scope below; provisional, reading B as §The race)

**A loss cell where C is worse: by the pre-registered rule, C is a trade-off for the owner, not the candidate.** On a link
losing 1 % of packets at random, the lab's C at its best is slower than A at its best on every press measured, by 1.3 to 3.4 s
(+28 to +116 %), on both rates, during a download and at rest; the view's refill is also later under C on a second press
during a download. Against the loss-free cells (C about half A's time on the first press during a download), the race is now
this trade: **C wins on clean links, A wins under random loss**, and which press and which links weigh most is the owner's.

Scope: one 4-core cloud host, headless Chromium, the userspace link with iid loss both ways, `dbts_b1` and its view at Q 8 G 1,
the two cells above; A at its best is the pause and the 38 400 B start, C at its best is the lab's C ranked with the pause (the
relay and the guest's hop included), the warm decode on neither. **Not shown**: which mechanism causes the gap (the idle restart is excluded by the code, two
windows cannot explain C losing alone, §Why, corrected), so not whether a product C would keep it; bursty loss (the Gilbert–Elliott model) or loss under 1 %; a phone on real Wi-Fi;
memory. A product C would be a wire change; nothing here is built in the product.

## The loss cells in plain words, for the owner

The question this time was the one case where theory said the shared line (C) could lose: a link that drops packets at random,
here one packet in a hundred, which a weak Wi-Fi or a busy cell can do. On such a link both designs are slow, because the
sending side backs off at every lost packet; the speed of the link barely matters any more (18 and 103 Mbit/s gave the same
times). The answer was clear on both links: pressing *Lossless* took about 6 s with the shared line and about 4 s with today's
separate line (with its two improvements switched on), on every press, while the view was downloading and once it was meant to
be at rest. So C is faster on a clean link and slower on a lossy one. Why is not known. *Corrected 2026-12-06*: this paragraph
first gave as most likely that the server lets a quiet line start fast again; the server's code does the opposite, it ignores a
quiet spell when nothing was being sent, so that is not the reason. Nor is sharing the line: on the lossy link the "at rest"
presses were not at rest for today's design, whose view was still downloading when the press came, and it won anyway, while the
shared line had the link to itself and was still slower. The likeliest cause left is the test build's own extra relay hop, which a
real shared-line product would not have; one more test (today's lossless line sent through the same relay) would tell whether the
loss result is about the design or about the test build. The rule written before the race says this makes C a trade-off for you,
not the winner: a shorter wait on good links against a longer one on lossy links, for the lab's C.
