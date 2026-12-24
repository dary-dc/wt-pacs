# Before and after: the slow-link relay's socket buffer (pre-registered 2026-12-24, before the first counted run)

*Decides:* whether giving the slow-link relay's socket from the server a 4 MiB receive buffer (`496d2799b`) is the
fixture held under load, or the test still counts a change where there is none (then the cause is elsewhere and a
client fix row is appended).

*Cause shown first* (NOTES.md, uncounted): 9 of 210 loaded suites failed, each with 1-15 drops on that socket, every
datagram the relay sent received, 17-348 still queued, the client's loop ticking. Theory: a datagram lost before the
relay's queue is resent behind that queue, so the stream waits (queue + loss detection) with datagrams arriving.

*Run:* `runs.py BIN OUT 1 3` of SWITCH-CLIENT-RECONNECT-SILENCE as written (seed 20261226, 18 rounds, three whole
suites of one arm at once, arms in the seeded order). before = `a8119b19f`, after = `496d2799b`, plain debug builds.
One cloud container, 4 CPUs, loopback, `net.core.rmem_max` 4 194 304 (so 4 MiB is granted; a host with the common
212 992 gets no change from the fix).

*Predictions:* before, the slow-link test fails about 2-5 of 54 (the cause runs' 4.3 %); after, 0 of 54. Refuted if
after fails it 2 or more times, or the before arm fails it 0 times (then the run says nothing either way: reported as
inconclusive, not as a win). Other tests' failures are reported, not counted.

*Mutation (the test's claim):* after the fix, the read hook's silence restart removed (`Net::Read` no longer moves
`quiet_since`) must fail the test 3 of 3 alone.

## Addendum (2026-12-24, after the counted run, before this one)

The counted run gave before 1 of 54, after 0 of 54: under the predicted 2-5, so it neither shows the fix nor refutes it
(at the cause runs' 4.3 %, 0 of 54 is a 9 % chance with no fix at all). The mechanism is checked directly instead,
interleaved: `mech.py`, 20 rounds, each round `cause.py BIN OUT 1` (three suites at once) for `a8119b19f` and for
`496d2799b`, both patched by `gap.py`, in a seeded order (seed 20261227). Prediction: the relay's socket from the
server drops 0 in every suite (before: 7 of 69 suites dropped) and the slow-link test fails 0 of 60 after; before, drops in some suites as in the cause runs. Refuted by any drop after;
inconclusive if before drops in none.
