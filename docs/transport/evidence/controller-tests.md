# The congestion controller on recorded links: K1 and K2

*2026-12-26, a worker session. Protocol written and pushed before the first counted run (the commit is cited in
§Results). Labels: **(S)** a source's words or figure; **(D)** arithmetic on sourced figures, shown; **(M)** measured
here; **theory** a consequence nothing here measured.*

**The decision.** Whether the release's start with `cubic-restart` in place of `bbr` (the controller decision's first
line, `docs/queue/CONTROLLER-DECISION/page.md` §6 on the work ledger) holds on recorded links, and what it costs at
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
frame shown exact. **F**: the fill alone. Every visit also reads, from the relay's exit tally (`lab/controller-tests/tally.mjs`):
**bytes sent ÷ bytes needed**, the server-to-client bytes offered to the link (delivered, and lost, overflowed or
dropped, at the delivered packets' mean size, D) over the frame bytes the viewer received whole (its telemetry's
`arrivals.bytes`), so the floor is QUIC's and WebTransport's framing; and **the bottleneck's queue**, the server-to-client sojourn p50 and p99 over
the visit.

**Order.** Six rounds. In round k the links run in `lab/order.mjs`'s order for k, and within a link the arms in its
order for k plus the link's index, so each arm runs first equally often on each link. The relay's loss seed is
20261226 + 100k + the link's index, the same for both arms in a round. A visit whose relay prints `VOID` (its p99
lateness over 1 ms) or that errs is reported and kept out of the medians.

**Where the host saturates.** This container, 4 cores: the relay on core 3 under `chrt -f 50`, the servers, the static
host and Chromium on cores 0–2. The relay delivers a trace exactly up to 50 Mbit/s and not reliably above it
(`links-from-recordings.md` §Results). W3 and W4 sit under it. K2's 103 Mbit/s link is above it: what the relay
carries there is the controller's own rate (predicted 17.3 and 5.5 Mbit/s, D below), and a slow-start burst above
50 Mbit/s shows as `VOID`. K2's 0.01 % cell (predicted 54.7 Mbit/s, S) is past the ceiling and is not run. Times are
compared between arms interleaved on this machine only; none is a phone's.

*Amended 2026-12-26 before the first counted run, after an uncounted pilot of six visits (DEEP18, R1, R1I): the
denominator of bytes ÷ needed was the view series' whole `.sbnd`; the view fills a window of frames (10 to 16 here), not
the series, so it is the frames received; the deep-buffer theory's fill size follows. Nothing else changed.*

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

## Adding the candidate

Once CONTROLLER-CANDIDATE-IN-LAB's fix has passed its review: build its branch with
`cargo build --release -p series-server --features lab-levers` in a work tree of it, then run the same campaign with
`CANDIDATE_BIN=<that tree>/target/release/series-server ARMS=C,B,Q`; K3's iid cells are K01 and K1 with arm `Q`, and a
50 Mbit/s policer and K4's FQ-CoDel bottleneck are new links in `LINKS` (`--rate-kbit 50000 --queue-pkts 20`;
`--fq-codel --codel 5:100`).

## Results

*Not yet run.*
