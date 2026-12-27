# The capped `cubic-restart` on the relay: does the short queue hold, and does it let go where it must?

*Protocol written 2026-12-27 by a worker session that builds nothing and will not run it; pushed before any build or
counted run (the commit is cited in the results). The candidate is the one of
[`../cubic-on-a-deep-queue.md`](../cubic-on-a-deep-queue.md) at `a5ae4a590` (PR 1019, reviewed ready to merge), with its
let-go by a drain round. Labels: **(S)** a source's words or figure; **(D)** arithmetic shown; **(M)** measured, on
file; **theory**; **model** (the page's round model, or the review's `probe_check.py`). Measured since: §The run, 2026-12-27.*

**The decision.** Whether the capped controller goes to the owner as the release's fix for the deep queue a phone's
cellular link keeps, is retired, or goes to the owner with a measured cost. **Outcomes, written before any run:**

| outcome | what it leads to |
| --- | --- |
| P1–P5 hold for `Q2` | `Q2` goes to the owner as the queue fix, with the phone sitting as its next test; `Q3` named beside it |
| P1–P5 hold for `Q3` only | `Q3` goes to the owner so, its extra queue (one more least round trip) named |
| P2 or P3 refuted for an arm | that gain is retired (the spiral of the bound retired before is back); both arms: the candidate is retired, `cubic-restart` stays, K1's cost known |
| P1 refuted, a let-go on R1D or R2D (or CELL-HELD) | the drain round misreads the reader's own queue: the rule is reworked once by a design row, or the candidate retired |
| P1 refuted, no let-go and the jump still slow | the jump does not wait on the network's queue; [`../cubic-on-a-deep-queue.md`](../cubic-on-a-deep-queue.md) §0's cause is wrong, read from the queue column |
| P4 or P5 refuted, the rest holding | a cost: to the owner, weighed against P1's saving |

*Serves the value statement:* a jump on a phone's mobile link waits for one round trip, not for half a second of queue.

## Arms

* **`C`** `--congestion cubic-restart`, the release's next controller, the reference every prediction is read against.
* **`B`** `--congestion bbr`, in the viewer's cells only: K1's measured reference for the jump (read:
  `lab/controller-tests/run.mjs` arm `B`; the page's §5 calls it `bbr-bound`, a slip named for the minors' row).
* **`Q2`**, **`Q3`**: the capped controller of the page's §1 at *g* = 2 (BBRv1's `cwnd_gain`) and *g* = 3 (the
  phone study's λ), one `lab-levers` `series-server`, chosen by a `--congestion` value each, so both harnesses below
  take them unchanged. Its name and its glossary line are the build's.

All from one tree, release build; `C` and `B` from the same commit as `Q2` and `Q3`, with `lab-levers` on.

## What the build supplies (none of it exists on `a5ae4a590`)

1. **The arms**, as above, with tests stated as claims and each mutated.
2. **A drain round log**, one server line per drain round, at info level: the session, the time since its start, the
   cause (`clock` or `alarm`), the least round trip, r̂, the read round's least sample, the verdict (`hold`, `reset`,
   `let-go`). The trial counts let-gos and their times from it.
3. **The relay** (`lab/scripts/link_impair.py`): a control datagram `delay <ms>` that sets the one-way delay of both
   directions from the next packet, and `--jitter-hold-ms N`: one offset drawn per N ms and applied, ordered, to every
   packet of that span (the delay noise held over a round that the review's W1 asks for). Each with a test, mutated.
4. **A long-cell driver**: `lab/scripts/neighbour_cells.sh`'s one-flow and two-flow runs, taking per cell the relay's
   arguments and a binary with `lab-levers`; it polls the relay's `window` every 250 ms for the delivered rate, reads the
   exit tally's server-to-client sojourn p50 and p99, sends `delay` at a set time, and copies each server's drain lines
   into the row.
5. **A trace** for STEP-RATE, written by a script beside the driver (no recording): 2 s at 3 Mbit/s, 2 s at 30, looped.

## Cells

**Viewer cells**, `lab/controller-tests/run.mjs` as K1's §Protocol defines it (client, series `dbts_b1-q8-g8`, cell
kinds J, P, F, the tally, cores), arms `C,B,Q2,Q3`:

| link | relay | cell | why |
| --- | --- | --- | --- |
| R1D · R2D | K1's: W3 · W4, 13 ms one way, 689 000 · 671 000 B (725 ms) | J | P1, the recorded deep buffers |
| WIFI | 30 Mbit/s, 5 ms one way, `--queue-ms 240` | J | P5: Wi-Fi's base round trip and buffer at a rate the host carries (the page's 218 Mbit/s is past it) |
| R1I · R2I | K1's, idle promotion `11.5:260` | P | P5, after a quiet |
| K01 · K1 | 103 Mbit/s, 13 ms, `--queue-ms 725`, iid 0.1 · 1 % | F | P5, random loss |
| P50 · P30 | K3's policers, 20 packets | F | P5, the policer |
| K0 | 103 Mbit/s, 13 ms, `--queue-ms 725`, no loss | F | the host's ceiling, not judged |

**Long cells**, the driver, `window-harness --mode saturate --depth 8 --read-bps 0 --stream-mode per-frame`, 30 s
each, arms `C,Q2,Q3`; a native stand-in, so these cells give rates, let-gos and queues, never a reader's wait:

| link | relay | what it reads |
| --- | --- | --- |
| NB20 · NB500 | `neighbour_cells.sh`'s: 5 Mbit/s, 28 ms one way, 20 · 500 packets; a second flow, plain `cubic`, from its own server | P2, the retired bound's cell |
| CELL-LONG | 30 Mbit/s, 13 ms one way, `--queue-ms 725` | P1 over a whole fill; the queue the cap keeps |
| CELL-HELD | CELL-LONG with `--jitter-ms 2 --jitter-hold-ms 52` (a round trip's offset spread over 8 ms, held two rounds) | P1 under the review's held noise, cellular |
| WIFI-LONG | 30 Mbit/s, 5 ms one way, `--queue-ms 240` | P5 over a whole fill |
| WIFI-HELD | WIFI-LONG with `--jitter-ms 1.25 --jitter-hold-ms 20` (spread over 5 ms, held two rounds) | W1 |
| STEP-RTT | CELL-LONG, `delay 39` at 10 s (13 → 39 ms one way: the base ×3) | P3 |
| STEP-RATE | the STEP-RATE trace, 13 ms one way, `--queue-bytes 1495000` (725 ms at its 16.5 Mbit/s mean, D) | P4 |

**Order and seeds.** Viewer cells: eight rounds, `run.mjs`'s order (links by `lab/order.mjs` for round k, the arms by
its order for k plus the link's index: four arms are a Williams square of period four, run twice). Long cells: six
rounds, three arms (Williams with mirrors, period six), the links in `order.py`'s order for the round. The relay's seed
is 20261227 + 100k + the link's index, the same for every arm of a round. A visit that errs, or whose relay prints
`VOID`, is reported and kept out of the medians.

**Readings.** Viewer: the jump's wait, the fill, the wait after a pause, sent ÷ needed (K1's corrected need), loss over
offered, the bottleneck's sojourn p50 / p99. Long: the mean delivered rate after the first 2 s, the 250 ms windows,
sojourn p50 / p99, every drain line. Ratios are `Q` ÷ `C` per round, quoted as their median and range. **Within the
noise** means that median ≤ 1.10 for a time and ≥ 0.95 for a rate, with the range spanning 1.00 (K1's own `C` ÷ `B` fill
ratios ran 0.83–1.04 on R2D, M).

**Where the host saturates.** As K1 and K3: this kind of 4-core container, the relay on core 3 under `chrt -f 50`,
everything else on cores 0–2; the relay exact to 50 Mbit/s; the viewer's fill bound at ~41 Mbit/s (K0, M), rerun here
as K0. Every rate here is 30 Mbit/s or under for that reason. Long cells: `C` on CELL-LONG under 27 Mbit/s mean marks
the long cells host-bound, and nothing is claimed from them. A Wi-Fi visit whose server reads a least round trip over
12 ms has met the host's own delay, not the relay's, and is reported apart. Times are compared between arms interleaved
on one machine; none is a phone's.

## Predictions, and what refutes each

From the page's §5 (theory), with its brief's cells; the numbers in brackets are what theory or the model expects.

1. **The reader's own deep queue (R1D, R2D, CELL-LONG, CELL-HELD).** No let-go in any `Q` visit or long run. On R1D
   and R2D, `Q`'s median jump ≤ 1.2 × this run's `B` (K1's `B`: 1 328 and 738 ms, M); fill within the noise of `C`;
   sent ÷ needed below `C`'s (K1: 1.74 and 2.00, M). CELL-LONG: mean rate within the noise of `C`. *Refuted by* any
   let-go, or either jump over its bound, or a fill or rate outside the noise. *Read, not registered:* sojourn p50,
   `Q2` [≈ 26 ms, (g − 1) × 26 ms, D], `Q3` [≈ 52], `C` [up to 725] — the check that the cap bound at all.
2. **The retired bound's cell (NB20, NB500).** `Q`'s share within 10 points of `C`'s against the same neighbour, on
   each queue [45–49 % against two Cubics' half, model; Cubic : Cubic through this relay 47.8 · 50.9 %, M, 2026-10-01]. *Refuted by* a share
   more than 10 points below `C`'s on either queue (the retired bound: 17.6 · 2.5 %, M). *Read:* the let-go's time
   [2.1–3.0 s for queues of 1.5 bases to 725 ms, model; 500 packets here is 960 ms, D, past the model's range].
3. **A stale least round trip (STEP-RTT).** In every `Q` run a let-go after the step, and the first 250 ms window at
   ≥ 90 % of the link starts ≤ 2.5 s after it. *Refuted by* one run past 2.5 s. *Derived, not a change to the page:*
   after a ×3 step the capped flight is 2/3 of the new BDP, no queue forms, and the round trip sits at 3.0 × the old
   least, the alarm's own edge; if the alarm does not fire, the 2 s clock starts the drain, three rounds of 78 ms
   follow, ≈ 2.25 s, inside the bound by one round. The page's 0.36 s assumes the alarm.
4. **A rate step ×10 up (STEP-RATE).** `Q`'s mean rate within the noise of `C`'s [≈ 0.98: about three rounds at half
   the link per rise, 1.8 % of a 4 s period's 8.25 MB, D]. *Refuted by* a median ratio under 0.95. *Read:* let-gos
   [none: the filter's reset after a failed read takes the fall, model].
5. **Wi-Fi and the release's measured cells.** WIFI's jump and fill, R1I's and R2I's wait after the pause and fill,
   K01's and K1's fill, within the noise of `C`; P50's and P30's loss ≤ `C`'s + 1 point; WIFI-LONG's mean rate within
   the noise, no let-go, `Q2`'s sojourn p50 ≤ 15 ms [10, D]. *Refuted by* any of these outside its bound.

**W1, read and named (the review's finding, not registered as a refutation).** WIFI-HELD: `Q2` lets go in every run,
within 2–16 s [model, the review's `probe_check.py` with noise held a round]; after it, its rate within the noise of
`C`. Read so: a let-go limits the page's Wi-Fi saving to noise drawn per packet, as the review asks the page to say;
none in five runs of six says that model's held noise is harsher than this relay's. Neither moves the decision: the
fallback is today's controller, and the question is the cellular link.

A losing arm is checked once for losing to its build: its server log's controller line, the presence of drain lines,
its sessions, the relay's `VOID`; a cell with a fault found is rerun once, and the rerun reported beside the first.

## Fixtures and limits

`dbts_b1-q8-g8` (50 frames of one DBT volume) for the viewer; 100 random 64 KiB frames for the long cells, as
`neighbour_cells.sh` packs them. Two recorded driving traces (W3, W4) and constant or synthetic links; a userspace
relay with tail drop, no radio, no scheduler of a base station, no CoDel; the neighbour is quinn's Cubic, a proxy for
a phone app's TCP (M, `transport-conclusions.md` §1); rates scaled to 30 Mbit/s and under by the host, so the
cellular median's 103 Mbit/s and Wi-Fi's 218 are not run; delay noise is the relay's uniform draw, per packet or held,
not a radio's (its form is not known from a source, the page's §1); headless Chromium on a 4-core container, software
decode; no phone.

## For the owner, in plain words

The page proposed one fix for the half second a jump waits behind on mobile data: let the server keep only about two
round trips of data in the network, and every two seconds check briefly that the delay it sees is its own. This is the
test, written down before anything is built. It runs today's controller, BBR and the fix at two sizes side by side, in
turns, on the recorded mobile links with deep buffers, on a stand-in for home Wi-Fi, after a quiet spell, with random
loss and behind a policer. It also runs the three cases that could hurt: another download sharing the line (where a
similar idea starved itself before), a phone whose delay triples after moving, and a link whose speed jumps tenfold.
The fix passes only if the jump gets about as fast as with BBR, the download is no slower, and in each risky case it
gives way within the times the page predicted. If it starves beside another download or after the delay jumps, it is
dropped and today's controller stays. Nothing here is a phone's time; the lab machine carries about 41 Mbit/s, so every
link is run at 30 Mbit/s or less.

## The build, 2026-12-27

*By a worker session that wrote neither the page nor the protocol and runs nothing counted. Nothing timed; the relay
visits below are behaviour checks of the build, 4–12 s, one each, without `chrt`, and no number of theirs is a result.*

**The arms.** `Q2` is `--congestion cubic-bdp2`, `Q3` `--congestion cubic-bdp3`, both `lab-levers` only (a default
build refuses them, tested): [`server/src/transport/bdp_cap.rs`](../../../server/src/transport/bdp_cap.rs) around
`restart.rs`'s controller, on quinn's public trait alone. The page's §1 rule, line for line: a round ends at the first
acknowledgement of a packet sent after it began; its rate is the bytes acknowledged over its span; the filter keeps
the largest of the last 10, an application-limited round entering only when larger; the window is
min(Cubic's, max(*g* · rate · `RttEstimator::min()`, 4 packets)), no cap before the first rate; while the cap binds
Cubic is told the flow is application-limited; every 2 s of holding, or at the alarm, the window is one BDP for two
rounds and the second round's least sample is read against 1.25 × the least; a miss resets the filter to that round's
rate and reads one more round, a second miss lets go for the controller's life.

**One departure, the alarm: (g + 1) × the least, not 3 ×.** Identical at *g* = 2. The page puts the alarm at 3 × because
it "sits above the cap's own *2 · m · r̂/r*" (§1); at *g* = 3 the cap's own round trip is *3 · m · r̂/r* ≥ 3 *m* (derived, the
page's Little's law), so a 3 × alarm sounds in the steady state it is meant to sit above. Seen on the relay at 3 × (a
WIFI-LONG visit, 4 s, `Q3`): 29 drain rounds, every one by the alarm and each read `hold`, the smoothed round trip climbing back
to 3 × the least after each (behaviour). At (g + 1) ×, the same visit of 6 s: 2 drain rounds, both by the clock,
sojourn p50 near the 20 ms that (g − 1) × the least predicts (behaviour). Built as (g + 1) × so `Q3` tests the cap
and not its alarm; the run's review reads this choice, and if it holds the literal 3 ×, `Q3`'s rows test that alarm.

**The drain round line**, one per verdict at info: `drain round controller=<n> at_ms=<since built> cause=Clock|Alarm
least_ms rate_mbit_s read_least_ms verdict="hold"|"reset"|"let-go"`. The controller is not told its session, so
`controller` counts the controllers a server process built: one per connection, and a new one on an address change.

**The relay** ([`lab/scripts/link_impair.py`](../../../lab/scripts/link_impair.py)): `delay <ms>` sets the one-way delay of
both directions from each pipe's next packet (a lower delay can reorder packets under `--jitter-mode reorder`; the
trial only raises it); `--jitter-hold-ms N` draws one offset per N ms of bottleneck departures and delivers in order.
*Fixed on the way:* a `window` datagram cleared the exit tally with its own, so a run polled every 250 ms read only its
last poll's sojourn at exit; the exit tally now counts the whole run, `window` its own span (no harness on
`a5ae4a590` read both).

**The long cells** ([`lab/scripts/long_cells.py`](../../../lab/scripts/long_cells.py)): §Cells' eight links and their
relay arguments, the order and seeds of §Order and seeds (`--plan` prints them), one JSON row a visit: the 250 ms
windows of each flow, the mean after 2 s, the exit tally's sojourn p50 and p99, `VOID`, window-harness's own rate
(`null`: the visit never filled), every drain line of the measured server. It builds the release with `lab-levers`,
pins the relay to core 3 under `chrt -f 50` and the rest to 0–2 (`NO_CHRT=1` drops `chrt`), and writes the STEP-RATE
trace: 500 opportunities in 2 s, then 5 000, looped at 4 s, a 16.5 Mbit/s mean as the relay reads it.
**The viewer cells** (`lab/controller-tests/run.mjs`): arms `Q2`, `Q3` from a `lab-levers` `target/release/series-server`,
the `WIFI` link (cell J), `SEED` for the seeds' base (20261226 unless set), and each visit's drain lines in its row.
Syntax-checked and its line reader tested; not run here (no demo series, no traces in this container).

**Tests, each mutated.** The server: 14 under `lab-levers` and one in the default build; the relay: 6; the long cells:
10; the drain reader: 1. 39 mutants, each failing at least one test; the list is in the work ledger. *Not covered:* the
flag Cubic is handed in `on_ack` goes through the same function as `on_end_acks`'s, tested through `on_end_acks`
only (quinn's `RttEstimator` cannot be built outside it).

## The run, 2026-12-27

*By a worker session that wrote neither the page, the protocol nor the build. The protocol as written, at
`67f74ccb3` (the build's head; the protocol at `6e77c52df`), nothing rewritten. All (M) below is this run's, on the
relay in this kind of 4-core container: relay on core 3 under `chrt -f 50`, the rest on cores 0–2; long cells first
(144 visits, 02:28–03:42 UTC), then the viewer cells (320 visits, 04:00–04:51 UTC), nothing else running.* Raw rows:
[`rows-long-2026-12-27.jsonl`](../../../lab/cubic-queue-cap/rows-long-2026-12-27.jsonl) and
[`rows-viewer-2026-12-27.jsonl`](../../../lab/cubic-queue-cap/rows-viewer-2026-12-27.jsonl); read by
[`long_summary.py`](../../../lab/cubic-queue-cap/long_summary.py) and
[`viewer_summary.py`](../../../lab/cubic-queue-cap/viewer_summary.py) into the two `summary-*-2026-12-27.txt` beside them.

**Fixtures.** As §Fixtures and limits: `dbts_b1-q8-g8` built here by `scripts/demo-series.sh dbts_b1` (the transport's
WASM built with wasm-pack 0.15.0); W3 and W4 from `lab/link-recordings/fetch.sh`, their SHA-256s checked by it; the long
cells' 100 random 64 KiB frames. Viewer cells: eight rounds, `SEED=20261227`, arms `C,B,Q2,Q3`; long cells: six
rounds, arms `C,Q2,Q3`. One visit kept out: round 4, K01, `Q3`, the relay's `VOID`. No other error.

**Where the host saturates.** `C` on CELL-LONG: 30.00 Mbit/s mean in all six rounds (the link's rate), so the long
cells are not host-bound (§Where the host saturates: under 27 marks them). K0, not judged: `C`'s fill 1 615 ms, `B`'s
1 539 (M), as K1's. No Wi-Fi visit read a least round trip over 12 ms. Nothing here is claimed past 30 Mbit/s or for a phone.

### Each prediction (M)

| | `Q2` | `Q3` | verdict |
| --- | --- | --- | --- |
| **P1** R1D jump, ≤ 1.2 × `B`'s 1 721 ms (`C` 2 963) | 1 328 | 1 366 | in bound |
| P1 R2D jump, ≤ 1.2 × `B`'s 772 ms (`C` 1 198) | 682 | 697 | in bound |
| P1 sent ÷ needed, below `C`'s 1.747 · 1.986 | 1.650 · 1.570 | 1.648 · 1.588 | holds |
| P1 fill ÷ `C`, R1D · R2D (median, range) | 0.99 (0.98–1.07) · 0.95 (0.94–0.96) | 0.99 (0.98–1.00) · 0.95 (0.95–0.97) | R1D within; R2D faster, outside the range rule |
| P1 let-gos, R1D · R2D · CELL-LONG · CELL-HELD | 8/8 · 0/8 · 0/6 · 0/6 | 8/8 · 0/8 · 0/6 · 0/6 | **refuted** (any let-go) |
| Let-gos, the other viewer cells: R1I · R2I · K1 (none on K0, WIFI, P30, P50, K01) | 8/8 · 8/8 · 6/8 | 8/8 · 8/8 · 8/8 | not registered; read below |
| P1 rate ÷ `C`, CELL-LONG · CELL-HELD | 0.996 (0.987–1.005) · 0.993 (0.985–0.995) | 0.996 (0.991–1.000) · 0.989 (0.981–0.990) | CELL-LONG within; CELL-HELD outside the range rule |
| **P2** share − `C`'s share, NB20 (points) | −14.5, 3.0, −8.1, −14.0, −7.5, −3.8 | −2.4, 1.1, −4.9, −7.8, −4.2, 6.9 | per round, `Q2` refuted (two rounds past 10), `Q3` holds; at the median (−7.8 · −3.3) both hold: the protocol does not say which |
| P2 share − `C`'s share, NB500 (points) | −15.9, −15.5, −14.3, −18.4, −16.3, −10.9 | −13.4, −17.5, −19.6, −20.5, −17.2, −12.5 | **refuted**, both arms, every round |
| **P3** STEP-RTT: let-go after the step · first window ≥ 27 Mbit/s starts | 6/6 at 0.39–0.40 s · ≤ 0.5 s | 6/6 at 0.45–0.46 s · ≤ 0.5 s | holds (a "0 s" window is the 250 ms windows aliasing with the 250 ms poll, a doubled window just after the step: the let-go and every window from 10.5 s at ~30 Mbit/s carry P3) |
| **P4** STEP-RATE rate ÷ `C`, ≥ 0.95 | 0.944 (0.941–0.950) | 0.964 (0.963–0.974) | **refuted** for `Q2` |
| **P5** WIFI jump · fill ÷ `C` | 0.57 (0.51–0.67) · 0.89 (0.86–0.90) | 0.57 (0.51–0.63) · 0.90 (0.86–0.91) | faster, outside the range rule |
| P5 R1I pause · fill ÷ `C` | 1.00 · 0.97 | 1.02 · 0.89 | within |
| P5 R2I pause · fill ÷ `C` | 1.008 (1.005–1.024) · 1.013 (1.010–1.020) | 1.012 (0.988–1.025) · 1.011 (1.003–1.014) | median in bound; slower in every round, outside the range rule by ~1 %: `Q2`'s pause and fill, `Q3`'s fill |
| P5 K01 · K1 fill ÷ `C` | **1.27 (1.03–2.96)** · 1.03 (0.95–1.34) | **1.18 (0.98–2.88)** · 1.07 (0.98–1.23) | **refuted** on K01, both arms |
| P5 P50 · P30 loss, ≤ `C`'s + 1 point (`C` 3.80 · 1.88 %) | 1.31 · 0.75 % | 2.62 · 2.46 % | holds |
| P5 WIFI-LONG rate ÷ `C` · let-gos · `Q2` sojourn p50 ≤ 15 ms | 0.999 (0.989–1.008) · 0/6 · 10.0 ms | 1.001 · 0/6 | holds |

*Read, not registered (M):* the cap bound where it held: sojourn p50 on CELL-LONG `C` 106.5, `Q2` 26.2, `Q3` 52.5 ms
(the page's 26 and 52, D); WIFI-LONG 122.6 · 10.0 · 20.3; R2D's bottleneck queue p50 224 · 24 · 50 ms. The let-go's
time on NB20 2.28–2.35 s (one `Q3` run 4.48), on NB500 3.97–4.61 s (the model's 2.1–3.0 s is for queues to 725 ms; 960 ms
here is past it). STEP-RATE: no let-go; the queue's p99 376 · 637 ms against `C`'s 1 343.
**W1 (M):** WIFI-HELD, `Q2` let go in 5 of 6 runs, at 14.2, 16.3, 16.3, 16.3 and 26.5 s (the model's 2–16 s holds
three; one past it, one none); `Q3` 5 of 6, 6.1–24.6 s; the whole run's rate ÷ `C` 0.999 and 1.000.

**The range rule.** §Order and seeds' "within the noise" asks a range spanning 1.00. Where `Q` is faster in every round
(WIFI's jump and fill, R2D's fill), or where `C` sits at the link's own rate so no arm can pass it (CELL-HELD's rate),
the range cannot span 1.00 and the literal reading is "outside the noise". It is reported so above, the direction named,
and none of these rows decides the outcome below. The review read the rule as one-sided against a gain, and at the link's
rate the rate floor alone (CELL-HELD 0.993 · 0.989: within); slower in every round stays outside the noise (R2I above).

**Each loser checked once for losing to its build.** Every `Q` server log names its controller
(`congestion=cubic-bdp2`, `cubic-bdp3`); every `Q` visit that held past 2 s has drain lines; one controller per visit
(`controller` counts up by one, no address change); no `VOID` but the one kept out. No fault found, nothing rerun.

### Why, read from the drain lines (theory unless marked)

* **NB500 and NB20 (P2).** At the fill's start the neighbour's queue is already in the round trip, so the first
  rounds' rate is tiny (0.09–0.23 Mbit/s, M: the NB500 drain lines) and the cap holds the window at its 4-packet floor;
  the alarm's drain round reads 640–810 ms against a 57 ms least, resets, and lets go one long round later, at ~4 s (M).
  By then the neighbour holds the 960 ms queue, and a late Cubic does not win its share back in 30 s: 36 % against
  `C`'s 52 % (M). The spiral of the bound retired before, shortened to 4 s, not gone.
* **The let-gos (P1), three readings the drain lines allow.** (a) *The rate fall, theory:* W3's rate falls 3.6× in
  places (`links-from-recordings.md`); a drain round sized from the largest rate of the last 10 rounds is a BDP too
  large after the fall, so the queue does not empty; on R1D the read least sits at 1.28–2.14 × the least in the round-0
  lines read, let-go at 1.09–1.87 s (`Q2`) and 1.65–2.31 s (`Q3`) in every visit (M); R1I, the same trace with the idle
  promotion, lets go at 0.95–1.90 s and 0.71–5.00 s, the misses at 1.26–2.95 × (M). (b) *A miss with no bottleneck
  queue (M, its source not isolated):* on K1, constant 103 Mbit/s with 1 % random loss, the bottleneck queue's p50 is
  0 ms in every visit, yet 13 of `Q2`'s 29 reads and 17 of `Q3`'s 26 miss 1.25 × a 26.2–26.5 ms least, at 1.27–1.30 ×
  (7.0–8.0 ms over it), and the arms let go in 6/8 · 8/8 visits at 2.1–10.4 s. A read sample is `now − sent` of an
  acknowledged packet, so the client's acknowledgement delay, the host's scheduling and a single read round are each a
  candidate (K1 runs at K0's rate, the host's ceiling, past what this page judges); the pass margin, 6.6 ms here, sits
  inside them. (c) *The promotion after a quiet (M):* on R2I every let-go
  falls at 16.50–16.57 s, just after the pause, where the relay's idle promotion (`11.5:260`) holds the first packets
  (derived: the fill ends near 4.3 s); the read is 1.26–1.56 ×; R2D, the same trace without it, never lets go (one miss
  an arm, 1.25 · 1.27 ×). So a let-go needs neither the rate to fall nor a queue. The
  jump on R1D still came in at 1 328 ms, under `B`'s: it is asked at 2.6–3.0 s, after the let-go, while `cubic-restart`
  is still growing from the capped window it was handed, so the queue has not yet filled (sojourn p50 523 against
  `C`'s 609 ms over the visit, M). That saving is a start-up's, not the cap's, and does not last a fill.
* **K01 (P5).** Under 0.1 % random loss a capped flow is told application-limited, so Cubic does not grow; a loss
  cuts the window below the cap, and Cubic regrows from there with `t` restarted. In one round of the eight (round 1)
  both arms took 2.9 × `C`'s fill (`Q2` 5 106, `Q3` 4 971 against 1 727 ms, M); in round 5 `C` was slow too (4 216 ms).
  The slow `Q` visits are those with drain lines, every read `hold`; the mechanism is not checked further.

### Verdict, with its scope

**The candidate is retired** (the outcome table: P2 refuted for both arms). `cubic-restart` stays as the release's
next controller, with K1's measured cost on the deep queue (the jump 1.7 × `B`'s on R1D and 1.6 × on R2D in this run, M).
P1 is refuted too, by a let-go on R1D in every visit (M), and the arms let go on R1I, R2I and K1 as well (M). The drain
lines allow three readings: the drain sized too large when the link's rate falls (theory); a miss with no bottleneck
queue, on K1, of 7–8 ms against a 6.6 ms margin (M, its source not isolated); the radio's promotion after a quiet, on
R2I (M). P3 holds; P4 fails for `Q2` by 0.6 %; K01's fill is a cost of 18–27 % at the median for the arms.
What the cap does where it holds is measured: on a constant 30 Mbit/s cellular-like link and on Wi-Fi, the queue
26 ms instead of 107–123, the rate within 1 %, the Wi-Fi jump 0.57 × `C`'s. Scope: the relay's tail drop, two recorded
traces and constant or synthetic links, all at or under 30 Mbit/s; quinn's Cubic as the neighbour; headless Chromium
with software decode in one 4-core container; no radio, no phone.

### For the owner, in plain words

We tested the fix for the half second a jump waits on mobile data: keep only about two round trips of data in the
network, and check every two seconds that the delay is ours. Where the line is ours and steady, it works as the page
said: the queue in the network fell from about a tenth of a second to a fortieth, downloads were no slower, and on the
Wi-Fi stand-in a jump came in nearly twice as fast. But it failed two of the tests that decide it. Beside another
download on a deep line, it starved itself for four seconds before giving way and ended with about a third of the line
instead of half: the same trap that sank a similar idea before. And on the recorded mobile link whose speed drops
sharply, its check mistook the phone's own line for someone else's and switched itself off in every run within two
seconds. It also switched itself off on a steady line with 1 % random loss and no queue at all, and after a quiet spell
on the other mobile recording: its "is this delay ours?" test allows only a quarter more than the shortest round trip,
about 7 ms here, and ordinary delays at the line's ends reach that without any queue (which one, the records do not
say), while a radio waking after a quiet reads the same way. The jump on the falling link was still fast, but only
because the switch-off came early in the download. With random loss
the background load was also a fifth slower. So the fix is dropped: the release keeps today's controller, and the cost
we already measured, a jump about 1.6 to 1.7 times BBR's on the deep mobile links, stands. What would have to change for
another try is how the check sizes its quiet moment when the link slows, how much delay it forgives that is no queue,
how it treats the first round after a quiet, and how the limit starts when the line is already full; each is new
design, not a tuning of this one.
