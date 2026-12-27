# CUBIC-ON-A-DEEP-QUEUE-REVIEW: findings

Reviewed 2026-12-27 by a session that wrote none of the work: PR 1019, `claude/cubic-on-a-deep-queue` at `60fde01df`
(from `claude/release-gather-13` `f85ee6319`), `docs/transport/cubic-on-a-deep-queue.md`, one §Open entry in
`docs/transport/design.md`, the line doc. Theory page; nothing was built or run, and nothing is here either beyond
the round model below. **Verdict: not ready to merge; B1 is a blocker; fix row and its review appended.**

## Checked and holding

* Every cell of §1's table recomputed (jump = queue + base RTT + frame ÷ rate, capped queue = (g − 1) × least): 914 ·
  215 · 189, 770 · 71 · 45; 1 710 · 1 037 · 985, 888 · 215 · 163; 327 · 97 · 87, 259 · 29 · 19; 456 · 376 · 356,
  160 · 80 · 60 ms. All hold (derived). Today's ×10 case, 0.93 MB of queue at 10.3 Mbit/s drained at 103 then the
  frame: 261 ms, holds.
* quinn-proto 0.11.19 (the crate from crates.io, as `patch_crate.sh` pins): `RttEstimator::min()` public at
  `connection/paths.rs:326`; Cubic's early return on `app_limited` at `congestion/cubic.rs:102`; ECT(0) at
  `connection/mod.rs:1007`; a CE mark as `on_congestion_event(.., 0)` (`mod.rs:1606`). Hold (read).
* RFC 9330 §1 and §6.3, RFC 9438 §5.8: quoted verbatim, sections right (source, fetched 2026-12-27).
* On file: `links-and-needs.md`'s three quotes; `transport-conclusions.md` at `6e9c126` (17.6 %, 2.5 %, "each cap shrinks
  the next"); `controller-tests.md` K1 (2 981/1 328 = 2.24, 1 247/738 = 1.69, sent ÷ needed 1.74 and 2.00, 1.19×, 1.17×).
* Nothing outside the brief changed (three files). Merged onto `claude/release-gather-13` in a scratch tree
  (`74be79f45`), every line doc is within 12 288 bytes. No fixed cap on rate or bytes: the cap follows the link (holds).

## B1 (blocker): the let-go rule trips on the reader's own queue, so the cap does not hold where the page needs it

The rule lets go when the smoothed RTT stands above *g* × the least RTT for 20 rounds. But while the cap binds on the
reader's own queue, in flight is *g · r̂ · m* (r̂ the 10-round max of delivery samples, m the least RTT), and by
Little's law the RTT is in flight ÷ throughput = *g · m · r̂ / r* (theory). r̂ ≥ r always (a max filter over noisy or
aggregated samples), and m is the least of noisy samples, below the typical base: so the smoothed RTT sits **at or
above g × least on the very queue the cap is for**, exactly at the threshold with no noise and above it with any.
A round model (`own-queue-model.py`, theory: one flow, the cellular median of §1, no neighbour, constant base RTT) gives
no let-go only with zero noise, and with ±5 % rate noise or 0–5 ms RTT jitter a let-go at round 41–48 from the
session's start in every seed, about 2–2.5 s at the capped 52 ms round trip (`own-queue-model.out`). After that the queue refills to the buffer's top and the
cap takes hold again only when the smoothed RTT falls below 2 × least, which Cubic's standing queue never allows.

So the derived 914 → 215 ms holds for the first 2–2.5 s of a transfer (model), not at 23 s into a
fill, where §0 places the standing queue. Prediction 1 would then be refuted, and §5 reads that refutation as "the
queue is not where this page says", which is the wrong cause. The design.md line ("let go when the round trip stays
high longer than its own queue explains") describes a rule the page does not give.

The deeper point (theory): no test on the smoothed RTT against the least separates "our queue" from "a neighbour's
queue or a stale least" — Little's law holds for our flow in both. Only a change of our own window shows whose queue
it is (BBR's ProbeRTT: drop in flight for a round and see whether the RTT falls to the least; `controllers.md` line
174 has its 4 packets). The fix must give the candidate such a signal, with its cost in fill (a drain round every
few seconds), or retire it with that reason.

## M1: "when it lets go, Cubic carries on from where it was, which is today's behaviour" does not hold in quinn

quinn's Cubic computes `t = now - ca_start_time` (`congestion/cubic.rs` ~131) and the app-limited early return does
not move `ca_start_time` (read), unlike RFC 9438 §5.8's rule that `t` exclude application-limited time (`controllers.md`
line 155 has it). After a long capped stretch, `w_cubic(t)` is far above the window, and the window grows by one MTU
per ack in congestion avoidance (`cubic.rs` ~157), about a doubling a round: after a let-go the buffer refills faster
than today's Cubic would (theory). Say so, or show the wrapper can avoid it on the public trait.

## Minors (no fix row of their own; the fix row takes them)

* m1: the ×10 case's "capped ≈ 250 ms (five doubling rounds of 26 ms from 67 kB, then a round trip)" is not what its
  steps give (6 × 26 = 156 ms); a fluid recompute (67, 134, 268 kB in three rounds, then 1.63 MB at the new rate, plus
  a round trip) gives ≈ 231 ms (derived). The tie stands.
* m2: the slow tail keeps the buffer at 725 ms in time; a buffer fixed in bytes at the median (≈ 9.3 MB) would be ~4 s
  at 18 Mbit/s. State which the source gives, as scope.
* m3: quinn keeps the path's RTT state only for an IPv4 peer at the same IP (`mod.rs:3069`); "kept across a NAT
  rebinding" holds for IPv4 only. The pacer refills at 1.25 × window ÷ smoothed RTT (`pacing.rs:92`), not "at the window".
* m4: the IMC 2012 quotes (§5.2, §5.4, the abstract) were not rechecked here: every fetch of the paper failed from this
  container (the ACM copy and the NCSU report refused). The next reader of the source rechecks them.
* m5: §2–§4 give no per-link jump and fill nor a size, as the brief asks for each place; their reasons rank them below §1
  without it, so a minor.

## For the owner, in plain words

The idea is sound in its aim — keep Cubic, but never let it put more than two round trips of what the link delivers
into the network — and the arithmetic of what it would save checks out. The flaw is in the safety rule: it tells
"our own queue" from "someone else's queue" by whether the delay stays above twice the shortest delay seen, but the
cap itself keeps the delay right at twice the shortest, a little above with any real noise. So within a few seconds the
rule decides the queue isn't ours, steps aside, and the server is back to today's behaviour just when the saving was
meant to start. The only way to tell whose queue it is, is to briefly send less and watch whether the delay drops —
BBR's own trick — and that has a small cost the page must weigh. A fix row reworks the page with that, or retires the
candidate with this reason.
