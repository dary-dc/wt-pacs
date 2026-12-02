# WS-VS-WT-CELLS: predictions, written before any run (2026-12-02 ~13:05 UTC)

Brief (`docs/queue-2026-11-30.md` §WS-VS-WT-CELLS, verbatim): "QUIC-TCP-SOURCES' proposed comparison
(`docs/queue/QUIC-TCP-SOURCES/notes.md` §The answer on one screen), with RELEASE-WS-SWITCH's URL setting: a fill and
the scroll on the cloud relay, CLEAN and a lossy profile, WebSocket against WebTransport, interleaved, client
telemetry only; its predictions written first. A cloud host is not a fast real link and its CPU is not a phone's: say
so in the verdict, which informs next week's real-link runs, not Friday's default."

## The rig (planned)

* Tree: `claude/eval-release` 13ddf0ffe (PR 464 merged). Fixture `dbts_b1-q8-g8` (the AV1 view) beside its exact
  series `dbts_b1`, by `scripts/demo-series.sh` trimmed to that set. Worker view, default fill (`?view=worker`).
* Link: `lab/scripts/link_impair.py --tun` inside `unshare -rn`, so QUIC and **kernel TCP** cross one packet queue and
  one loss model (the `--tcp` plane is a byte proxy with no loss: `docs/rig-limits.md` §3 table, `--tcp-rate` row).
  Both servers (view, exact) in the relay's server namespace at 10.77.0.2, `--websocket` on; TCP's controller set to
  **Cubic** by `lab/stream-shape/tcp_cc.c` (the kernel default here is BBR), QUIC's is quinn's Cubic (default).
* Profiles (WINDOW-V0-TIMED's): CLEAN 1 ms one way, 90 Mbit/s, 300-packet queue; LOSS 20 ms, 20 Mbit/s, 200
  packets, Gilbert-Elliott 1 % mean in bursts of 3.5.
* Arms: T (WebTransport, today's default), T2 (T again: the A/A arm of `lab/scripts/aa_rule.py`), W (`?client=ws`).
  Williams order (`lab/order.mjs`), a fresh relay, servers and browser per visit, `--self-timing` VOID runs dropped.
* Cells: **F** the fill: the first picture and the view's fill (`fillMs`), both on the page's clock from navigation
  and from the session bundle's arrival (RELEASE-WS-SWITCH-REVIEW minor 2: the WebSocket page fetches its bundle
  late); **S** the scroll: a pass to the last frame and back, a step every 300 ms after its frame is shown
  (WINDOW-V0-TIMED's S), the wait per step.

## Predictions

1. **CLEAN, fill: a tie** (W/T inside the A/A band). Derived: at 90 Mbit/s the host is decode-bound
   (WINDOW-V0-TIMED: "decode-bound on CLEAN"), and both carriers carry 90 Mbit/s (QUIC-TCP-SOURCES part 1: throughput
   ties below ~500-600 Mbit/s, from sources).
2. **CLEAN, first picture: a tie.** WebTransport's one-round-trip edge (part 3: ~2.1 against 3 round trips) is
   2 ms here, under the noise.
3. **LOSS, first picture: WebTransport ahead by about one round trip, ~40 ms** (derived from part 3), which on a
   first picture of several hundred ms may still sit inside the band.
4. **LOSS, fill: a tie.** Both carriers' Cubic meets the same bursts; ASKL measured +339 ms (QUIC) against +354 ms
   (TCP) per 1 % on one ask's median (`docs/transport/transport-conclusions.md` §ASKL), and part 2 a tie at 1 %.
   Our frames share one stream, so head-of-line blocking is the same on both.
5. **Scroll, both profiles: a tie** in the median and p90 wait per step, for the same reason as 4.
6. What would contradict the sources: W faster than T on CLEAN at 90 Mbit/s (would point at the browser's QUIC
   receive path binding at a rate the sources put above ~500 Mbit/s), or a gap larger than one round trip on LOSS
   (would point at the two loss recoveries, not the carriers' setup).
