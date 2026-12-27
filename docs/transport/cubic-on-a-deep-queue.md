# Keeping the deep queue short under `cubic-restart`

*Decides:* whether one change keeps the queue a phone's cellular link holds for the reader short under the release's
next controller (`cubic-restart`) at no cost to a fill, and which. *Leads to:* one candidate, with its predictions, for
a lab trial; or none, with the reason, and the controller taken knowing the cost. Written 2026-12-26 on
`claude/cubic-on-a-deep-queue` (from `claude/release-gather-13` at `f85ee6319`). **Theory and sources only: nothing
here was built or run.** Labels: **read** (code or a page here), **source** (quoted from outside, fetched 2026-12-26),
**derived** (arithmetic shown), **theory**, **model** (the round model [`cubic-on-a-deep-queue.py`](cubic-on-a-deep-queue.py),
its output [`.out`](cubic-on-a-deep-queue.out): one flow, fluid, a constant base round trip but where a step is named,
rate noise and RTT jitter assumed, not measured). quinn-proto is read at 0.11.19 as `scripts/patch_crate.sh` patches it.
*Corrected 2026-12-27* after review: the let-go rule of the first version tripped on the reader's own queue (below, §1).
The IMC 2012 quotes are as fetched 2026-12-26 and not rechecked since: the conference's copy returned a web page and
the ACM's refused the fetch, 2026-12-27.
Fixtures: `dbts_b1`'s 2.1 MB jump frame and a 250 kB frame ([`controllers.md`](controllers.md) §Our traffic); the
links of [`link-profiles.md`](link-profiles.md). Nothing here is a phone's time.

**The answer, short (theory).** The smallest change is at our server's window, on quinn's public `Controller` trait:
`cubic-restart` underneath, its window capped at **twice the delivery rate times the least round trip**, as BBRv1
bounds its flight, and **a drain round that tells whose queue it is**: every 2 s, or at once when the round trip
passes three times the least, the window drops to one estimated BDP; if the round trip then falls near the least the
queue was ours and the cap holds; if it does not, twice, the cap lets go for the session (a neighbour's queue, or a
least round trip gone stale after a handover). On the reader's own cellular queue, over a whole fill, it takes a jump
from 914 to 215 ms at the median and from 1 710 to 1 037 ms at the slow tail (derived, the model within 5 ms),
at a cost to the fill of 0.4 % or less (model); where it misreads, it falls back to today's Cubic.
About 120 lines of server code, lab-only until a trial. The page or native client, the asks and the network were each
weighed and are second, by a sourced or read reason (§2–§4).

## 0 · What the pages on file already answer

* **The queue, and when it stands** (derived, [`controllers.md`](controllers.md) §The answer short and §Our
  traffic): with nothing lost CUBIC grows to the buffer's top, 500–725 ms at the cellular median; a jump ranked first
  waits behind it, **914 ms against 189** with no queue; HyStart++ leaves 66–157 ms during the opening fill and the
  top comes after 23–24 s of window-limited sending. "The queue stands only while a transfer near the buffer's size
  runs", not during a quiet read. Not worked again here.
* **Measured on recorded deep buffers** (measured, relay, [`evidence/controller-tests.md`](evidence/controller-tests.md)
  K1): `cubic-restart`'s jump ×2.24 (R1D) and ×1.69 (R2D) of `bbr-bound`'s, the fill a tie; it also sent 1.19× and
  1.17× the bytes, frames that were in flight when the want moved.
* **Rank does the jump, the buffer does not** (theory, `claude/order-claims-write-ahead` at `f7602318a`,
  `docs/transport/evidence/write-ahead.md` §answer): with the release's quinn patch a new want's frame "is sent after
  the bytes already in flight and nothing else". So what is left of the wait is the bytes in flight, the network's
  queue, which the server's window sets.
* **A bound on the window** (theory, [`links-and-needs.md`](links-and-needs.md) §CUBIC on wireless): "in flight ≤ k ×
  the path's BDP ... the standing queue is at most (k − 1) RTTs of the base path"; "CUBIC bounded so is no longer
  CUBIC by its specification but a hybrid"; and "A bounded BBR was measured and retired here ... the lesson applies to
  any bound read from a noisy estimate". §1 takes that lesson as its first constraint.
* **The loss side** is the controller decision's candidate (`claude/work-ledger:docs/queue/CONTROLLER-DECISION/page.md`
  §5: skip the cut on a loss that met no queue, under a 2 % bound). It changes the response to loss, this page the
  standing queue; the two compose and neither needs the other (theory).

## 1 · At our server's window (the candidate)

**The lesson it must not repeat** (measured, `transport-conclusions.md` at `6e9c126` §1): the bounded BBR, ×1.25 the
all-time least round trip, kept 17.6 % of a link beside a Cubic neighbour behind 20 packets and 2.5 % behind 500,
because "the smoothed round trip stands above 1.25 × the all-time minimum, so each cap shrinks the next". Any bound of
the form *g × rate × least RTT* has that spiral whenever the round trip stays above *g* × the least for a reason the
flow did not cause (derived: in flight *g·r·b* over a round trip *T* delivers *g·r·b/T*, below *r* once *T > g·b*).
The 2012 study that did the same thing in the phone names both causes and rests on the cellular queue being the
user's own: "in cellular networks, a base station typically has separate buffer space for each user", and "when a
user move from a location with small RTTmin to a location with large RTTmin, the flow may still memorize the previous
smaller RTTmin and incorrectly adjust the receive window, leading to potential throughput loss" (source, Jiang, Wang,
Lee, Rhee, *Tackling Bufferbloat in 3G/4G Networks*, IMC 2012, §5.2).

**The rule.** Over `cubic-restart`, `window() = min(cubic, max(g · rate · least_rtt, 4 · mtu))`, *g* = 2, where:

* *rate* is the largest delivery rate of the last 10 rounds, a sample per round of the bytes acknowledged over its
  span; a sample from an application-limited round counts only if it is larger (BBRv3's max filter, draft-07 §5.5.4, as
  the controller decision §4 item 4 reads it); no sample yet, no cap.
* *least_rtt* is `RttEstimator::min()` (read: public, `connection/paths.rs:326`; the session's minimum, kept by
  `migrate` (`connection/mod.rs`) only for an IPv4 peer at the same address, a NAT rebinding of its port; reset with
  a new controller on any other change).
* **No test on the smoothed round trip can let go.** While the cap binds on the reader's own queue, in flight is
  *g · r̂ · m* (r̂ the filter's max, m the least), so by Little's law the round trip is *g · m · r̂/r*: at or above
  *g* × the least whenever r̂ ≥ r, which a max filter over noisy samples always is (theory). A neighbour's queue or a
  stale least gives the same reading. *The first version let go after 20 rounds above g × least: on our own queue it
  let go 2–2.5 s into a fill with any noise (the review's round model), so its saving held only at a transfer's start.*
* **The drain round** (BBR's ProbeRTT, which drops in flight to 4 packets, or to half a BDP in v3, to re-read the
  least, `controllers.md` §BBRv1 and §BBRv3; here to one BDP, since only "near the least or not" is read). Every 2 s
  of holding, or at once when the smoothed round trip passes 3 × *least_rtt*, the window is *max(r̂ · least_rtt,
  4 · mtu)* for two rounds: the first empties our queue onto the link, the second is read. Its least sample at or
  under 1.25 × *least_rtt*: the queue was ours, hold. Above: the filter is reset to that round's delivery sample and
  one more round is read at the new estimate; above again, the cap lets go for the controller's life (quinn builds a
  new one on an address change). The reset is what keeps a real fall of the rate from letting go: the old r̂ over the
  new rate leaves a queue in the first reading, none in the second (model: no let-go when the rate halves).
* **Its own steady state against its threshold** (derived): on our own queue the read round holds in flight at
  *r̂ · m*, a queue of *(r̂/r − 1) · m*, so its round trip is *m · r̂/r* plus the jitter's least: under 1.25 × m while
  r̂/r < 1.25. A max of 10 samples with ±10 % noise sits near 1.08 (model), so the pass has ~0.17 m of margin; a filter
  that reads more than 25 % over the link (ack aggregation beyond that) fails it, and the cap lets go: today's Cubic.
  The alarm at 3 × least sits above the cap's own *2 · m · r̂/r* (2.0–2.2 m with that noise). *Built 2026-12-27 as
  (g + 1) × least, the same at g = 2: at g = 3 a 3 × alarm sits on the cap's own round trip
  ([`evidence/cubic-queue-cap.md`](evidence/cubic-queue-cap.md) §The build).*
* While the cap binds, Cubic is told the flow is application-limited, so it does not grow a window it cannot use
  (read: quinn's Cubic returns early on an app-limited ack, `congestion/cubic.rs:102`; RFC 9438 §5.8: "CUBIC does not
  increase its congestion window if a flow is application limited", as on file in `controllers.md`). **After a let-go
  it is not RFC 9438's Cubic:** in congestion avoidance quinn computes `t = now - ca_start_time` (`cubic.rs:131`) and
  the early return does not move that start, so `t` has run through the capped stretch, `w_cubic(t)` is far above the
  frozen window, and the window grows one MTU an acknowledged packet (`cubic.rs:161`), about a doubling a round, to the
  buffer's top or a loss (read; theory for the rate). quinn's Cubic does the same today after any quiet read in
  congestion avoidance, so it is today's quinn, not the RFC's. The public trait could reset `t` only through a
  congestion event at let-go (×0.7 on no loss) or a new inner controller (slow start from the initial window); neither
  is taken: the let-go cell is a queue someone else already holds at the top.
* *g* = 2 is BBRv1's `cwnd_gain` (source, draft-cardwell-iccrg-bbr-congestion-control-00 §4.2.3.2, as on file in
  `controllers.md`); its reason there is not quoted on file. The phone study's equivalent is λ = 3: "λ reflects the target RTT of DRWA ... λ = 3 has some
  throughput advantage over λ = 2 under certain scenarios. Further increasing it to 4 does not seems to improve
  throughput but only incurs extra delay" (source, IMC 2012 §5.4). The trial carries both.

**Not a cap on the session's rate or bytes.** A fixed cap holds a rate whatever the link; this follows the link each
round and always allows twice what the link was last measured to deliver, so on its own it never limits the rate a
link can carry for more than the rounds it takes to double up to it (derived below). What it bounds is the time a
byte waits in the queue, (g − 1) × the least round trip (derived, as `links-and-needs.md`).

**The cells** (derived; jump = queue + base round trip + frame ÷ rate; *today* is CUBIC at the buffer's top as in
`controllers.md`; the wired buffer is **assumed** 100 ms, no source on file gives one). They hold over a whole fill,
not its first seconds: over 30 s from the cap's steady state the model's own queue averages 23–28 ms at the median,
47–54 at the slow tail, 7–11 on Wi-Fi and 17–21 wired against the table's 26, 52, 10 and 20, with no let-go in any
seed (rate noise ±0–10 %, jitter 0–8 ms). *Scope of the buffer:* the source gives it in time, a loaded round trip of
0.7–0.8 s at the median and 1.8–2.3 s at the p90 ([`link-conditions.md`](link-conditions.md)); the slow tail keeps the
median's 725 ms, so its *today* is if anything short. A buffer fixed in bytes at the median's (≈ 9.3 MB) would be
≈ 4 s at 18 Mbit/s, past even that p90.

| link | rate · base RTT · buffer | 2.1 MB jump: today · capped · no queue | 250 kB jump: today · capped · no queue | fill |
| --- | --- | --- | --- | --- |
| cellular median | 103 Mbit/s · 26 ms · 725 ms | **914 · 215** · 189 ms | **770 · 71** · 45 ms | unchanged (theory) |
| cellular slow tail (p10 rate, p90 RTT) | 18 Mbit/s · 52 ms · 725 ms | **1 710 · 1 037** · 985 ms | **888 · 215** · 163 ms | unchanged (theory) |
| Wi-Fi median | 218 Mbit/s · 10 ms · 240 ms | 327 · 97 · 87 ms if the queue is ours; today's if shared (it lets go) | 259 · 29 · 19 ms; the same | unchanged; a neighbour's cell is the risk below |
| wired | 50 Mbit/s · 20 ms · 100 ms (assumed) | 456 · 376 · 356 ms, the same proviso | 160 · 80 · 60 ms | unchanged |

**Why the fill does not lose** (theory): in flight stays at ≥ 2 BDPs between drain rounds, and at about one in them,
so the bottleneck runs dry only by the round trip's jitter over two rounds every 2 s: 0.0–0.4 % of a 30 s fill on all
four links (model), under the ×1.02 at which K1's fill was read a tie (measured, `controller-tests.md`); on a deep buffer with nothing lost the cap also prevents the overflow whose cut today's Cubic takes, and it
leaves fewer frames in flight to be superseded when the want moves (K1's 1.19× bytes is the measured size of that).

**What refutes it, cell by cell:**

* **A radio whose rate rises tenfold in a second.** The cap doubles a round, so ×10 takes ⌈log₂ 10⌉ = 4 rounds; the
  standing queue today serves a rise at once, which is why "it is considered desirable to hold a standing queue that
  can utilize sudden increases of capacity" (source, RFC 9330 §6.3). For a 2.1 MB jump at the median when the link
  goes 10.3 → 103 Mbit/s: capped ≈ 231 ms (67, 134 and 268 kB in three rounds of 26 ms, then the other 1.63 MB at
  the new rate, then a round trip), today ≈ 262 ms (the old 725 ms of queue, 0.93 MB, drained at the new rate first)
  (derived, a fluid model; *corrected 2026-12-27*: was "≈ 250 ms, five doubling rounds"). Not worse for a jump; a fill
  under steady rises would lose up to four rounds a rise (theory). Refuted if the trial's fill on a recorded trace with
  fast rises loses more than its noise.
* **A least round trip stale after a handover** (same address, so quinn keeps its minimum): a base step ×3 puts the
  round trip past 3 × the old least, the alarm drains, both readings fail, and the cap lets go 0.36 s after the step
  (model, the median): today's Cubic for the rest of the session. Cost 0.7 % of a 30 s fill (model), and the saving.
  A step under 3× waits for the 2 s clock. Refuted if a trace with a base-RTT step shows the rate below the link for
  more than 2.5 s.
* **An idle session.** No rounds pass while nothing is sent, so the filter keeps the last rate and the first ask after
  the quiet is capped at 2 BDPs of it (theory); `cubic-restart`'s restart after an outage is unchanged. A rate that fell
  during the quiet leaves the cap too high: today's behaviour, not worse.
* **A shared queue** (home Wi-Fi, the household's router): a Cubic neighbour holds the queue, the drain round cannot
  empty it, and the cap lets go: at 3.0 s behind a full 725 ms buffer (the alarm, then three rounds of 751 ms), 1.0 s
  behind Wi-Fi's 240 ms, 2.1–2.2 s behind a shallow 1.5-base queue (the clock); our share over 30 s 45–49 % against
  the half two Cubics take (model, a neighbour fixed at that queue). This is the retired bound's cell, and the first
  the trial runs.
* **A radio's delay noise** lowers the least round trip below the typical base, so the cap reads tighter; *g* = 2
  absorbs noise up to one base round trip before the cap binds below the link, and the read round's 1.25 margin takes
  the rest (theory; model to 8 ms of jitter). The noise's size per packet is not known from a source here
  (`links-and-needs.md` §LTE and 5G).

**When its reading is wrong:** a rate read too high (aggregated acks) loosens the cap toward today; too low, the cap
doubles a round back to the link; a least too low, or a filter more than 25 % over the link, fails the drain round
and lets go; too high loosens the cap. Every wrong reading ends at today's Cubic or within a few rounds of the link's
rate; the worst starved stretch is the one before a let-go, ≤ 3 s in the model (theory, the rule above).

**Size (theory):** one wrapper beside `server/src/transport/restart.rs` (341 lines with its tests), on the public
trait only: a round counter, a 10-sample max filter, the drain round's three states and its clock, `window()` and the
app-limited pass-through; about 120 lines and 120 of tests. No pacer change: quinn refills its pacer at 1.25 × the
window over the smoothed round trip (read, `connection/pacing.rs:92`), which under the cap is about 1.25 × the
link's rate.

## 2 · In the page or the native client

The phone study's method, a receive window "λ ∗ RTTmin/RTTest ∗ cwndest" advertised by the phone (source, IMC 2012
§5.2, Algorithm 1), which "may reduce the latency experienced by TCP flows by 25% ∼ 49% and increase TCP throughput by
up to 51% in certain scenarios" (source, abstract). It changed the phone because the server was not theirs; ours is.

* **A browser's page cannot set it.** `WebTransportOptions` has `allowPooling`, `requireUnreliable`, `headers`,
  `serverCertificateHashes`, `congestionControl`, the two anticipated stream counts, `protocols` and
  `datagramsReadableType` (source, W3C Candidate Recommendation Snapshot, 30 July 2026, as read in
  [`../native/evidence/candidate-discovery.md`](../native/evidence/candidate-discovery.md)): no receive window. The
  `congestionControl` hint shapes only the browser's own sending ([`../CLIENTS.md`](../CLIENTS.md)).
* **A native client can**, through QUIC's connection credit (`MAX_DATA`), since every frame is its own stream. It reads
  the same two quantities as §1 from the far end, a round trip later, in credit steps, and has the same two failures,
  which its authors name (§1). It adds a second place for one estimate (theory).

Second to §1: the same rule, later, and only on the native client.

## 3 · In the asks

The network's queue is the bytes in flight beyond one BDP, and the window sets those, not what is owed: the write-ahead
page's bound is "for memory, and for the window that would otherwise block the new frame's write" (theory, §0). Fewer
bytes asked at once shortens the queue only if the server runs short of bytes to send below the link's rate, which is
a slower fill (theory). Asking the fill at a measured rate is §1's estimate in the page, a round trip later, and costs
the fill its margin. Ruled out by the brief's bar: it costs a fill.

## 4 · In the network

* **L4S.** "Very low queuing latency means less than 1 millisecond (ms) on average and less than about 2 ms at the
  99th percentile" (source, RFC 9330 §1). In 5G, Release 18 lets the operator mark in the radio network or the user
  plane function, chosen per flow by the operator's policy (source, TS 23.501 §5.37.3, as quoted in a 3GPP change
  request; the standard itself not read). Deployed: "On its live 5G Standalone network, SoftBank Corp. (“SoftBank”)
  used L4S to support next‑generation XR services" and "MasOrange introduced L4S to improve responsiveness for
  real‑time services" (source, a vendor's guide, 2026-06-09); a US operator announced it on its 5G Advanced network in
  July 2025 (secondary reports only; its newsroom refused the fetch). The marking reaches a sender only if it sends
  ECT(1) and answers marks as a scalable controller does; quinn-proto sends ECT(0) (read, `connection/mod.rs:1007`)
  and hands a CE mark to the controller as a congestion event with no bytes lost (read, `process_ecn`), which Cubic
  halves on. And L4S's own authors: "Cellular networks are further complicated by a perceived need to buffer in order
  to make hand-overs imperceptible. L4S cannot remove the need for all these different forms of buffering" (source,
  RFC 9330 §6.3).
* **Classic queue management in the radio network** (CoDel): "CoDel dramatically reduces the delay incurred by Cubic"
  (source, Sprout §5, on file in `links-and-needs.md`). Which operators run it: not found in a source.

Not ours to set, and on the reader's link only where an operator has chosen it: a later arm (ECT(1) and a Prague
response are a stack change), not the release.

**§2–§4 against §1, per link** (derived as §1's cells, 2.1 MB jump in ms: cellular median · slow tail · Wi-Fi · wired):

| place | jump | fill | size |
| --- | --- | --- | --- |
| §1, the server's window | 215 · 1 037 · 97 · 376 | −0.0 to −0.4 % (model) | ~120 lines, server |
| §2, a native client's credit at the phone study's λ = 3 (two least round trips of queue) | 241 · 1 089 · 107 · 396 | as §1, a round trip later (theory) | native client only, not sized; none in a page |
| §3, fewer bytes asked | today's: 914 · 1 710 · 327 · 456 unless the fill runs below the link | slower by what it withholds | the page, not sized |
| §4, L4S where an operator marks | ≈ 190 · 986 · 88 · 357 (< 1 ms of queue) | as the link | a stack change (ECT(1) and a scalable response), not sized |

## 5 · Verdict, with its scope

*Corrected 2026-12-27 by the trial (measured, [`evidence/cubic-queue-cap.md`](evidence/cubic-queue-cap.md) §The run):*
**retired.** Prediction 2 is refuted for both gains: beside a Cubic neighbour on 500 packets the capped flow held its
4-packet floor until a let-go at ~4 s and kept 36 % of the line against `cubic-restart`'s 52 %. Prediction 1 is refuted
by a let-go in every R1D visit: when the link's rate falls, the drain round's BDP is too large to empty the reader's own
queue. 3 holds; 4 fails at *g* = 2 by 0.6 %; 5 fails on K01's fill (×1.18–1.27). The text below is the theory as it
stood; its "within 0.4–3 s" and "the fill within 0.4 %" did not survive those cells.
The one rework the outcome table allowed was weighed in theory and none was taken (§7): the deep-queue question is
closed to the owner with `cubic-restart` and its cost.

**One candidate (theory):** the capped `cubic-restart` of §1. On the reader's own cellular queue it removes all but
one base round trip of the queue a jump waits behind (914 → 215 ms at the median, 1 710 → 1 037 at the slow tail,
derived, and over a whole fill by the model), the fill within 0.4 % (model); on a shared or stale-minimum path the
drain round lets go to today's controller within 0.4–3 s (model). Scope: derived from published link figures and the
code as read, and a one-flow fluid model with assumed noise; no radio, no relay run; the wired buffer assumed.

**Predictions for the lab trial** (each refutable on the relay, arms interleaved against `cubic-restart`):

1. R1D and R2D (the recorded 725 ms buffers): no let-go in a whole run (the trial logs each drain round's reading);
   the jump wait within ×1.2 of `bbr-bound`'s (K1's 1 328 and 738 ms), the fill within the noise of
   `cubic-restart`'s, bytes sent ÷ needed below `cubic-restart`'s 1.74 and 2.00.
2. The retired bound's cell (a Cubic neighbour behind 20 and 500 packets): our share within 10 points of
   `cubic-restart`'s, not the 17.6 % and 2.5 % of the bound that never let go.
3. A base-RTT step of ×3 mid-session (a stale minimum): the rate back to the link within 2.5 s of the step.
4. A rate step ×10 up: the fill within the noise of `cubic-restart`'s.
5. Wi-Fi and the release's measured cells (policer, after a quiet, random loss): within the noise of `cubic-restart`.

Prediction 2 or 3 refuted retires the candidate (the spiral is back). Prediction 1 refuted is read by its log: a
let-go on the recorded link's own queue means the drain round misreads it (the rule is reworked once, or the candidate
retired); no let-go and the jump still slow means the queue a jump waits behind is not the network's, and §0's cause
is wrong. 4 or 5 refuted is a cost to weigh against 1.

## 6 · For the owner, in plain words

On a phone's mobile data the network keeps a deep line of packets for each phone, often more than half a second of
them. The controller the release moves to, Cubic, keeps sending faster until that line is full, so a jump to a new
image has to wait for everything already queued ahead of it: about 0.9 s instead of 0.2 s on a median mobile link
(worked out, not measured), and on our lab's replayed mobile links the jump took about twice as long as with BBR.

The simplest fix is in our server: let Cubic run as it does, but never let it have more than about two round trips'
worth of what the link is currently delivering in flight. The link stays full, so the background load is no slower,
but the line in the network stays short, so a jump waits for one round trip, not half a second. That limit is not a cap
on speed: it follows the link every round trip and can double each round trip when the link gets faster.

The danger is the one that sank a similar idea here before: when the delay is not ours (another device on the same
Wi-Fi filling the line, or a phone that moved to a cell farther away), a limit like this keeps shrinking itself and
starves the session. The first version of this page tried to spot that from the delay alone, and a review showed it
cannot: the limit itself keeps the delay at the very level that rule read as "not ours", so within two or three
seconds it would have switched itself off on the phone's own line. The corrected rule does what BBR does: every two
seconds, or at once if the delay jumps, the server briefly sends only what the link carries for two round trips and
watches the delay. If it drops to the shortest seen, the line was ours and the limit stays; if it does not, twice,
the line is someone else's and the server goes back to behaving exactly as today. Worked out on a simple model, that
check costs the background load under half a percent, and steps aside within half a second to three seconds when the
delay is not ours. Changing the phone's or the page's side
instead can't be done from a browser, and does the same thing later; asking for less at once slows the background
load; and the network's own fix (L4S) exists on only a few operators and needs a change to the QUIC library. Nothing
here has been run: the next step is a lab trial against today's controller on the recorded mobile links and on the
cell where the old idea starved, with the predictions above written down first.

## 7 · One rework weighed, and none taken (theory, 2026-12-27)

*Decides:* whether one rework of §1, theory only, removes the trial's two refuted cells (NB500, R1D) and the let-gos
its review found on K1 and R2I ([`evidence/cubic-queue-cap.md`](evidence/cubic-queue-cap.md) §The run); or none, and
the deep-queue question goes to the owner closed. Weighed by a session that wrote none of the page, the protocol, the
build or the run. The two changes: **A**, no cap until a drain round first reads the queue as ours; **B**, the drain
sized from the last round's rate, not the filter's. Read from the trial's raw rows by
[`drain_misses.py`](../../lab/cubic-queue-cap/drain_misses.py) (its output
[`drain-misses-2026-12-27.txt`](../../lab/cubic-queue-cap/drain-misses-2026-12-27.txt)); NB500 by the round model's
shared queue (`shared()`, its output in [`.out`](cubic-on-a-deep-queue.out)).

**What the misses are (derived from the measured drain lines).** A read misses when its least sample is over 1.25 ×
the least; a drain's size is its logged rate × the least / 1452 bytes (derived: the logged rate is the filter's, so
this is the size the drain allowed, not the packets it sent). Binned at the receiver's 10 packets (below): on K1, with
no bottleneck queue, every miss is 7.0–8.0 ms over a 26.4 ms least, 22 of 26 reads on drains under 10 packets, 8 of
17 at 10–16, none of 12 at 16–32; on R1D 26 of 44 under 10 (none of its 14 at 8–10), 14 of 24 at 10–32, none of 5 at
32 or more, 27 of the 40 by 6.8–15.6 ms and 13 by 19–130 ms (the rate fall); R2I 34 of 36 at 16–32, none under 16,
6.9–15.0 ms; WIFI-HELD on a 10 ms least 11 of 14 at 10–16 and 22 of 121 at 16–32, none under 10, by 2.2–4.4 ms;
CELL-LONG 0 of 168, WIFI-LONG 0 of 169. The excess is about a quarter of the least on K1's misses (0.27–0.30 ×) and on
each cell's smallest, on either least (0.25–0.27 ×); R2I's and WIFI-HELD's reach about half, R1D's 4.85 ×. The client's QUIC stack, from its source (google/quiche `main` at `211fce416`,
fetched 2026-12-27; the pin of the trial's Chromium not checked): `quic_ack_decimation_delay, 0.25f, "The fraction of
a min_rtt when doing ack decimation, this fraction can be overridden by connection option AKD3."`;
`quic_max_retransmittable_packets_before_ack, 10, "Once ack decimation starts, the receiver sends an immediate ack
after this many retransmittable packets. […] Has no effect with unlimited ack decimation or after an ACK_FREQUENCY
frame is received."`; and `std::min(local_max_ack_delay_,
rtt_stats.min_rtt() * ack_decimation_delay_)` after the first `kMinReceivedBeforeAckDecimation = 100` packets
(`quic_received_packet_manager.cc`, `quiche_protocol_flags_list.h`, `quic_constants.h`). **Theory, for the reads
under 10 packets only, and not isolated** (no client-side ack log): a read round of fewer packets than the receiver
acknowledges at once has only delayed acknowledgements, each up to a quarter of the least late, so §1's pass margin of
1.25 × sits on the receiver's own delay and the host's milliseconds tip it over. It fits K1's 22 misses under 10
packets. Of R1D's 26 it fits the 6 at 6.8–8.0 ms (0.25–0.30 ×); 10 more at 8.4–15.6 ms (0.32–0.59 ×) are over K1's
band, and the last 10 at 19–130 ms (0.71–4.85 ×) are the rate fall; nor does it fit R1D's 14 passes at 8–10. **Not explained:** the misses on drains of 10 packets or
more, among them R2I's 34, WIFI-HELD's 33, R1I's 18 of 28, K1's 8 at 10–16, R1D's 14 at 10–32 and R2D's 2 at 16–32. One reading would keep the account, rounds
that sent fewer packets than their drain allowed (application-limited, after R2I's pause say), which the drain line
does not record: **untested**. By the read's excess, 14 of R1D's 16 let-gos have at least one read at most 1.45 × the
least among their two, K1's 14 all, R2I's 16 all, WIFI-HELD's 10 all; by its drain's size, that read is on 10 packets
or more in 7 of R1D's 14 and 4 of K1's 14, and both reads are in all of R2I's and WIFI-HELD's (M).

**Each change against the refuted cells:**

| cell | A (no cap until a read passes) | B (drain from the last round's rate) |
| --- | --- | --- |
| NB500 (P2) | **still loses**: share median 35.0 % (28.3–45.2) against `cubic-restart`'s 47.8 % (38.1–63.2) over 24 seeds, the built rule 40.6 % (23.4–47.6) (model; seeds are not paired across rules, the draws diverging once the windows differ). The drain still runs three deep-queue rounds of ~1 s at a few packets, whatever comes before it (theory) | no change: the read rounds are at the 4-packet floor either way (model: identical to the built rule; the model's B sizes only the first drain round from the last round's rate, the read round keeping the filter's top) |
| R1D (P1) | no change: the first read passed in 14 of 16 visits (M), so the cap starts as built | **still loses**: every let-go's second read is already sized from a round's own rate (§1's reset), at or under the last round's; a larger drain leaves no less queue (theory, a fluid queue), so B removes none of the 16 second misses, and a smaller drain is a sparser round, more ack-delayed reads |
| K1, R2I | no change: first read passed in 12 and 14 of 16 (M) | no change: the misses are on rounds with no bottleneck queue (K1, p50 0 ms, M), so the drain's size does not move the read; a smaller drain makes it sparser |
| STEP-RTT (P3, held) | no change: the cap starts at 2 s, the step is at 10 s | no change: after the ×3 step the last round delivered about 2/3 of r̂, the read is still at 3 × the least (theory), let-go as measured |

The cells that held (CELL-LONG, WIFI-LONG, STEP-RATE): A leaves the opening fill's queue at today's until the first
read, about 2 s; B's drain is at most the filter's, so it can only move a held read under the packets at which the
misses start (theory). Neither cost was needed to decide: each change already loses a refuted cell, and by the brief's
plan that is **none**.

**Why no third change saves it (derived from the measured drain lines).** A wider margin: K1's ack-delayed reads sit
at 1.27–1.30 × the least, NB20's neighbour's queue at 1.27–1.71 × (15.1–40.2 ms on 56.8): no margin passes the first
and lets go on the second. A denser read round is not shown to help: reads of 16–32 packets miss on R2I (34 of 36) and
WIFI-HELD (22 of 121) where WIFI-LONG's 164 of that size pass, and over 32 packets R1I's 2 of 2 and CELL-HELD's 4 of
172 miss (M), so the rows give no size above which a read passes; and a drain over the BDP leaves its own queue (R1D's
slow stretches 3.8 Mbit/s × 27 ms ≈ 9 packets, NB20 24, D). Nor can the server make the client acknowledge sooner:
`peer_ack_every` (`server/src/transport/tuning.rs`) works through an ACK_FREQUENCY frame, and "Headless Chromium 141
does not advertise `min_ack_delay`, so nothing this server sets shortens its ACK delay" (measured,
[`CLIENTS.md`](../CLIENTS.md); Chromium 148 not checked). The ack-delay
field corrects only an ACK frame's largest packet, and §1's wrapper reads every acknowledged packet through quinn's
public trait (not read further: a design of its own, not a rework). And on NB500 the cost is the read itself: two or
three rounds of a reduced window behind a neighbour's 960 ms queue (theory, the model above).

**The model's scope.** One flow against one Cubic in a fluid tail-drop queue, a drop at overflow landing on a flow
with its in-flight share, from the same start; no pacing, no acknowledgement delay. It ranks and does not size: for
the built rule it gives −9 points against `cubic-restart` at the median of six seeds (−7 over 24) and a let-go at 1.85 s, the trial −16 and
~4 s (M), so it understates the cost.

**Verdict (theory, with the measured drain lines):** **none.** The candidate stays retired, §1 is not rewritten and no
prediction is re-derived. The deep-queue question goes to the owner closed: `cubic-restart` with K1's measured cost
(the jump 1.7 × `bbr`'s on R1D and 1.6 × on R2D, M). What a later design would have to answer first, from these rows:
a read of "near the least" that the misses on a line with no queue cannot fail, their source found first, and a share cell that a
read lasting two deep-queue rounds cannot lose.

*For the owner, in plain words.* Two repairs were proposed for the fix that failed its trial: switch the limit on only
after the first check says the line is ours, and size the check from the latest speed. Worked through on paper and on
a simple model, neither saves it. Beside another download the check itself takes two or three seconds on a deep line,
whenever it runs, and that alone loses the share. And many of the check's false alarms came on a line with no queue
at all. Part of them may be the browser's own habit of waiting up to a quarter of a round trip before acknowledging a
few packets, against a check that allowed exactly a quarter; that is a reading on paper, not proven, and it does not
cover the alarms on larger rounds, whose cause is not known. A wider allowance would also miss a real neighbour on a
shallow line. So nothing is changed: the release keeps today's controller and its measured cost on deep mobile queues,
a jump about 1.6 to 1.7 times BBR's.
