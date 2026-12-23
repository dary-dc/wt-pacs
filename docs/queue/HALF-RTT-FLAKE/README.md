# HALF-RTT-FLAKE: why `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` failed 1 of 90 runs

Worker session, 2026-12-23. Fixture throughout: one 4-core cloud container, debug build, loopback, the unit-test
binary of `server/` (`series-server`); the test's own fixture (one server, 40 dials through a relay that holds the
server's datagrams 50 ms and the client's second ClientHello datagram 3.4 ms). No browser, no real network.

## The failure

`docs/queue/FLAKY-CHECKS-FIX/load/tip.73.log`, verbatim:

> a half-RTT flight of 3 datagrams carrying 1-RTT packets: [1, 1, 1, 2, 1, 2, 1, 1, 1, 1, 1, 2, 2, 2, 1, 2, 1, 2, 2, 1, 2, 1, 2, 1, 1, 1, 1, 2, 1, 2, 2, 2, 1, 1, 1, 2, 1, 1, 1, 3]

The log carries counts only, not the datagrams.

## What a flight is (measured, local instrumentation, `experiments/instrument.patch`, not committed)

Every dial printed: a 49 B Initial ACK (the first client datagram), ~1.5 ms later a 1 200 B Initial+Handshake
datagram, then the NEW_CONNECTION_IDs (138 B) and the control stream (54 B) as two short-header datagrams, or both
in one of 166 B. The client's answer comes back 54–57 ms after the first datagram, outside the 50 ms window.

## Causes ruled out

* **The server's probe timeout** (measured). With no RTT sample its PTO fires ~1 s after the flight, and the carried
  probe-every-space patch repeats 1-RTT data in it. A relay held 1.1 s before reading (tokio sleep, relay task only)
  counts 6 (the probe is four datagrams carrying 1-RTT); 0.9 s counts 2. A whole-process freeze (SIGSTOP 1.2 s,
  12 times in one run) puts the probe outside the window: passed. Neither gives a 3. The flight's own count
  stayed 1 or 2 in every dial printed.
* **A split control stream** (the 2026-10-14 defect) would show in every run, not 1 in 90 (the split-write mutation
  below fails 3 of 3 runs, most dials at 3).

## The cause: the test's relay counted another connection's datagrams (measured, then derived for the one failure)

The test holds each dial's session open to the idle timeout (its own comment). The client's CONNECTION_CLOSE
leaves after the relay is aborted, so the server keeps sending to that dial's relay back port: retransmissions
seen as pairs of short-header datagrams (147 or 204 B, then 196 B). The relay's back socket is connected to the
server's port, so it takes any datagram from it. When a later dial's back socket is given an earlier dial's port
(the kernel picks ephemeral ports at random; nothing in the test prevents a reused one), those datagrams are logged
as that dial's flight.

* **Forced** (`experiments/port-reuse.patch`: each relay binds the previous relay's back port): before the fix,
  2 of 2 runs failed with counts up to 8; the strays logged before and among the flight.
* **The one failure** (derived, not observed): a flight of 1 plus one stray pair inside the 50 ms window gives 3.
  The rate is the chance a back socket reuses one of the earlier dials' ports while the server is still sending there.

Not the server: a connection whose peer is gone keeps retransmitting until its idle timeout (RFC 9000 §10.1). Those
datagrams are not a half-RTT flight and carry another connection's ID. The server's flight never exceeded two
datagrams in any dial printed here.

## Fix (`claude/half-rtt-flake` `8726a7862`)

The relay takes the client's Source Connection ID from its first Initial and counts only the server datagrams whose
first packet is addressed to it (RFC 9000 §17). Everything is still forwarded. No skip, no retry, no bound changed.

## Mutations (rows in `experiments/`)

| build | runs | result |
|---|---|---|
| fix + forced port reuse | 10 | 10 pass |
| fix with the filter removed (`|| true`) + forced port reuse | 10 | 10 fail, counts 7–8 (`no-filter.patch`) |
| fix + the control stream written in two pieces with a yield between (`split-write.patch`) | 3 | 3 fail, most dials at 3 |

Arms 1 and 2 alternated in a seeded order. A first version of the filter counted strays that arrived before the
client's first datagram (an empty ID matched every short header). Forced reuse caught it (2 of 6 failed), and the fix waits for the ID.

## Whole-suite runs, interleaved

`load/run.sh`: before (`claude/release-v0` `d38be878b`) and after (`8726a7862`), whole unit-test binary, arms in a
seeded order (seed 20261223), 60 runs each. Rows: `load/whole.rows`.

**The half-RTT test failed 0 of 60 before and 0 of 60 after.** At the earlier rate of 1 in 90, 0.7 failures were
expected before, so these runs cannot tell the arms apart: the forced-reuse arms above are the evidence for the cause
and the fix. These runs show only that the fix does not make the test fail. Other failures, in both arms: before,
`an_ask_finishes_ahead_of_the_fill_queued_before_it` 5 times and `a_goodbye_right_after_the_asks_still_gets_every_frame`
once; after, the ask test 5 times (FLAKY-CHECKS-FIX's two tests, fixed on its branch). Row 5 has no summary line,
because a ledger commit rewrote its log while it was being written; its exit code (0) holds. Whole suite 12.3–13.3 s
a run; the load average was 0.6–0.8 on 4 cores, read once at run 6; the runs mostly wait on the tests' timers.

Also, from 38 whole-suite runs of an instrumented `d38be878b` binary (`experiments/instrumented-whole-suite.rows`,
compiles running beside some of them): no flight above 2. Five runs failed on other tests, the two FLAKY-CHECKS-FIX fixes on its branch
(not yet in `claude/release-v0`): `an_ask_finishes_ahead_of_the_fill_queued_before_it` 4 times,
`a_goodbye_right_after_the_asks_still_gets_every_frame` once. Run 39 was stopped by hand and has no row.
