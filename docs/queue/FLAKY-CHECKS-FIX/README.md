# FLAKY-CHECKS-FIX (2026-12-23)

Brief: `docs/queue-measure-2026-12-22.md` §FLAKY-CHECKS-FIX, from `GATHER-FIXES-FIX/m2/README.md`. Output branch
`claude/flaky-checks-fix` from `claude/release-gather-fixes` 4a4e1d1cd.

Fixtures and limits (every run below): one cloud container, 4 cores, Linux; `series-server`'s unit-test binary, debug,
default features, libtest's default threads, run from `server/`; no CI runner, no lab host. A run is the whole binary
unless its arm says otherwise. Only failure counts are quoted, between arms interleaved on this machine; no time.

## 1. `an_ask_finishes_ahead_of_the_fill_queued_before_it`

**Cause, load or behaviour** (measured, `load/`: `run.sh`, `tip.order`, `tip.rows`, failing logs). The tip's binary
(4a4e1d1cd), three arms interleaved, 30 each, seed 20261223: `full`, the whole suite; `no629`, the same less #629's two
wire tests (`a_goodbye_right_after_the_asks_still_gets_every_frame`, `a_fin_mid_fill_ends_the_fill_at_its_next_frame`);
`alone`, the test by itself.

| arm | test failed |
| --- | --- |
| full | 8/30 |
| no629 | 0/30 |
| alone | 0/30 |

Derived: full against no629, one-sided Fisher exact, p 0.002. Verdict, scope as above: **load**. With the tip's server
and #629's two wire tests left out, the test does not fail; the server's change in #629 is not what moved it (the test
sends no goodbye before its assertions, so #629's goodbye path is not on its way either: read, not measured). The base
tree was not rebuilt here: `no629` on the tip stands in for "the base's load" and drops the base's own older goodbye
test too.

**First fix, not enough** (measured, `witness/`). f7f5e989a: the two 300 ms sleeps became waits on the server's log, a
new debug line `fill written` at a fill's last frame and the existing `ask written`, read from the test's own
runtime's threads. 40 runs each, interleaved, seed 20261224:

| tree | test failed |
| --- | --- |
| 4a4e1d1cd (before) | 15/40 |
| f7f5e989a | 11/40 |

Not fixed. The failing orders (`witness/rows.*.log`) show why: the ask is now written in the dark, yet it finishes
40th to 50th. The test timed the **order in which its own client finished reading** each frame; starved of cores,
that client reads after the frames have all arrived, and then its order follows the stream ids, the ask's id last
(theory: RFC 9000 §3.2, "Before a stream is created, all streams of the same type with lower-numbered stream IDs MUST
be created", so the ask's first packet opens every fill stream below it, and quinn's `accept_uni` hands them out lowest
first). The test measured its reader, not the server. A single-thread variant tried on the way failed alone in 4 of 4
runs, the same way.

**Second fix** (47d81f9bb). The relay passes the server's first **600 datagrams** after the dark, then none, and the
test asserts which frames arrived **whole**: the ask's frame among them, at most half the fill. What arrived is set by
the server's sending order and the count, not by how fast the test reads. Alone, the frames whole were `[0, 1, 2, 63,
3, 4, 5, 6, 7, 8]` in three of three runs. Mutated: the ask given a fill's priority (`link.rs`, `take_priority` for
asks too) fails 3 of 3 (`[0..=9]`, no 63); the `fill written` line removed fails at once ("the server never logged").

Before against after (measured, `arrival/`), 40 runs each, interleaved, seed 20261225:

RESULT_TABLE

## 2. `telemetry-check.mjs`'s `pictured()` on the list page

CI run 51202852143 (deploy, `claude/release-gather-fixes`), quoted from its log: `page.waitForFunction: TypeError:
Cannot read properties of null (reading 'textContent') … at pictured (…/telemetry-check.mjs:45:31) at
…/telemetry-check.mjs:100:11`. Line 100 follows the list's link click; the list page has no `#status`. Fix
(b2d18a115): wait for the viewer's URL (`[?&]series=`) with the click, then `pictured()`.

Stand-in (`navigation/standin.mjs`, Playwright 1.63 here, CI pins 1.56.1): a list page without `#status` whose link
starts its navigation `late` ms after the click. It lacks the product's list and viewer; it isolates the wait.

| late | old wait (`click`) | new wait (`url`) |
| --- | --- | --- |
| 0 ms | 3/3 pass | 3/3 pass |
| 100 ms | 3/3 fail, CI's TypeError | 3/3 pass |

## 3. Seen, not fixed here

* `a_goodbye_right_after_the_asks_still_gets_every_frame`: 1 of 30 `full` runs in `load/`, 1 of 40 on each tree in
  `witness/`, `accept a frame's uni: ApplicationClosed`. Read, not measured: the server closes once its frames' streams
  are acknowledged (`Link::finish`), and acknowledged is not read. quinn 0.11 drains a closed connection's received
  streams ("Check for incoming streams before checking `state.error` so that already-received streams, which are
  necessarily finite, can be drained from a closed connection.", `quinn/src/connection.rs` `poll_accept`), but
  wtransport 0.7.2's driver returns at the first error of any branch of its `run_impl` loop (`result?;`), so the uni
  streams it has not handed on are lost to a client that reads late. Fix row appended: GOODBYE-CLOSE-FIX.
* `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted`: 1 of 90 runs in `load/` (`tip.73.log`, `no629` arm).
  Cause not read; in GOODBYE-CLOSE-FIX's brief.
