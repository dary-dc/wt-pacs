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

**First attempt, not enough** (measured, `witness/`). f7f5e989a: the two 300 ms sleeps became waits on the server's log, a
new debug line `fill written` at a fill's last frame and the existing `ask written`, read from the test's own
runtime's threads. 40 runs each, interleaved, seed 20261224:

| tree | test failed |
| --- | --- |
| 4a4e1d1cd (before) | 15/40 |
| f7f5e989a | 11/40 |

Not fixed. In the failing orders (`witness/rows.*.log`) the ask, now written in the dark, still finishes 40th to
50th: what is late is the test's own client, not the server's write (theory at the time: a starved reader; the
second attempt rules that out, the next paragraph but one names the client library). A single-thread variant tried
on the way failed alone in 4 of 4 runs.

**Second attempt, not enough** (measured, `arrival/`). 47d81f9bb: the relay passes the server's first **600
datagrams** after the dark, then none, and the test asserts which frames arrived **whole** (the ask's frame among
them, at most half the fill), so the reader's speed no longer sets the answer. Alone: `[0, 1, 2, 63, 3, 4, 5, 6, 7,
8]` whole in 3 of 3 runs. 40 runs each, interleaved, seed 20261225: before 12/40, 47d81f9bb 12/40. In 11 of its 12
failures the ask's frame was not among `[0..=8]` or `[0..=9]`; the 12th waited 10 s for the `fill written` line in
a suite that ended 12.8 s after it started (`arrival/rows.*.log`). Theory for that one, not tested: `tracing`'s
global level is rebuilt by whichever test registers a subscriber last (`tracing-core` 0.1.36 `callsite.rs`
`rebuild_interest`, `LevelFilter::set_max(max_level)`), so a log line is no event to wait on in a shared test binary.

**What held the ask back** (read, then screened). The test's client is the WebTransport library `wtransport` 0.7.2.
Its driver reserves a place in a queue of **four** before it accepts each incoming stream and holds it until that
stream's header arrives (`driver/mod.rs`, `accept_uni`: `ready_uni_h3_streams.clone().reserve_owned().await` on
`mpsc::channel(4)`, released by `h3_slot.send` in the task that reads the header). The ask's stream has the highest
id; its first packet opens every fill stream below it (RFC 9000 §3.2, "Before a stream is created, all streams of the
same type with lower-numbered stream IDs MUST be created"), and quinn hands them out lowest first. Four fill streams
with no data yet stop the driver short of the ask, however early its bytes came. Whether they have data by then is a
matter of timing, so of load. This is the test's client library; a browser's is another (not read).

**Fix** (af1bced46), three parts: the test dials **raw QUIC** (`wt-pacs/1`, the server's native mapping, the same
`Link` and priorities), whose quinn client hands each stream over as it arrives; it waits for the fill's last frame
and then the ask to be **handed to QUIC**, through a test-only watch in `link.rs` keyed by the peer's address, not on
a log line or a sleep; and the relay **drops everything the server sent before** each count it is given, however late
it reads it. The `fill written` debug line of the first attempt is removed. Screen, 12 whole-suite runs of af1bced46
alone (not counted): 0 failures. Mutated: the ask given a fill's priority fails 3 of 3 (`[0..=10]` whole, no 63); the
watch's note removed fails at once ("the server never wrote it").

Before against after (measured, `raw/`), 40 runs each, interleaved, seed 20261226:

| tree | ask test failed | goodbye test failed |
| --- | --- | --- |
| 4a4e1d1cd (before) | 9/40 | 0/40 |
| af1bced46 | 0/40 | 1/40 |

Derived: one-sided Fisher exact on the ask test, p 0.001. Verdict, scope as above: **fixed** for this container's
load; the test now makes its claim about the server's priorities through a client that does not reorder them.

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

## 3. `a_goodbye_right_after_the_asks_still_gets_every_frame`

Failed 1 of 30 `full` runs in `load/`, 1 of 40 on each tree in `witness/`, 1 of 40 after in `raw/`, none in `no629`
or `alone`: `accept a frame's uni: ApplicationClosed`. Read, not measured: the server closes once its frames' streams
are acknowledged (`Link::finish`), and acknowledged is not read. quinn 0.11 keeps a closed connection's received
streams ("Check for incoming streams before checking `state.error` so that already-received streams, which are
necessarily finite, can be drained from a closed connection.", `quinn/src/connection.rs` `poll_accept`), but
wtransport 0.7.2's driver returns at the first error of any branch of its `run_impl` loop (`result?;`) and the uni
streams it has not handed on go with it, so a test reading late loses frames the server delivered. The server's
behaviour did not move with #629 (its goodbye path ends the loop at the next frame; with every ask already queued
ahead of the goodbye, all are served): the test did, from one fill to 24 asks. Fix (574c88dc9): the test dials raw
QUIC and reads each stream to its end. Mutated: `Link::finish` without its wait for acknowledgements fails 3 of 3
(`a frame cut at the goodbye`). Whether a browser keeps streams it received past a close is not read here; a reader
that says goodbye does not want more frames, so no reader pays for it today.

Final, both fixes (measured, `final/`), 40 runs each, interleaved, seed 20261227:

| tree | ask test failed | goodbye test failed | any test failed |
| --- | --- | --- | --- |
| 4a4e1d1cd (before) | 9/40 | 0/40 | 9/40 |
| 574c88dc9 | 0/40 | 0/40 | 0/40 |

Derived: ask test, one-sided Fisher exact, p 0.001. The goodbye test failed 5 times in the 330 earlier runs here, all on trees before
574c88dc9, and not in these 40; 0 of 40 bounds its rate below about 7% (95%, one-sided), no tighter. The
container restarted after run 38; runs 39 to 80 ran on in the same seeded order (`run.sh`, `SKIP`).

## 4. Seen, not fixed here

* `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted`: 1 of 90 runs in `load/` (`tip.73.log`, `no629` arm).
  Cause not read; row HALF-RTT-FLAKE appended with its review.

## For the owner

Two server tests failed now and then under the whole test suite, more often since #629 added two heavy tests that
take cores at the same time. Neither failure was the server's: both tests used the same WebTransport client library
as their reader, and that library, under load, either kept the asked frame behind streams still waiting for their
first bytes (at most four wait at once) or dropped frames that had arrived when the server closed. The tests now
dial the server's raw QUIC mapping, which hands each stream to the test as it arrives and keeps it past a close, and
the priority test no longer guesses with sleeps when the server has written: it waits until the server has handed
the frames to QUIC. The deploy check that read the list page's status now waits for the viewer's address first.
