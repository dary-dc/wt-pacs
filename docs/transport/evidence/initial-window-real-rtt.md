# The first ask's window and assumed round trip, on the relay's real-link forms

The question (`design.md` §Open, *The first ask's window and `--initial-rtt-ms`*): does a 38 400 B initial window, or an
assumed first round trip equal to the link's, shorten a fresh session's first ask on links shaped like real LTE, 5G and weak
Wi-Fi, where the earlier cells (`transport-conclusions.md` §3 *A 32-packet initial window*) used unshaped 40/80 ms links and
fixed queues?

## Protocol (pre-registered 2026-12-06 11:28 UTC, by the session that runs it, before any run)

*Corrected 2026-12-06 (IW-REAL-RTT-REVIEW N1):* this heading read 11:50; the protocol's commit, `17b41f26e`, is 11:28, before the
first rows (`bab988e03`, 11:33).

* **Harness**: `lab/scripts/first_ask_cells.sh forms` (the `iwdeep` cell's rounds, on `lab/links/forms.json`'s forms); one JSON
  row a run; the relay restarted every run (so `lte-trace` meets each arm at the same phase of its trace) with `--self-timing`,
  and a `VOID` run dropped (CELL-PROFILES-REVIEW M3 a, b). *Added in the correction (review M1):* the relay seeds its loss with
  `--seed 1` and restarts every run, so on a lossy form every session meets one and the same loss draw; the rounds repeat one
  loss placement, not a sample of placements.
* **Cells**: the five forms (`lte`, `lte-weak`, `lte-trace`, `5g`, `wifi-weak`) by two frame sizes (50 and 250 kB of random
  bytes; a DBT frame at the view's quality is in this band, the exact frame above it). The round trip the ask meets is the
  form's idle one (2 x `--delay-ms`): the queue stands only under load, and a first ask finds the link idle.
* **Arms**, interleaved in a Williams order, 7 rounds a cell:
  `fresh iw 12000` (today), `fresh iw 38400`, `fresh irtt R` (`--initial-rtt-ms` at the form's idle round trip R),
  `push iw 12000` (the product's opening ask, default on), `push iw 38400`.
* **Read**: each arm's median first-ask time and its median paired difference against `fresh iw 12000` (push arms against
  `push iw 12000`), wins of 7.
* **Predictions** (*theory*; derived from slow start's doubling flights, time ~ max(flights x R, R + size / rate)):
  * `fresh iw 38400` against 12 000: -30 to -40 % on every cell but `lte-weak` 250 kB, which the 7 Mbit/s rate bounds (~0 %).
    No queue of a form is shallower than 38 400 B, so no burst loss is expected (the +12 to +25 % cell needed a 10-packet queue).
  * `fresh irtt R`: no difference (within noise). The assumption sets only the server's first PTO before its first sample
    (§3 *A 100 ms initial RTT*); it costs time only when the server's Initial is lost, at 0.06 % loss about once in 1 700 opens.
  * `push iw 38400` against `push iw 12000`: no difference; the push already warms the window (§3: the window "buys nothing on
    top of the push at session open").
* **What would prove the predictions wrong**: a fresh 38 400 B arm not faster on a fast form (rate >= 40 Mbit/s), or slower
  anywhere; an `irtt` arm that differs beyond its own A/A spread.
* **Host**: one 4-core cloud container, both server and relay on it, the UDP plane through `lab/scripts/link_impair.py` (100 Mbit/s
  ceiling, 0.4 ms floor; `docs/rig-limits.md` s3); no browser (the `first_ask` quinn client), no phone.

## Results, 2026-12-06 (*measured*)

Raw rows: [`lab/links/rows/first-ask-forms-2026-12-06.jsonl`](../../../lab/links/rows/first-ask-forms-2026-12-06.jsonl) (the
pre-registered run, 350 runs) and its `.summary.txt`; `lte-trace` 250 kB again at 15 rounds,
[`first-ask-lte-trace-250-2026-12-06.jsonl`](../../../lab/links/rows/first-ask-lte-trace-250-2026-12-06.jsonl) (a follow-up chosen
after seeing the first run, **not pre-registered**). Summary: `python3 lab/links/first_ask_summary.py <rows>`. Paired median
difference, ms, with a bootstrap 95 % interval and wins; a `VOID` run (the relay late, 0-3 of 7 an arm) drops its pair, so n is
3-7 a cell. Fresh arms against `fresh iw 12000`, push arms against `push iw 12000`.

| form, kB | fresh 12 000, ms | fresh 38 400 | fresh irtt R | push 12 000, ms | push 38 400 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `lte` 250 | 223.1 | -64.0 [-64.4, -62.9], -29 %, 6/6 | -1.0 [-2.0, +2.5] | 94.0 | -4.8 [-7.4, -4.2], 7/7 |
| `lte` 50 | 121.7 | -40.3 [-40.6, -39.9], -33 %, 6/6 | +0.0 [-0.8, +10.6] | 56.4 | -2.7 [-4.3, -0.8], 5/6 |
| `lte-weak` 250 | 429.5 | -66.2 [-67.4, -65.5], -15 %, 6/6 | +0.2 [-1.2, +2.7] | 346.4 | +0.0 [-0.3, +0.7], 1/4 |
| `lte-weak` 50 | 189.7 | -62.1 [-62.2, -61.1], -33 %, 3/3 | +0.3 [-0.9, +2.8] | 112.3 | -0.1 [-0.3, +0.3], 3/6 |
| `lte-trace` 250 | 282.1 | -69.7 [-84.5, -68.0], -25 %, 5/5 | +0.4 [-6.9, +8.1] | 202.5 | **+43.2 [+9.6, +88.0], 0/4** |
| `lte-trace` 250, 15 rounds | 284.1 | -71.7 [-77.7, -68.3], -25 %, 14/14 | -1.3 [-7.2, +5.4] | 211.2 | **+47.2 [+34.2, +56.5], +22 %, 1/14** |
| `lte-trace` 50 | 138.6 | -46.4 [-57.0, -39.0], -34 %, 6/6 | +0.0 [-10.9, +5.3] | 78.0 | -4.0 [-7.2, -2.5], 4/4 |
| `5g` 250 | 257.0 | -74.5 [-79.4, -72.8], -29 %, 6/6 | -2.4 [-4.8, +2.1] | 74.3 | -1.4 [-2.9, +2.3], 4/5 |
| `5g` 50 | 138.6 | -45.8 [-51.4, -45.3], -33 %, 6/6 | +5.3 [-0.7, +13.0] | 62.7 | -1.4 [-5.8, +2.0], 3/5 |
| `wifi-weak` 250 | 159.9 | -43.8 [-45.4, -40.6], -27 %, 5/5 | +1.7 [-1.7, +2.7] | 79.3 | +0.2 [+0.0, +1.2], 0/4 |
| `wifi-weak` 50 | 85.6 | -27.7 [-28.0, -27.6], -32 %, 6/6 | +0.7 [+0.2, +4.9] | 40.0 | -1.7 [-2.8, -0.1], 5/6 |

* **A fresh session's first ask: 38 400 B is -25 to -34 % on every form**, as predicted, and **-15 % on `lte-weak` 250 kB**, where
  the prediction said ~0 (the model's max(flights x R, R + size / rate) ignores that the early flights leave the 7 Mbit/s link idle).
  No arm lost a packet on a fresh ask.
* **The assumed round trip changes nothing**, as predicted: every `irtt` interval holds 0 but `wifi-weak` 50 kB, +0.7 [+0.2, +4.9]
  ms, under 1 %. No server Initial was lost in these runs, the only case the theory gives it a lever on.
* **With the opening ask (the product's default), 38 400 B is worth 0 to 5 % where it helps.** On the LTE trace at 250 kB the ask
  read +47 ms [+34, +57], 1 win of 14, reproduced at 15 rounds; this page read it as "+22 %, it does not pay". **Corrected
  2026-12-06 (IW-REAL-RTT-REVIEW B1, *measured* there):** the +47 ms is the trace's phase, not the window. The relay restarts
  every run, so the trace's clock starts with each session; 38 400 B finishes the push about 136 ms sooner (the ask at ~745
  against ~881 ms of the server's clock), and its ask meets the trace's slow stretch (10, 5, 11 Mbit/s a 100 ms at 700-1 000 ms)
  that the 12 000 B ask arrives after. Loss is not the cause: the effect holds in runs that lost nothing (12 000: 167-200 ms,
  38 400: 207-286 ms) and with the seed varied by round (+39.7 ms [+22.0, +64.8], 1/9). Counted from the session's first to its
  last congestion-trace sample (*derived*), the whole session ends **81 ms [79, 86] sooner with 38 400 B, 12/12 rounds** (seed
  fixed), 95 ms [70, 101] sooner (seeds varied). The rerun with the phase varied is §Rerun below.

**Verdict** (corrected 2026-12-06; scope: the five relay forms, one 4-core cloud container, the quinn `first_ask` client and not a browser, random
payloads of 50 and 250 kB, 3 to 14 pairs a cell, no phone, no real link). The earlier finding holds on the real-link forms for a
session without the push: 38 400 B takes a quarter to a third off its first ask. For the product's view, which opens with the
push, it buys a few ms at most on the fixed-rate forms; on the trace form the ask alone is set by where the trace's slow stretch
falls, so this run reads nothing about the window there (the claim "+22 %, it does not pay" is withdrawn; §Rerun). The default
stays 12 000 B, as nothing is adopted without a cost-free win; the 38 400 B
start remains a candidate only for a session whose first ask is not pushed (the exact server's, EXACT-LEVERS' lever), where
this run's fresh arms are the relevant reading. `--initial-rtt-ms` stays at quinn's default: no effect measured, and its theory's
only lever (a lost server Initial) is too rare at these loss rates to resolve without a loss-forced cell.

## Rerun, 2026-12-06: the push arms on the LTE trace with its phase varied

### Protocol (pre-registered 2026-12-06 13:44 UTC, by the session that runs it, before any run; IW-REAL-RTT-REVIEW B1, M1)

* **Harness**: `lab/scripts/first_ask_cells.sh phase 24`, one JSON row a run. Two lab changes, each a no-op at its default:
  `link_impair.py --trace-offset-ms N` starts the trace N ms in (0, the default, is the trace as before), and the `first_ask`
  client also prints `session_ms`, the connect's start to the ask's last byte (the rows of every other cell keep their fields).
* **Cells**: `lte-trace` (`lab/links/forms.json`, Verizon-LTE-short, mean 5.0 Mbit/s, period 140 s) at 250 and 50 kB of random bytes.
* **Arms**: `push iw 12000` against `push iw 38400` (the product's opening ask of four frames, then the ask), AB in even rounds and
  BA in odd ones. **24 rounds a size**; round i starts the trace at (2i + 1) x 140 000 / 48 ms (every 5.8 s across the whole
  recording) and seeds the relay's loss with 2000 + i; both arms of a round share the offset and the seed, so each pair meets
  the same stretch and the same loss draw, and the pairs sample 24 of each.
* **Read**: `python3 lab/links/first_ask_summary.py <rows> ms` (the ask) and `... session_ms` (the whole session): the median
  paired difference 38 400 - 12 000 with its bootstrap 95 % interval and the wins of 38 400; a `VOID` run drops its pair. Loss per
  session from the server's path line.
* **Predictions** (*theory*): the push leaves both arms' windows far above the ask (review: ~523 000 against ~536 000 B at the ask),
  so with the phase averaged the **ask** differs by 0 to -5 %, as on the fixed-rate forms, at both sizes, its interval near 0.
  The **whole session** ends sooner with 38 400 B, its first flights saving one round trip or two before the trace's rate binds:
  -10 to -80 ms at 250 kB, -10 to -40 ms at 50 kB, 38 400 winning at least two rounds in three.
* **What would prove B1 wrong**: the 250 kB ask still +30 ms or more with its interval above 0 and 38 400 winning a third of the
  rounds or fewer, with the phase varied. A session not sooner with 38 400 would contradict the review's derived -81 ms.
* **Host**: the same kind as the first run: one 4-core cloud container, server, relay and client on it, the quinn `first_ask`
  client (no browser), no phone, no real link.

### Results, 2026-12-06 (*measured*)

Raw rows: [`lab/links/rows/first-ask-lte-trace-phase-2026-12-06.jsonl`](../../../lab/links/rows/first-ask-lte-trace-phase-2026-12-06.jsonl),
96 runs, 3 `VOID` (their pairs dropped). Paired median difference 38 400 - 12 000, ms, bootstrap 95 % interval, wins of 38 400:

| kB | the ask, 12 000 | the ask, 38 400 - 12 000 | the session, 12 000 | the session, 38 400 - 12 000 | lost a session, 12 000 / 38 400 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 250 | 374.9 | +0.1 [-5.5, +2.9], +0 %, 10/22 | 2 970.9 | -11.6 [-27.1, -1.5], 16/22 | 1.30 / 3.13 |
| 50 | 129.2 | -1.2 [-9.1, +5.1], -1 %, 12/23 | 734.2 | -24.0 [-39.8, -15.0], -3 %, 19/23 | 0.12 / 0.13 |

* **The ask: no difference at either size**, as predicted, and B1's +47 ms is gone once the phase varies. The phase moves the
  ask far more than the window does: 153 to 2 276 ms at 250 kB across the 24 offsets, in both arms alike.
* **The whole session: 38 400 B ends sooner**, -12 ms at 250 kB (16/22) and -24 ms at 50 kB (19/23), inside the predicted bands.
  At 250 kB it is under 1 % of a 3 s session, which the trace's 5 Mbit/s mean rate sets; the review's -81 ms was one stretch's.
* At 250 kB the 38 400 B sessions lost more (3.13 against 1.30 a session; more in 10 of 22 pairs) and met a congestion event in
  every session (0.55 with 12 000). The pairs that lost nothing in either arm (8) read the same: ask +0.1 ms, session -11.6 ms.
  Why the wider start loses more on this trace is **not explained** (no qlog taken).
* The lab's two changes leave the other cells as they were: one `forms` round of `lte-trace` 50 kB after them gives the rows'
  same fields and readings within the first run's spread.

**Verdict** (scope: `lte-trace` only, the Verizon-LTE-short recording sampled at 24 phases and 24 loss seeds a size, random 250
and 50 kB frames, one 4-core cloud container, the quinn `first_ask` client and not a browser, no phone, no real link). The review's
B1 holds: on the trace form the push arm's first ask does not depend on the initial window once the trace's phase is varied, and
the whole session is 1 to 3 % shorter with 38 400 B. So with the opening ask the window buys a few ms on every relay form and
costs nothing measured in time; the default stays 12 000 B because the gain is small, not because of a cost, and 38 400 B
remains the candidate for a session whose first ask is not pushed. Its extra loss on this trace at 250 kB is a reading to keep,
not a cost shown.
