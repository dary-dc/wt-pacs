# The congestion controller on recorded links: K1 and K2

*2026-12-26, a worker session. Protocol written and pushed before the first counted run (the commit is cited in
§Results). Labels: **(S)** a source's words or figure; **(D)** arithmetic on sourced figures, shown; **(M)** measured
here; **theory** a consequence nothing here measured.*

**The decision.** Whether the release's start with `cubic-restart` in place of `bbr` (the controller decision's first
line, `claude/work-ledger:docs/queue/CONTROLLER-DECISION/page.md` §6) holds on recorded links, and what it costs at
random loss. Outcomes: *K1 holds and K2 holds* — the first line stands as it is written, its costs measured; *K1
refuted on a shallow recorded link* — the first line is provisional and goes back to the owner with the cell; *K1's
deep-buffer form refuted* — the deep-FIFO cost on file is not what it was taken to be, and the owner's weighing of
"behind a deep buffer `bbr` was faster" changes with it; *K2 refuted* — Cubic's random-loss cost is unknown, and the
first line is provisional. The owner sees K1 before the default changes, refuted or not.

## Protocol

**Arms.** `C` `--congestion cubic-restart`, `B` `--congestion bbr` (the measured reference only), one
`series-server` each from `claude/release-v0` (`2c2fc1849`), release build, both serving the same root. **The
candidate is not an arm:** CONTROLLER-CANDIDATE-IN-LAB's review found two blockers and it has not passed its review, so
K3 and K4 (its own tests) are not run. The command that adds it is in §Adding the candidate.

**Client.** The product's viewer at `claude/release-v0`, headless Chromium (Playwright's), one fresh browser a visit,
through `lab/scripts/link_impair.py` carrying the WebTransport plane and the static host's. Series `dbts_b1-q8-g8`
(DBT, 50 frames, its AV1 view at Q 8, G 8) and its exact series, built here by `scripts/demo-series.sh` for `dbts_b1`.

**Links.** From LINKS-FROM-RECORDINGS (`docs/transport/evidence/links-from-recordings.md`, `claude/links-from-recordings`
`0c12a0c78`, its traces fetched by its `fetch.sh` and checked against its SHA-256s): only the windows the relay
delivers there, W3 (`lte-driving-2012`, from 15 s, 30 s, mean 7.6 Mbit/s) and W4 (`5g-lte-driving-2020`, from 340 s,
60 s, 7.4 Mbit/s, 5G ↔ LTE logged), each replayed in a loop as the server-to-client rate. One way 13 ms each direction,
the cellular median's 26 ms idle round trip (S, `controllers.md` §Our traffic). Queues in bytes at the window's mean
rate (D):

| link | trace | queue | cells | what it is |
| --- | --- | --- | --- | --- |
| R1 · R2 | W3 · W4 | 100 ms: 95 000 · 92 500 B | J | K1's links: recorded, no added loss, queue ≤ ~100 ms |
| R1D · R2D | W3 · W4 | 725 ms, the cellular median's buffer (S): 689 000 · 671 000 B | J | K1's recorded deep buffer |
| R1I · R2I | W3 · W4 | 100 ms | P | idle to active: `--idle-promote 11.5:260` (`synthetic-idle-promote-lte`) |
| DEEP18 | constant 18 Mbit/s, 23 ms one way | `--queue-ms 800` | J | K1's added cell, as `lab/ranked-deep-cause/run.mjs` defines it |
| K01 · K1 | constant 103 Mbit/s, 13 ms one way | `--queue-ms 725` | F | K2: iid 0.1 · 1 % each direction on the cellular median (S) |

DEEP18 and K2's links are constant; each runs beside the recorded ones, never alone.

**Cells.** **J**: frame 0 shown, then 300 ms, then a jump to the last frame (`#slice`): the jump's wait is input to
that frame shown; then the fill (the controller's `fillMs`, the view held whole). **P**: the fill, a 12 s pause (past
the radio's 11.5 s tail), then the exact frame of the slice on view (`l`): the wait after a pause is the key to that
frame shown exact, not a jump's (*named 2026-12-26*: the decision asked for the wait at a jump after a pause). **F**: the fill alone. Every visit also reads, from the relay's exit tally (`lab/controller-tests/tally.mjs`):
**bytes sent ÷ bytes needed**, the server-to-client bytes offered to the link (delivered, and lost, overflowed or
dropped, at the delivered packets' mean size, D) over the frame bytes the view needed: the window's frames (`total`, 10 in
J, 16 in P and F), plus frame 0 in J, at the visit's mean received frame size (`arrivals.bytes ÷ arrivals.frames`, D),
the same need for both arms of a cell, so the floor is QUIC's and WebTransport's framing; the frames received beyond it
are reported per arm (*corrected 2026-12-26 after the run, from the rows, at a review's finding: the denominator was the
frame bytes the viewer received, which counts frames that arrive after a jump made them stale as need, and so differs
between arms*); and **the bottleneck's queue**, the server-to-client sojourn p50 and p99 over
the visit. In P the exact frame fetched after the pause is sent but is not in the need nor in `arrivals.frames`
(16), so R1I's and R2I's sent ÷ needed run high for both arms by that frame (*named 2026-12-26*, on review).

**Order.** Six rounds. In round k the links run in `lab/order.mjs`'s order for k, and within a link the arms in its
order for k plus the link's index, so each arm runs first equally often on each link. The relay's loss seed is
20261226 + 100k + the link's index, the same for both arms in a round. A visit whose relay prints `VOID` (its p99
lateness over 1 ms) or that errs is reported and kept out of the medians.

**Where the host saturates.** This container, 4 cores: the relay on core 3 under `chrt -f 50`, the servers, the static
host and Chromium on cores 0–2. The relay delivers a trace exactly up to 50 Mbit/s and not reliably above it
(`links-from-recordings.md` §Results). W3 and W4 sit under it. K2's 103 Mbit/s link is above it: what the relay
carries there is the controller's own rate (predicted 17.3 and 5.5 Mbit/s, D below), and a slow-start burst above
50 Mbit/s shows as `VOID`. **Measured, 2026-12-26 (K0, §Results): the host carries this viewer's fill at about 41 Mbit/s**
with no loss on the nominal 103 Mbit/s link (both arms, nothing lost or overflowed, none `VOID`), so any fill at
37–43 Mbit/s here is read as a bound at the host, not as the controller's rate. K2's 0.01 % cell (predicted 54.7 Mbit/s, S) is past the ceiling and is not run. Times are
compared between arms interleaved on this machine only; none is a phone's.

*Amended 2026-12-26 before the first counted run, after an uncounted pilot of six visits (DEEP18, R1, R1I): the
denominator of bytes ÷ needed was the view series' whole `.sbnd`; the view fills a window of frames (10 to 16 here), not
the series, so it is the frames received; the deep-buffer theory's fill size follows. Nothing else changed. Corrected
after the run: the frames needed, not received (§Cells).*

*Amended 2026-12-26 after the counted run, before the control cell ran (a review's finding): K01 `C`, K01 `B` and K1 `B`
fill at the same 37–38 Mbit/s (D, received bytes × 8 ÷ fill). **K0**, one control cell: 103 Mbit/s, 13 ms one way,
`--queue-ms 725`, no loss, cell F, both arms, six rounds in `run.mjs`'s order (`LINKS=K0`), on a fresh 4-core container
of the same kind (not the run's own). Prediction: both arms' median fill sits at 30–46 Mbit/s (38 ± 20 %): that rate is
the host's ceiling, and K2's 0.1 % tie and `B` at 1 % are read as bounds at it. Refuted by a median above 46 Mbit/s: the
ceiling was then the loss, not the host. Its rows were pushed with the verdict (05:43:29), not as they landed; the run
took a minute.*

## Predictions, and what refutes each

From the decision's §6, as written there; figures scaled to this series where they are a rate.

* **K1, shallow recorded links (R1, R2).** *Predicts (theory):* `C`'s median jump wait during the fill ≤ `B`'s; `C`'s
  bytes ÷ needed ≤ 1.05 where `B`'s ≥ 1.3. *Refuted by:* a link where `C`'s median jump wait exceeds `B`'s by more than
  25 %.
* **K1, DEEP18.** *Predicts (M, AB/A on file):* `C` slower, its fill after the jump ×1.5–1.7 and its jump ×2.6–3.7
  `B`'s. *Refuted by:* a fill ratio under ×1.2 or above ×2.0.
* **K1, recorded deep buffers (R1D, R2D).** The same pair (fill, jump; `C` over `B`) read and named. *Theory:* a 725 ms
  buffer at ~7.5 Mbit/s holds ~0.68 MB, about a ninth of the ~6 MB a jump's fill receives here, so `C`'s loss-driven cut comes within the fill as
  on DEEP18 and the ratios fall on DEEP18's side; not a registered refutation.
* **K2 (K01, K1, `C`).** *Predicts (D):* the fill takes the view's bytes × 8 at 17.3 Mbit/s (0.1 %) and at 5.5 Mbit/s
  (1 %), Cubic's Reno-friendly rate on the cellular median (`controllers.md` §CUBIC), within ±25 %. *Refuted by:* `C`'s
  median outside either band (the cost would then be unknown, and the first line provisional). `B` runs beside it as
  the reference. *Scope, theory:* the rate is a steady state; a fill of a few MB spends a part of its time in slow start
  from 12 000 B, which makes the 0.1 % cell (fewer losses within the fill) the likelier to come in under the band.
* **After a pause (R1I, R2I), no prediction in the decision.** Read: the exact frame's wait, each arm. *Theory:* `C`
  restarts slow start after the silence, so its first round trip carries ~12 kB; `B` sends at its kept window at once,
  so it is the faster unless that burst overflows the 100 ms queue.

An arm that loses a registered comparison is checked once for losing to its build: its server log's controller and
its session lines are read for a fault of the run (a wrong flag, a refused session, a relay `VOID`), and the cell is
rerun once if one is found.

## Results

*Run 2026-12-26 04:58–05:18 UTC in this container. Protocol pushed at `9de6bb596` (04:52), amended at `b18bb562d`
(04:58:17), before the first counted visit (04:58:26). 108 visits, six rounds, none erred, none `VOID` (the relay's p99
lateness at most 0.47 ms). Rows: [`lab/controller-tests/rows-2026-12-26.jsonl`](../../../lab/controller-tests/rows-2026-12-26.jsonl);
medians and verdicts: [`summary-2026-12-26.txt`](../../../lab/controller-tests/summary-2026-12-26.txt). All (M) unless
labelled. Sent ÷ needed and the frames beyond it recomputed 2026-12-26 from the same rows by the corrected
`summary.py` (§Cells); no visit rerun.*

Medians of six visits; in brackets, the range of the six round-paired ratios `C` ÷ `B`.

| link | jump wait C · B, ms | fill C · B, ms | after a pause C · B, ms | sent ÷ needed C · B | frames beyond the needed C · B | queue p50 / p99 C · B, ms |
| --- | --- | --- | --- | --- | --- | --- |
| R1 (LTE 2012, 100 ms) | 1 504 · 1 330 [0.91–1.20] | 9 142 · 8 858 [0.99–1.16] | — | 1.27 · 2.20 | 2 · 2.5 | 54 / 1 255 · 72 / 1 264 |
| R2 (5G ↔ LTE 2020, 100 ms) | 682 · 682 [0.79–1.03] | 3 703 · 3 859 [0.94–0.97] | — | 1.64 · 1.76 | 5 · 5 | 28 / 45 · 38 / 78 |
| R1D (LTE 2012, 725 ms) | 2 981 · 1 328 [1.51–2.38] | 8 621 · 8 439 [1.01–1.03] | — | 1.74 · 1.46 | 3 · 2 | 609 / 2 302 · 200 / 1 446 |
| R2D (5G ↔ LTE 2020, 725 ms) | 1 247 · 738 [1.54–1.71] | 3 991 · 3 911 [0.83–1.04] | — | 2.00 · 1.71 | 6 · 5 | 224 / 334 · 222 / 279 |
| DEEP18 (constant, 800 ms) | 2 030 · 690 [2.86–2.99] | 6 209 · 3 535 [1.74–1.77] | — | 2.99 · 1.66 | 15 · 6 | 734 / 799 · 100 / 105 |
| R1I (R1, idle promotion) | — | 13 462 · 10 612 [1.08–1.29] | 3 011 · 3 096 [0.90–1.02] | 1.36 · 2.15 | 0 · 0 | 54 / 298 · 72 / 291 |
| R2I (R2, idle promotion) | — | 4 261 · 4 462 [0.93–0.96] | 2 017 · 2 016 [0.98–1.00] | 1.39 · 2.35 | 0 · 0 | 34 / 67 · 44 / 69 |
| K01 (103 Mbit/s, 0.1 % iid) | — | 1 556 · 1 596 [0.93–1.04] | — | 1.02 · 1.02 | 0 · 0 | 27 / 58 · 42 / 70 |
| K1 (103 Mbit/s, 1 % iid) | — | 12 174 · 1 589 [6.2–8.5] | — | 1.03 · 1.03 | 0 · 0 | 0 / 1 · 30 / 125 |
| K0 (103 Mbit/s, no loss; control) | — | 1 433 · 1 448 [0.97–1.07] | — | 1.02 · 1.02 | 0 · 0 | 119 / 262 · 52 / 90 |

The view needed 5.0 MB a visit in J (11 frames of ~456 kB) and 7.4 MB in P and F (16), the same for both arms (D, from
its telemetry); it received 5.5–11.9 MB, the needed frames and those that arrived after the jump made them stale (1–15
frames, the most behind deep buffers: DEEP18 `C` 15 against `B`'s 6). In P the sent bytes also carry the exact frame
after the pause, which the need does not. The queue's p99 on R1 and R1D includes the recording's own outages near 1 s, where packets
wait for the next delivery opportunity.

**Verdicts, by the registered rules.**

* **K1 on the shallow recorded links holds.** `C`'s jump wait over `B`'s: ×1.13 on R1, ×1.00 on R2, under the 1.25
  that refutes. Its bytes part missed for `C`: 1.27 (R1) and 1.64 (R2) against ≤ 1.05; `B`'s 2.20 and 1.76 meet ≥ 1.3.
  `C` sent 0.58 and 0.93 of `B`'s bytes for the same view (D, medians 6.36 · 11.00 and 8.23 · 8.84 MB); on R2 both
  received 5 frames beyond the need. The floor, a fill with nothing stale (K01 at 0.1 %), is 1.02 for both, the framing.
  (*Corrected 2026-12-26: was `C` 1.07 · 1.13, `B` 1.77 · 1.22, over the bytes received.*)
* **K1 on DEEP18 holds,** as registered (a fill ratio between 1.2 and 2.0): fill ×1.76 and jump ×2.94 of `B`'s; the
  jump in the predicted ×2.6–3.7, the fill just above the predicted ×1.5–1.7. `C` sits at 734 ms of queue, `B` at 100.
  For the same need `C` sent 1.81× `B`'s bytes (D, 15.07 · 8.33 MB; sent ÷ needed 2.99 · 1.66): 15 frames arrived
  beyond it against 6.
* **K1 on the recorded deep buffers, read and named:** `C`'s jump ×2.24 (R1D) and ×1.69 (R2D) of `B`'s, the fill a tie
  (×1.02 both). The DEEP18 cost on file shows on recorded links in the jump and not in the fill; the theory's guess
  (the ratios fall on DEEP18's side) held for the jump only. Bytes: `C` sent 1.19× (R1D) and 1.17× (R2D) `B`'s (D, 8.72 ·
  7.32 and 10.04 · 8.55 MB; sent ÷ needed 1.74 · 1.46 and 2.00 · 1.71).
* **The host's ceiling (K0, the control cell), its prediction holds:** with no loss both arms fill at 41.2 · 40.8 Mbit/s
  (D, received bytes × 8 ÷ fill; the twelve visits 39.9–43.5), inside the registered 30–46. Nothing was lost or
  overflowed and no visit was `VOID`, so the ~41 Mbit/s is this host's limit on the viewer's fill, not the link's or a
  controller's. Run 05:41–05:42 UTC on a fresh 4-core container of the same kind, prediction pushed at `6bff628cb`
  before it; rows [`rows-k0-2026-12-26.jsonl`](../../../lab/controller-tests/rows-k0-2026-12-26.jsonl), summary
  [`summary-k0-2026-12-26.txt`](../../../lab/controller-tests/summary-k0-2026-12-26.txt). Scope: not the counted run's own
  container; K01's and K1's `B` (37.0 · 37.1 Mbit/s there) sit 10 % under it.
* **K2 at 1 % holds:** `C`'s fill 12.2 s against 10.7 s ±25 % (D: 7.38 MB × 8 at 5.5 Mbit/s). `B` fills in 1.6 s, at the
  host's ceiling, so ×7.6 is a lower bound on `B`'s lead (*corrected 2026-12-26: was given as ×7.6 faster*).
* **K2 at 0.1 % is refuted,** on the fast side: 1.56 s against 3.41 s ±25 % (D, at 17.3 Mbit/s): `C` filled at 37.9
  Mbit/s, above the band's top whatever the ceiling. Both arms sit at the host's ceiling there (37.9 · 37.0 Mbit/s against
  K0's ~41), so the ×0.93–1.04 is not a tie of the controllers, only that neither was held below the host (*corrected
  2026-12-26: was given as a tie with `B`*). The registered scope note named this: a 7.4 MB fill meets about five losses (D: ~5 100 packets at
  0.1 %), too few for Cubic's steady state, so the Reno-friendly rate does not bind. By the rule, the random-loss cost at
  0.1 % is not what the decision states for this fill size; it is smaller.
* **After a pause:** a tie on both recorded links (×0.90–1.02, ×0.98–1.00). The theory (`B` faster unless its burst
  overflows) did not show: the exact frame's wait, ~2–3 s here, is the link's rate, not the first round trip's.

**The losing arm checked once for its build.** `C` lost the deep-buffer jumps and K1's fill, `B` the bytes. Each
server's log names its controller (`congestion=cubic-restart`, `congestion=bbr`), every session ended with its path
line, and the only warning in either is the IPv6 bind's fallback at start. No fault of the run found; nothing rerun.

**Scope.** One series (DBT, its AV1 view), the viewer in headless Chromium on this 4-core container, one relay with no
CoDel, two recorded windows of a few seconds' fill each, no phone. The recorded traces are saturator rates (their
limits in `links-from-recordings.md` §Read); the 13 ms one way is chosen, not recorded. Times compare the two arms here
and are no phone's.

**For the owner, in plain words.** On the recorded mobile links with an ordinary buffer, going back to Cubic costs
nothing a reader would see: a jump waited the same or up to an eighth longer, the download took the same time, and
BBR sent up to 1.7 times Cubic's bytes for the same view (11.0 MB against 6.4 on one recording, 8.8 against 8.2 on the other). Behind a deep buffer, Cubic fills it. On
the recordings the download still took the same time, but a jump during it waited 1.7 to 2.2 times as long (about 1.2
to 3 seconds against 0.7 to 1.3), and Cubic was then the one that sent more: about 1.2 times BBR's bytes for the same view. On our older
constant deep-buffer test the jump took 3 times as long, the download 1.8 times, and Cubic sent 1.8 times BBR's bytes,
because the frames stuck in its full buffer arrive after the jump, when the view no longer needs them. This test
machine cannot carry the download faster than about 41 Mbit/s, which a lossless control run showed. With one packet in
a thousand lost at random, both controllers reached that limit, so Cubic was at least fast enough not to be held back
here, much better than the decision feared; how the two would compare on a faster machine is not measured. With one in
a hundred, Cubic took 12 seconds where BBR took 1.6, and BBR was at the machine's limit, so it is at least 7.6 times. After a pause, both were the same. So the choice is the one the
decision named, now measured on recorded links: how often readers' phones sit behind a deep buffer or a lossy link,
weighed against BBR's wasted bytes behind ordinary buffers.

## Adding the candidate

Once CONTROLLER-CANDIDATE-IN-LAB's fix has passed its review: build its branch with
`cargo build --release -p series-server --features lab-levers` in a work tree of it, then run the same campaign with
`CANDIDATE_BIN=<that tree>/target/release/series-server ARMS=C,B,Q`; K3's iid cells are K01 and K1 with arm `Q`, and a
50 Mbit/s policer and K4's FQ-CoDel bottleneck are new links in `LINKS` (`--rate-kbit 50000 --queue-pkts 20`;
`--fq-codel --codel 5:100`). K4's share needs a second, Cubic flow through the same relay, which this harness does not
start: that part is new code.

## K3: the candidate removes the random-loss cost and keeps the rest

*Protocol written 2026-12-26 by a worker session, pushed before the first counted run (the commit is cited in its
results).*

**The decision.** Whether `cubic-classify-bound` (`candidate-on-a-relay.md`, `claude/controller-candidate`
`75e913092`) earns the phone sitting as the candidate to replace `cubic-restart`. Outcomes: *K3 holds* — K4 (its share
beside a Cubic flow behind FQ-CoDel, new code) is appended with its review; *a part is missed* — this section names it,
`cubic-restart` stays the product's controller and the phone sitting has no candidate; the bound is not tuned here.

**Arms.** `C` and `B` as in §Protocol, built from this branch (its server is `claude/release-v0`'s); `Q` `--congestion
cubic-classify-bound`, `series-server` built from `claude/controller-candidate` `75e913092` with
`--features lab-levers`, release. All three serve the same root. Client, series, relay and cores as in §Protocol.

**Links.** §Protocol's R1, R2, R1D, R2D, DEEP18, R1I, R2I, K0, K01, K1, and two policers, cell F, 13 ms one way:
**P50**, 50 Mbit/s with a 20-packet tail-drop queue (§Adding the candidate's command), and **P30**, the same at
30 Mbit/s. *P30 is added by this row:* the host carries the fill at ~41 Mbit/s (K0), so at 50 Mbit/s the policer may drop
only in bursts; 30 Mbit/s is under the ceiling and is the policer the host can exercise. Both are judged by the same rule.

**Order.** Six rounds, `run.mjs` as in §Order with `ARMS=C,B,Q`: three arms are a Williams square with its mirrors,
period six, so over the six rounds each arm runs at each position, and after each other arm, equally often on each
link. Same seeds; a visit that errs or is `VOID` is reported and kept out of the medians.

**Predictions, from the decision's §6 as written there (theory), and what refutes each.**

* **Under iid ≤ 1 % (K01, K1), the fill ≤ 1.5 × the line rate's time.** As written, the line rate is the link's
  103 Mbit/s; this host carries no arm faster than ~41 (K0), so a lossless fill is already ~2.5 × it and the form as
  written cannot hold here for any controller. It is printed, and judged at the host's line rate: **refuted by `Q`'s
  median fill on K01 or K1 above 1.5 × K0's median fill** (all arms, this run). A fill at K0's is a bound at the host.
  *Theory, not registered:* at ~41 Mbit/s and 26 ms, ~110 packets are in flight, so at 1 % a round meets ~1.1 losses on
  average; the 2 % bound trips at three, about one round in ten, and each trip lowers the window that sets the next
  bound, so K1 is the likelier part to miss.
* **Behind the policer (P50, P30), loss ≤ 3 %**, the packets the link did not deliver over those offered, `Q`'s median
  (`C`'s beside it; the decision cites 0.23 % for Cubic). **Refuted by** `Q`'s median above 3 % on either.
* **On K1's links (R1, R2), the jump wait ≤ `cubic-restart`'s + 10 %.** **Refuted by** `Q`'s median jump over
  1.10 × `C`'s on either. On R1D, R2D and DEEP18 the jump and fill `Q` ÷ `C` are read and named; after a pause (R1I,
  R2I) the exact frame's wait is read.

K3 holds only if none of the three is refuted. A losing arm is checked once for its build as in §Predictions (its log's
controller, its sessions, a relay `VOID`), and the cell rerun once if a fault is found.

**Where the host saturates.** As §Protocol: ~41 Mbit/s for this viewer's fill on this container (K0 rerun here); the
relay exact to 50 Mbit/s. Times compare the three arms interleaved here and are no phone's.

*An uncounted pilot of nine visits (P50, P30, R1; one round, all three arms) ran at 06:56 UTC to check that arm `Q`
serves and the policers print; nothing above changed after it.*

### K3's results

*Run 2026-12-26 07:06–07:39 UTC in this container. Protocol pushed at `3f1f12c1b` (06:52), the pilot named at
`e611dff58` (06:56), before the first counted visit. A first start at 06:56 stopped at its fourth visit: W4's trace was
empty, because `fetch.sh` was copied without `rate_log_steps.py`; its three R1 visits are kept aside in
[`rows-k3-stopped-2026-12-26.jsonl`](../../../lab/controller-tests/rows-k3-stopped-2026-12-26.jsonl), and the run
restarted at round 0 once the trace was rebuilt and checked against its SHA-256 (`83de1c19…`). 216 visits, six rounds, none
erred and none was `VOID` (the relay's p99 lateness was 0.50 ms at most). Rows:
[`rows-k3-2026-12-26.jsonl`](../../../lab/controller-tests/rows-k3-2026-12-26.jsonl); medians and verdicts:
[`summary-k3-2026-12-26.txt`](../../../lab/controller-tests/summary-k3-2026-12-26.txt). All (M) unless labelled.*

Medians of six visits; for `Q`, in brackets, the range of the six round-paired ratios `Q` ÷ `C`.

| link | fill C · B · Q, ms | jump wait C · B · Q, ms | loss C · B · Q, % | sent ÷ needed C · B · Q |
| --- | --- | --- | --- | --- |
| K0 (103 Mbit/s, no loss) | 1 443 · 1 366 · 1 404 | — | 0 · 0 · 0 | 1.02 · 1.02 · 1.02 |
| K01 (0.1 % iid) | 1 877 · 1 383 · 1 523 [0.48–1.14] | — | 0.08 · 0.08 · 0.08 | 1.02 · 1.02 · 1.02 |
| K1 (1 % iid) | 10 900 · 1 440 · 4 629 [0.28–0.99] | — | 0.92 · 0.97 · 0.99 | 1.03 · 1.03 · 1.03 |
| P50 (50 Mbit/s, 20 packets) | 1 921 · 1 956 · 1 916 | — | 4.10 · 55.3 · 4.04 | 1.06 · 2.28 · 1.06 |
| P30 (30 Mbit/s, 20 packets) | 2 700 · 2 531 · 2 680 | — | 1.71 · 53.1 · 1.84 | 1.04 · 2.18 · 1.04 |
| R1 (LTE 2012, 100 ms) | 10 606 · 8 590 · 9 135 | 1 484 · 1 539 · 1 467 [0.98–1.11] | 2.2 · 38.6 · 1.7 | 1.22 · 2.12 · 1.25 |
| R2 (5G ↔ LTE 2020, 100 ms) | 3 705 · 4 109 · 3 693 | 650 · 785 · 670 [0.99–1.07] | 4.4 · 43.9 · 4.5 | 1.64 · 2.96 · 1.63 |
| R1D (725 ms) | 8 574 · 8 411 · 8 592 | 2 968 · 1 469 · 3 062 | 13.3 · 0.0 · 13.7 | 1.74 · 1.49 · 1.76 |
| R2D (725 ms) | 4 032 · 3 885 · 4 030 | 1 247 · 734 · 1 255 | 10.8 · 0.5 · 10.8 | 2.01 · 1.68 · 2.01 |
| DEEP18 (800 ms) | 6 166 · 3 483 · 6 163 | 2 010 · 679 · 2 014 | 19.2 · 0 · 19.2 | 2.98 · 1.65 · 2.98 |
| R1I · R2I, after a pause | 12 543 · 10 582 · 13 609 · 4 269 · 4 618 · 4 267 | the exact frame: 2 958 · 3 022 · 2 938 · 2 006 · 2 009 · 2 003 | — | 1.37 · 2.07 · 1.36 · 1.39 · 1.93 · 1.39 |

Loss is the server-to-client packets the link did not deliver over those offered: on K01 and K1 the relay's random
loss, elsewhere its queue's overflow. K0's eighteen visits filled in 1 208–1 537 ms (38.4–43.3 Mbit/s by the rows, D; *corrected 2026-12-26*, was 41–43), the same
ceiling as §Results' K0 on another container.

**Verdicts, by the registered rules.**

* **Under iid loss, K01 holds and K1 is refuted.** At 0.1 % `Q` filled in 1.09 × K0's 1 404 ms, at the host's ceiling. At 1 % it
  took 3.30 × (4 629 ms), over the 1.5 that refutes; as written, 8.1 × the 103 Mbit/s line's 573 ms. `Q` beat `C`
  there by 2.35 × (D, medians), yet its six visits split: four at 2.7–5.4 s (`Q` ÷ `C` 0.28–0.52), two at 10.1 and
  11.4 s (0.98, 0.99), at Cubic's own pace. The theory registered beside it (a trip of the 2 % bound lowers the window that sets the next bound) names that
  mode: once the window falls, the bound trips on single losses and stays (`candidate-on-a-relay.md`, its 1 % row).
  `B` filled in 1 440 ms, at the ceiling.
* **Behind the policer, P30 holds and P50 is refuted.** At P30 `Q` lost 1.84 % (C 1.71 %), under 3 %. At P50 it lost
  4.04 % (3.59–4.44), over 3 %, and `C` lost 4.10 % (3.46–4.90) beside it. The miss belongs to Cubic's slow start into a
  20-packet queue on a fill of a few MB, not to the candidate. The decision's 0.23 % for Cubic is not what this fixture
  gives: here Cubic loses 18 times that. `B` lost 53–55 % at both.
* **On K1's links the jump holds:** `Q` ÷ `C` 0.99 on R1 and 1.03 on R2, under 1.10. Behind the deep buffers `Q` is
  `C` (jump 1.00–1.03, fill 1.00): queue overflow comes in bursts over 2 % of a round and reads as congestion. After a
  pause, all three arms tie.

**K3 is missed** on two of its three parts: the 1 % cell and, by the rule, the 50 Mbit/s policer, where the candidate equals Cubic.

**The losing arm checked once for its build.** `Q`'s log names `congestion=cubic-classify-bound` at each of its three
starts, every session ended with its path line, and the only warning is the IPv6 bind's fallback, as for `C` and `B`.
The two slow K1 visits are the mode the candidate's own page predicts, not a fault of the run. Nothing rerun.

**Scope.** As §Results: one series, headless Chromium on this 4-core container, a fill of 7.4 MB (F) or a window of 10
frames (J), the host's ceiling at ~41 Mbit/s, so a fill at 1.2–1.5 s is a bound; one relay with no CoDel; no phone. `Q`
is built from its own branch with `lab-levers`, `C` and `B` from `claude/release-v0`'s server without it.
§Predictions' K2 at 0.1 % is again on the fast side (`C` 1 877 ms, 32 Mbit/s); its 1 % cell again holds (10 900 ms).

**For the owner, in plain words.** The candidate was meant to stop Cubic from slowing down when a mobile link loses
packets at random. With one packet in a hundred lost, it did help: the download took about 4.6 seconds where Cubic
took 11. But the test asked for at most one and a half times the lossless time, about 2.1 seconds, and BBR took 1.4.
In two visits out of six the candidate fell back to Cubic's 11 seconds, because its safety limit trips once its window
is small and then keeps it small. With one in a thousand lost, it was as fast as the machine allows. On the recorded
mobile links, behind deep buffers and after a pause, it behaved exactly like Cubic: no cost there. Behind a 50 Mbit/s
policer it lost 4 % of its packets, over the 3 % allowed, but Cubic lost the same. The 0.23 % the decision quoted for
Cubic does not hold for downloads this short. So by the rule set beforehand, the candidate does not go to the phone
sitting. Cubic with restart stays the controller, and the phone sitting runs it alone. Changing the candidate's limit
is a new design and needs your word; this run did not try it.
