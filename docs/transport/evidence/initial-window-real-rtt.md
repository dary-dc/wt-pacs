# The first ask's window and assumed round trip, on the relay's real-link forms

The question (`design.md` §Open, *The first ask's window and `--initial-rtt-ms`*): does a 38 400 B initial window, or an
assumed first round trip equal to the link's, shorten a fresh session's first ask on links shaped like real LTE, 5G and weak
Wi-Fi, where the earlier cells (`transport-conclusions.md` §3 *A 32-packet initial window*) used unshaped 40/80 ms links and
fixed queues?

## Protocol (pre-registered 2026-12-06 11:50 UTC, by the session that runs it, before any run)

* **Harness**: `lab/scripts/first_ask_cells.sh forms` (the `iwdeep` cell's rounds, on `lab/links/forms.json`'s forms); one JSON
  row a run; the relay restarted every run (so `lte-trace` meets each arm at the same phase of its trace) with `--self-timing`,
  and a `VOID` run dropped (CELL-PROFILES-REVIEW M3 a, b).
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
