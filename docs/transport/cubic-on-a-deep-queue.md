# Keeping the deep queue short under `cubic-restart`

*Decides:* whether one change keeps the queue a phone's cellular link holds for the reader short under the release's
next controller (`cubic-restart`) at no cost to a fill, and which. *Leads to:* one candidate, with its predictions, for
a lab trial; or none, with the reason, and the controller taken knowing the cost. Written 2026-12-26 on
`claude/cubic-on-a-deep-queue` (from `claude/release-gather-13` at `f85ee6319`). **Theory and sources only: nothing
here was built or run.** Labels: **read** (code or a page here), **source** (quoted from outside, fetched 2026-12-26),
**derived** (arithmetic shown), **theory**. quinn-proto is read at 0.11.19 as `scripts/patch_crate.sh` patches it.
Fixtures: `dbts_b1`'s 2.1 MB jump frame and a 250 kB frame ([`controllers.md`](controllers.md) §Our traffic); the
links of [`link-profiles.md`](link-profiles.md). Nothing here is a phone's time.

**The answer, short (theory).** The smallest change is at our server's window, on quinn's public `Controller` trait:
`cubic-restart` underneath, its window capped at **twice the delivery rate times the least round trip**, as BBRv1
bounds its flight, and **the cap let go whenever the round trip stays above twice the least for longer than the rate
filter's span**, which is the case where the queue is not ours (a neighbour's, or a least round trip gone stale after
a handover). On the reader's own cellular queue it takes a jump from 914 to 215 ms at the median and from 1 710 to
1 037 ms at the slow tail (derived), the fill unchanged (theory); where it misreads, it falls back to today's Cubic.
About 90 lines of server code, lab-only until a trial. The page or native client, the asks and the network were each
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
* *least_rtt* is `RttEstimator::min()` (read: public, `connection/paths.rs:326`; the session's minimum, kept across a
  NAT rebinding and reset with a new controller on an address change, `connection/mod.rs` `migrate`).
* **It lets go** when the smoothed round trip has stood above *g* × *least_rtt* for 20 rounds, twice the rate
  filter's span, and takes hold again when it falls below. A real fall of the rate raises the round trip only until
  the filter forgets the old rate (≤ 10 rounds); a neighbour's queue or a stale least does not end, so the cap yields
  before the spiral has cut the rate filter twice (derived: at worst *g·b/T* a round once the filter turns over).
* While the cap binds, Cubic is told the flow is application-limited, so it does not grow a window it cannot use
  (read: quinn's Cubic returns early on an app-limited ack, `congestion/cubic.rs:102`; RFC 9438 §5.8: "CUBIC does not
  increase its congestion window if a flow is application limited", as on file in `controllers.md`). When it
  lets go, Cubic carries on from where it was, which is today's behaviour.
* *g* = 2 is BBRv1's `cwnd_gain` (source, draft-cardwell-iccrg-bbr-congestion-control-00 §4.2.3.2, as on file in
  `controllers.md`); its reason there is not quoted on file. The phone study's equivalent is λ = 3: "λ reflects the target RTT of DRWA ... λ = 3 has some
  throughput advantage over λ = 2 under certain scenarios. Further increasing it to 4 does not seems to improve
  throughput but only incurs extra delay" (source, IMC 2012 §5.4). The trial carries both.

**Not a cap on the session's rate or bytes.** A fixed cap holds a rate whatever the link; this follows the link each
round and always allows twice what the link was last measured to deliver, so on its own it never limits the rate a
link can carry for more than the rounds it takes to double up to it (derived below). What it bounds is the time a
byte waits in the queue, (g − 1) × the least round trip (derived, as `links-and-needs.md`).

**The cells** (derived; jump = queue + base round trip + frame ÷ rate; *today* is CUBIC at the buffer's top as in
`controllers.md`; the wired buffer is **assumed** 100 ms, no source on file gives one):

| link | rate · base RTT · buffer | 2.1 MB jump: today · capped · no queue | 250 kB jump: today · capped · no queue | fill |
| --- | --- | --- | --- | --- |
| cellular median | 103 Mbit/s · 26 ms · 725 ms | **914 · 215** · 189 ms | **770 · 71** · 45 ms | unchanged (theory) |
| cellular slow tail (p10 rate, p90 RTT) | 18 Mbit/s · 52 ms · 725 ms | **1 710 · 1 037** · 985 ms | **888 · 215** · 163 ms | unchanged (theory) |
| Wi-Fi median | 218 Mbit/s · 10 ms · 240 ms | 327 · 97 · 87 ms if the queue is ours; today's if shared (it lets go) | 259 · 29 · 19 ms; the same | unchanged; a neighbour's cell is the risk below |
| wired | 50 Mbit/s · 20 ms · 100 ms (assumed) | 456 · 376 · 356 ms, the same proviso | 160 · 80 · 60 ms | unchanged |

**Why the fill does not lose** (theory): in flight stays at ≥ 2 BDPs, so the bottleneck never runs dry on a link whose
rate holds; on a deep buffer with nothing lost the cap also prevents the overflow whose cut today's Cubic takes, and it
leaves fewer frames in flight to be superseded when the want moves (K1's 1.19× bytes is the measured size of that).

**What refutes it, cell by cell:**

* **A radio whose rate rises tenfold in a second.** The cap doubles a round, so ×10 takes ⌈log₂ 10⌉ = 4 rounds; the
  standing queue today serves a rise at once, which is why "it is considered desirable to hold a standing queue that
  can utilize sudden increases of capacity" (source, RFC 9330 §6.3). For a 2.1 MB jump at the median when the link
  goes 10.3 → 103 Mbit/s: capped ≈ 250 ms (five doubling rounds of 26 ms from 67 kB, then a round trip), today ≈ 262 ms
  (the old 725 ms of queue, 0.93 MB, drained at the new rate first) (derived, a fluid model). A tie for a jump; a fill
  under steady rises would lose up to four rounds a rise (theory). Refuted if the trial's fill on a recorded trace with
  fast rises loses more than its noise.
* **A least round trip stale after a handover** (same address, so quinn keeps its minimum): the round trip then
  stands above *g* × the old least, and the cap lets go after 20 rounds: today's Cubic for the rest of the session
  (theory). Cost: up to 20 rounds at a rate the filter holds near the last measured, then nothing. Refuted if a trace
  with a base-RTT step shows the rate falling for longer than 20 rounds.
* **An idle session.** No rounds pass while nothing is sent, so the filter keeps the last rate and the first ask after
  the quiet is capped at 2 BDPs of it (theory); `cubic-restart`'s restart after an outage is unchanged. A rate that fell
  during the quiet leaves the cap too high: today's behaviour, not worse.
* **A shared queue** (home Wi-Fi, the household's router): a Cubic neighbour holds the queue, the round trip stands high,
  the cap lets go within 20 rounds (theory). This is the retired bound's cell, and the first the trial runs.
* **A radio's delay noise** lowers the least round trip below the typical base, so the cap reads tighter; *g* = 2
  absorbs noise up to one base round trip before the cap binds below the link, and the let-go rule catches the rest
  (theory). The noise's size per packet is not known from a source here (`links-and-needs.md` §LTE and 5G).

**When its reading is wrong:** a rate read too high (aggregated acks) loosens the cap toward today; too low, the cap
doubles a round back to the link; a least too low trips the let-go rule; too high loosens the cap. Every wrong reading
ends at today's Cubic or within a few rounds of the link's rate, none at a starved session (theory, the rule above).

**Size (theory):** one wrapper beside `server/src/transport/restart.rs` (341 lines with its tests), on the public
trait only: a round counter, a 10-sample max filter, the let-go counter, `window()` and the app-limited pass-through;
about 90 lines and 100 of tests. No pacer change: quinn paces at the window over the smoothed round trip (read,
`connection/pacing.rs`), which under the cap is about the link's rate.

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

## 5 · Verdict, with its scope

**One candidate (theory):** the capped `cubic-restart` of §1. On the reader's own cellular queue it removes all but
one base round trip of the queue a jump waits behind (914 → 215 ms at the median, 1 710 → 1 037 at the slow tail,
derived), the fill unchanged; on a shared or stale-minimum path it falls back to today's controller within 20 rounds.
Scope: derived from published link figures and the code as read; no radio, no relay run; the wired buffer assumed.

**Predictions for the lab trial** (each refutable on the relay, arms interleaved against `cubic-restart`):

1. R1D and R2D (the recorded 725 ms buffers): the jump wait within ×1.2 of `bbr-bound`'s (K1's 1 328 and 738 ms),
   the fill within the noise of `cubic-restart`'s, bytes sent ÷ needed below `cubic-restart`'s 1.74 and 2.00.
2. The retired bound's cell (a Cubic neighbour behind 20 and 500 packets): our share within 10 points of
   `cubic-restart`'s, not the 17.6 % and 2.5 % of the bound that never let go.
3. A base-RTT step of ×3 mid-session (a stale minimum): the rate back to the link within 20 rounds.
4. A rate step ×10 up: the fill within the noise of `cubic-restart`'s.
5. Wi-Fi and the release's measured cells (policer, after a quiet, random loss): within the noise of `cubic-restart`.

Prediction 2 or 3 refuted retires the candidate (the spiral is back); 1 refuted means the queue is not where this page
says it is; 4 or 5 refuted is a cost to weigh against 1.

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
starves the session. So the proposal adds one rule: if the delay stays high for longer than our own queue could
explain, the limit steps aside and the server behaves exactly as today. Changing the phone's or the page's side
instead can't be done from a browser, and does the same thing later; asking for less at once slows the background
load; and the network's own fix (L4S) exists on only a few operators and needs a change to the QUIC library. Nothing
here has been run: the next step is a lab trial against today's controller on the recorded mobile links and on the
cell where the old idea starved, with the predictions above written down first.
