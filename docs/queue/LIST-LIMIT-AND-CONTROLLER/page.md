# W beside the congestion controller

*The owner, 12-31:* W, the limit on what is under way (`LIST-DESIGN/page.md` §4, draft 8), is sized to keep the link
full even when acknowledgements come late. Does that fight the congestion controller's job, keeping the network's
queue short included?
*Question, one:* with a fixed W and L beside each controller, who decides what is under way at each moment, and does
one ever undo the other's work? *Decides:* whether W stays, its size, and what the spec may promise about the network
queue.

Written 2026-12-31 by the row's session, theory and reading first, a model only where they did not decide.
Corrected in place 2026-12-31 by LIST-LIMIT-AND-CONTROLLER-FIX after its review's B1 (`LIST-LIMIT-AND-CONTROLLER-REVIEW/findings.md`):
BBR's mode is now traced, and every BBR figure names its mode; each corrected claim says what it said.
Labels: **quoted** (a source, verbatim), **read** (code, file and line), **theory**, **derived** (arithmetic from the
stated formulas, `limit.py`), **model** (`wsim.rs`, §0). Words are the spec's (§1 there): *under way*, *the QUIC send
buffer*, *the network queue*, L, W. Below: R the link's rate, m its shortest round trip, a how long the receiver holds
an acknowledgement, B the network queue's capacity, F a frame, P quinn's piece of 64 KiB, C what the controller alone
would keep in flight, U the QUIC send buffer.

Sources, fetched 2026-12-31: RFC 9002 (rfc-editor.org, text), RFC 9438 (same), draft-ietf-ccwg-bbr-07 (2 November
2026, the newest at ietf.org/archive: -08 answers 404), quinn-proto 0.11.19 from crates.io (the version
`patched/quinn-proto` builds; *Corrected 2026-12-31*: this said "its two patches touch neither congestion nor pacing";
`claude/release-v0` carries four quinn-proto patches, `patches/quinn-proto-0.11.19-*`, none in `congestion/` or
`pacing.rs`, but `held-ack-no-rtt` changes which acknowledgements give an RTT sample, an input to both controllers), and `server/src/transport/` on
`claude/release-v0`.

## 0 · The model, and what it lacks

`wsim.rs`, run inside quinn-proto 0.11.19 as a test (`run.sh`): quinn's own `Cubic` and `Bbr` controllers, its
`Pacer`, its `RttEstimator`, its app-limited rule (§1.1) and its loss thresholds (3 packets, 9/8 of the round trip),
beside a pretend link (one drop-tail queue of B bytes served at R, a fixed m), a pretend receiver (an acknowledgement
every 2 packets or after 25 ms; variants: every 10, or released every 20 ms) and the spec's server loop: a frame of
1.64 MB begins only while U < L = 64 kB, written in pieces of 64.8 kB while under way + a piece ≤ W, as quinn's send
window does. The list never runs out except in the quiet phase. Phases: 0–10 s at R, 10–15 s at R/4, 15–20 s at R,
20–25 s quiet, 25–30 s at R. Rows: `regions.tsv`, `late_acks.tsv`, `two_sessions.tsv`, `near_short.tsv`.
BBR's mode, traced (`bbr-modes.patch`, `WSIM_MODES=1 run.sh`): `modes.tsv`, a row per BBR session and phase (its mode
at the phase's end, `+` for `is_at_full_bandwidth`, the estimate, gain × BDP, `max_ack_height`, the window, when W
first held it, each change of mode), summed by `modes.py` into `modes.txt`; the trace moves none of the 416 rows.
**Lacks:** a real receiver's acknowledgement timing (Chromium's), jitter, any loss but the queue's, ProbeRtt's cost
measured anywhere, cubic-restart and bbr-bound (both read, §1), a phone, the product's four quinn-proto patches (the
crate runs as published), and a path MTU above 1 200 bytes (the product's after discovery can be larger, and the
packet counts in the loss thresholds and the pacer's burst cap follow from it). **Read, no longer distrusted** (*Corrected 2026-12-31*: this
said BBR's queue and loss without W were not quoted, its halved sample being perhaps the model's): quinn's BBR
*without* W loses 11 to 64 % of packets in 0–10 s on every link (`regions.tsv`, `near_short.tsv`, rows `bbr none`;
ProbeBw, Drain at far). The cause is quinn's, not the model's (read): `BandwidthEstimation::on_ack`
(`congestion/bbr/bw_estimation.rs`) takes one packet's bytes ÷ the time since the previous `on_ack`, and quinn calls it
once per packet of an ACK frame with one `now` (`connection/mod.rs:1529`, `:1620`), so the frame's first packet reads
a packet ÷ the gap between frames and the rest read 0 (`bw_from_delta` gives `None`, taken as 0). With k packets a
frame the estimate is about R ÷ k (model, `modes.txt`: R ÷ 2 on all eight links; 10.3 of 103 Mbit/s with a frame per
10 packets; 0.5 Mbit/s, a packet per 20 ms, with frames every 20 ms). Acknowledgements then come faster than the
estimate, `update_ack_aggregation_bytes` never resets its epoch, and `max_ack_height` grows at R − R ÷ k (derived,
(R − R ÷ 2) × 10 s: 64 MB at c725, 3.1 MB at 5 Mbit/s, 193 MB at 309; model at 10 s: 62.7, 3.0, 183 to 186 MB). In ProbeBw and Drain the window's target is gain × BDP + `max_ack_height` (`congestion/bbr/mod.rs`
`:313`–`:316`), so without W only losses bound it. Open: k under a real receiver (not modelled), and why no run of the
product has shown such loss, as this page first said (not re-checked here). No time from the model is a reader's.

## 1 · What each controller does when W or L holds the sender

### 1.1 What quinn calls application-limited (read)

`connection/mod.rs:947`, at the end of every `poll_transmit`: `self.app_limited = buf.is_empty() && !congestion_blocked;`.
One flag for the connection, passed with every acknowledgement to `on_ack` (`:1622`) and `on_end_acks` (`:1534`).
Pacing counts as blocked (`:635`), as RFC 9002 §7.8 asks, **quoted**: "A sender SHOULD NOT consider itself application
limited if it would have fully utilized the congestion window without pacing delay."

So **L never makes the sender application-limited** (theory, from the rule): L holds the *server* while the QUIC send
buffer has bytes in it, and those bytes are what the controller drains; the controller binds. **W does**: once the
window under way is full, quinn sends all it holds, finds the buffer empty with room in the window, and every
acknowledgement after that arrives application-limited. Model, c725 (103 Mbit/s, 26 ms, B 725 ms), 0–10 s: the share
of acknowledgements application-limited is 0.96 (2 MiB), 0.92 (4 MiB), 0.11 (10 MB), 0.00 (no W), under Cubic.

**Pacing is the same for every controller (read):** `connection/pacing.rs` adds `window as f64 * 1.25 * elapsed_rtts`
tokens, i.e. 1.25 × the window ÷ the smoothed round trip; BBR's own pacing rate is computed and not used
(`docs/transport/transport-conclusions.md` §1, *quinn's BBR read against the published BBRv1*). When W holds the sender
the window is above what is under way, so the pacer runs faster than the link and a burst of acknowledgements becomes
a burst into the network queue.

### 1.2 By controller

| | counted application-limited when | while held by W | after (W lets go, or a quiet read ends) |
| --- | --- | --- | --- |
| **Cubic** (quinn) | the flag | window frozen: `on_ack` returns at once (`congestion/cubic.rs:102`) | regrows toward `w_cubic(t)` with t counted *through* the held time (below) |
| **`cubic-restart`** | the flag | as Cubic: it rebuilds only on a congestion event closing a silence of 4 round trips with bytes owed (`restart.rs`), and W's acknowledgements keep coming | as Cubic; a quiet read owes nothing, so is no outage: "Nothing was owed before this send: an idle spell is no outage." (`restart.rs`, **quoted**) |
| **quinn's BBR** (`bbr`, the default) | the flag | estimates frozen; its window, gain × BDP + `max_ack_height`, already far above W in ProbeBw, where W first holds it on every model run but one (below; *Corrected 2026-12-31*: this said "in Startup, the window grows by every acknowledged byte and Startup is never left") | the all-time bandwidth maximum and minimum round trip stand (`transport-conclusions.md` §1, items 2 and 3) |
| **`bbr-bound`** | the flag, by round (`round_app_limited`) | as `bbr`, but a round losing over 2 % still caps the window at 0.85 × `in_flight.max(0.7 × BDP)` (`loss_bound.rs` `end_round`, `window()`) | the cap regrows 1, 2, 4… packets a clean round |
| **BBRv3** (spec only; quinn has none) | per packet, a "bubble" (§4.1.2.4) | `max_bw` keeps its last non-app-limited samples; `inflight_longterm` grows only when cwnd-limited | paces at `BBR.bw` on restart from idle (§5.4.1) |

**Cubic, quoted.** RFC 9438 §5.8: "CUBIC does not increase its congestion window if a flow is application limited.
Per Section 4.2, it is required that _t_ in Figure 1 not include application-limited periods, such as idle periods;
otherwise, W_cubic(_t_) might be very high after restarting from these periods." §4.2: "The elapsed time _t_ in Figure
1 MUST NOT include periods during which _cwnd_ has not been updated due to application-limited behavior". RFC 9002
§7.8: "When this occurs, the congestion window SHOULD NOT be increased in either slow start or congestion avoidance."

**Cubic, read: two departures that W bounds.** (1) quinn's `t = now - ca_start_time` (`cubic.rs:122`) counts held and
quiet time, against §4.2's MUST NOT. (2) Its step is one MTU per acknowledged packet (`if self.cubic_state.cwnd_inc >=
self.current_mtu { self.window += self.current_mtu; …}`, `:150`), not RFC 9438's target capped at 1.5 × cwnd a round
trip. Together (theory): after a held spell or a quiet read in congestion avoidance, Cubic regrows by up to one packet
per packet acknowledged, slow start's pace, until a loss or until W holds it again. W is what bounds that regrowth.
Also read: Cubic's `ssthresh` starts at `u64::MAX`, so before its first loss it is in slow start, and held there by W
its window drifts up only on the acknowledgements that find it not held: model c725, 5.1 MB at W = 2 MiB after 10 s,
10.1 MB at 4 MiB, with no loss.

**quinn's BBR, read: W can hold it in Startup.** `check_if_full_bw_reached` begins `if app_limited { return; }`
(`congestion/bbr/mod.rs:373`), so a round counts toward leaving Startup only when not application-limited. In Startup
`calculate_cwnd` (`:309`) does `self.cwnd += bytes_acked` under `(self.cwnd_gain < target_window as f32) ||
(self.acked_bytes < self.init_cwnd)`, which compares a gain of 2.885 with a window in bytes and so always holds. And
`window()` (`:485`) applies the recovery window only `self.mode != Mode::Startup`. `is_min_rtt_expired` is false when
application-limited (`:213`), so no ProbeRtt either. **So (theory):** if W holds the sender while BBR is still in
Startup, BBR never leaves Startup and its window grows by every acknowledged byte, losses not shrinking it.
*Corrected 2026-12-31*: this went on "its window grows by W's worth every round without end … and **W is the only limit left**",
and read the model as showing BBR "still held at 10 s" at c725, far, fast and near-short; the model never read BBR's
mode. **Model, mode traced** (`modes.tsv`, `modes.txt`): BBR enters **ProbeRtt at its first acknowledgement**
(`probe_rtt_last_started_at` is `None`, so `is_min_rtt_expired` holds, `:213`–`:216`; `transport-conclusions.md` §1
records it), sets `is_at_full_bandwidth` there after three rounds at a 4-packet window, and goes to **ProbeBw**
without Startup. Only where rounds are long (far; mid-short and far with late acknowledgements; two sessions on
slow-deep) does it pass through Startup, and it leaves through Drain. So W first holds BBR in ProbeBw or Drain, on every
run but one. **Held Startup is shown on one of the model's 80 BBR session-runs:** two sessions on slow-deep
(5 Mbit/s, 40 ms, B 2 MB) at 2 MiB, the second session in Startup from 0.27 s, held by W from 4.49 s, still in Startup
at 10 s with a 5.4 MB window (`two_sessions.tsv`): behind the first session's queue its rounds take seconds, so
Startup outlasts the time W takes to fill. **What grows the window everywhere else is the bandwidth sample (§0):** in
ProbeBw and Drain the window is `target_window.min(self.cwnd + bytes_acked)` with the target gain × BDP +
`max_ack_height` (`:313`–`:326`), and with the estimate at R ÷ 2 the ack height grows at R ÷ 2 while the link is
busy. Model, c725, ProbeBw at 10 s: gain × BDP 0.3 MB, `max_ack_height` 62.7 MB, window 63.0 MB, at 2 MiB, 4 MiB and
10 MB alike (*Corrected 2026-12-31*: this said "its window grows by W's worth every round"; it is set by the ack height, not by W).
It does shrink: as ack heights age out of their 10-round window (63.2 MB at 15.5 s, 56.6 MB at 16.5 s, the review's
trace), and through the recovery window on a loss (`window()`, `:485`, outside Startup). So quinn's BBR has no bound of its own but its losses (*corrected 2026-12-31, F1*): where the network queue is deep enough to hold its window's excess (c725, far, fast, near-short), W binds it; where it is not (slow-shallow, mid-short; slow-deep at 4 MiB and over, mid-deep at 10 MB), losses do, at 11 to 50 % of packets, and the rows are the same with W and without.
Where the network queue overflows, the loss goes on under W: near-short, 2 MiB, ProbeBw, 11 % of packets lost in
0–10 s and 21 % at R/4, the window at the phases' ends 1.4 to 80 MB (`near_short.tsv`).
`bbr-bound`'s cap would end that (read; its loss rule does not look at the flag for the cap), not run here.

**BBRv3, quoted.** §5.5.4: "By default, the estimator discards application-limited samples, since by definition they
reflect application limits. However, the estimator does use application-limited samples if the measured delivery rate
happens to be larger than the current BBR.max_bw estimate". `ProbeInflightLongtermUpward`: "if (!C.is_cwnd_limited ||
C.cwnd < BBR.inflight_longterm) return  /* not fully using BBR.inflight_longterm, so don't grow it */". A.7: "as long
as there is no loss and the rounds are application-limited, the connection stays in PROBE_UP (or STARTUP)
indefinitely." §3.8: "When unable to fill the pipe for a full round trip, BBR will not be able to measure the full link
bandwidth, and will mark a bandwidth sample as app-limited." Its short-term model reacts to loss "whether
application-limited or not" (§5.5.10.3, the paragraph before `bw_shortterm`). *Theory:* v3 held in Startup keeps a
bounded window (2 × `max_bw` × `min_rtt`) and paces at its estimate, so being held costs it nothing W does not already
cap; and v3 keeps the queue short on its own (§2, region 3), so W rarely holds it at all.

**In a quiet read** (the list empty, nothing under way): every controller sees no acknowledgement and changes nothing
(read); Cubic keeps its window (RFC 9002 §7.8 lets it, "A sender MAY implement alternative mechanisms … such as those
proposed for TCP in [RFC7661]"; quinn implements none), quinn's BBR enters ProbeRtt at the first acknowledgement after
10 s idle (`transport-conclusions.md` §1), v3 restarts pacing at its estimate. At the read's end the window that was
kept is spent at the pacer's 1.25 × window ÷ round trip until W or the window binds.

## 2 · The three regions

N = R (m + a) + 2P is what keeps the link full (`LIST-UNDER-WAY-LIMIT/page.md` §7; `LIST-IN-THEORY/page.md` §4). Then
**in flight = min(C, W − U)** (theory, from §1.1: W caps written-and-unacknowledged, quinn sends what the controller
allows). Two things follow before any region: **W never lengthens a network queue the controller keeps short**, since
what is in flight is never more than C; and **it can only shorten one, or idle the link**.

| region | who binds | the link | the network queue | the controller |
| --- | --- | --- | --- | --- |
| **1** · W < N | W | idle a share 1 − (W − 2P) ÷ (R (m + a)) | none of the session's | held (Cubic frozen; quinn's BBR in ProbeBw, its window far above W, §1.2; *Corrected 2026-12-31*: this said "in Startup unless a loss came first") |
| **2** · N ≤ W < C | W | full | W − U − R (m + ā), at most **(W − R m) ÷ R** in time, capped by B | held, as in 1 |
| **3** · W ≥ C | the controller | full if C ≥ N | the controller's own: Cubic up to B; quinn's BBR about 2 × its estimate × min RTT − R m, plus its ack height; v3 near none | free; W costs memory only |

ā is the mean time a delivered byte waits for its acknowledgement (0 to a). **Where C sits (theory):** Cubic's C grows
until the network queue overflows, so C = R m + B at its peak and 0.7 of it after a loss: on any link where B is over
W − R m, W is below C and region 2 holds. quinn's BBR has no working C in the model (§1.2: its ack height grows while the link is busy, with W or without;
*Corrected 2026-12-31*: this said "held in Startup"): region 2 where W ≥ N and the network queue holds W − R m; elsewhere the window its losses leave it binds, region 3 (*corrected 2026-12-31, F1*). v3's C is about R m to 1.25 R m: region 3 wherever W ≥ N. **So the region is set by the controller as
much as by the link,** and only under v3-like controllers does W stand aside.

**W keeps the queue short only where (W − R m) ÷ R is short** (derived, `limit.py`, a = 25 ms, the queue W allows
under Cubic or quinn's BBR when B is deeper):

| link | N | W = 2 MiB: region, Mbit/s, queue | 4 MiB | 10 MB |
| --- | --- | --- | --- | --- |
| 5 Mbit/s, 40 ms | 0.17 MB | 2, full, **3.3 s** | 2, full, **6.7 s** | 2, full, **16 s** |
| 20 Mbit/s, 40 ms | 0.29 MB | 2, full, 0.80 s | 2, full, 1.6 s | 2, full, 4.0 s |
| cellular median (103, 26) | 0.79 MB | 2, full, 0.14 s | 2, full, 0.30 s | 2, full, 0.75 s |
| cellular p90 (309, 52) | 3.1 MB | 1, 204, none | 2, full, 0.06 s | 2, full, 0.21 s |
| Wi-Fi median (218, 10) | 1.1 MB | 2, full, 0.07 s | 2, full, 0.14 s | 2, full, 0.36 s |
| Wi-Fi p90 (468, 26) | 3.1 MB | 1, 308, none | 2, full, 0.05 s | 2, full, 0.14 s |
| cellular median, far server (103, 150) | 2.4 MB | 1, 90, none | 2, full, 0.18 s | 2, full, 0.63 s |
| US cellular p90 (625, 55) | 6.4 MB | 1, 197, none | 1, 406, none | 2, full, 0.07 s |

(Links: `LIST-DESIGN/page.md` §4's table, from `docs/transport/link-conditions.md` §Link profiles, awaiting
LINK-DATA-AUDIT.) **Plainly:** at 4 MiB, W keeps the session's share of the network queue under about 0.3 s on links of
100 Mbit/s and faster, and does not on slow links with a deep queue, where it allows seconds: 1.6 s at 20 Mbit/s, 6.7 s
at 5. There only B, or a controller that keeps the queue short, shortens it.

**Model, c725 (B 725 ms), 0–10 s, the queue a packet met:** Cubic 131 ms at 2 MiB, 284 ms at 4 MiB, 551 ms at 10 MB
and 551 ms with no W (derived for region 2: 137 and 300 ms; 10 MB is region 3 there, Cubic's sawtooth under B).
quinn's BBR, in ProbeBw (*Corrected 2026-12-31*: this said "held in Startup"): 129 and 278 ms, the same as Cubic's, as region 2 says: W decides, whatever the
controller.

## 3 · Late acknowledgements

What a held acknowledgement costs is in N: the link needs R × (m + a) under way. **a is 0 to 25 ms** (Chromium's
maximum delay, `list-two-gains.md` §5): near 0 when acknowledgements follow every few packets of a steady flow, up to
25 ms for the last packets of a burst. The spec's ceiling (W − 128 KB) ÷ (m + 25 ms) is the worst case. Model, the
fast link at 2 MiB under Cubic, acknowledgements every 2 packets: 0.95 of the link where the worst case predicts 0.66 (derived:
with a = 0 it is 0.98).
**Thinned** (one acknowledgement per 10 packets): no change in the model at these rates (`late_acks.tsv`, Cubic: far, 2 MiB,
0.885 against 0.885 with no W). **Compressed by a radio** (released every 20 ms): a grows by up to 20 ms, and so does N:
far, 2 MiB, Cubic, 0.820 against 0.884 with no W (derived: (W − 2P) ÷ (m + 20 ms) = 0.90 of the link; the model is lower).
A burst of acknowledgements frees W in a burst, the server writes at once, and the pacer, refilling at 1.25 × a window
above what is under way ÷ the round trip (§1.1), sends it at once up to its bucket, `window × 2 ms ÷ srtt` clamped to
10 to 256 packets (`pacing.rs` `optimal_capacity`, `MAX_BURST_SIZE`; *Corrected 2026-12-31*: the cap was not said): the burst lands in the network queue, not on the link's rate
(theory). Under v3, whose window is near what is under way, the pacer would spread it.
**A loss:** quinn frees a piece only once all of it is acknowledged (`streams/state.rs`, test
`send_window_retains_selectively_acked_data`, read). A lost packet holds its piece, up to 64 KiB of W, for its
detection (3 packets or 9/8 of the round trip) and one more round trip for the resent copy (theory). Under Cubic the
same loss cuts C to 0.7 C, and when that falls below W the controller binds (region 3): W's lost room matters only
where W binds and C after the cut is still above it. Under quinn's BBR, its window far above W (§1.2), nothing else reacts.

## 4 · The rate falls and rises, a longer round trip, two sessions

* **Rate falls to R′.** Region 2's queue becomes (W − R′ m) ÷ R′: 4× longer at R/4. Cubic, held, does nothing until
  B overflows, then cuts and binds. quinn's BBR never sees it: its estimate is the all-time maximum
  (`transport-conclusions.md` §1, item 3) and in ProbeBw its window, gain × BDP + its ack height, is far above W (§1.2; *Corrected 2026-12-31*: this said "held
  in Startup it has no bound"); W, or `bbr-bound`'s loss cap, is the only bound. v3 held by W discards the lower samples (§5.5.4 above), but v3 is rarely held (§2). **Model, c725 at
  25.75 Mbit/s:** 580 ms at 2 MiB, 1.13 s at 4 MiB, 1.92 s at 10 MB and with no W, under Cubic; BBR, in ProbeBw, the same at 2 and
  4 MiB (derived: 0.63 and 1.28 s).
* **Rate rises.** W's ceiling (W − 2P) ÷ (m + a) caps the session; a held controller cannot change that. Cubic, held
  in region 2, has not grown for the new rate; when W lets go it regrows at slow start's pace (§1.2).
* **A longer round trip m′** (a far server, or a neighbour's queue): the ceiling falls to (W − 2P) ÷ (m′ + a). Beside
  a Cubic neighbour that keeps a 725 ms queue full, 2 MiB gives (2 MiB − 128 KiB) ÷ 0.75 s = 21 Mbit/s whatever the
  link (derived); 4 MiB, 43; 10 MB, 105. A W small enough to keep our own queue short starves us behind someone
  else's.
* **Two sessions on one link** add: under way is 2W, and the queue W allows is (2W − R m) ÷ R. Model, c725, Cubic,
  2 MiB each: 283 ms each (derived 300) against 131 ms for one. So **what W promises about the network queue is per
  session**. Under quinn's BBR the model split the link 21 / 79 at 2 MiB, both sessions in ProbeBw:
  one session's ack height stayed 0 and its window at gain × BDP, 0.3 MB, while the other's ack height grew to 37 MB
  (`modes.txt`; *Corrected 2026-12-31*: this said "one session held in Startup, the other not"). It split 13 / 87 with no W
  too, so that is the bandwidth sample's doing (§0), not W's.

## 5 · Without W, with L alone

In flight is C, and the controller decides everything (theory). What is lost, by controller:

| controller | without W | what W gave |
| --- | --- | --- |
| Cubic, `cubic-restart` | the network queue fills to B before a loss: at c725, 551 ms mean in the model against 131 ms at 2 MiB; at R/4, 1.92 s against 0.58 s | the queue capped at (W − R m) ÷ R where B is deeper |
| quinn's BBR, `bbr-bound` | its window, gain × BDP + its ack height, bounded only by losses: 11 to 64 % of packets lost in 0–10 s in the model (`bbr`, ProbeBw, Drain at far; §0; *Corrected 2026-12-31*: this said "not run"); with a sound sample, 2 × an all-time maximum × an all-time minimum, which never shrinks when the rate falls (§4, theory) | the only bound when the rate falls |
| BBRv3 | nothing: it keeps the queue near none itself | memory only |

**What else W bounds:** memory, at W per session plus the frame being written (`LIST-IN-THEORY/page.md` §4: a thousand
sessions at 10 MB hold at most 14 GB). Without W, under Cubic on a deep queue, a session holds C + L + F, up to B.
So **W stays**: under the controllers the server has, nothing else bounds the queue when the rate falls.

## 6 · W at 2, 4 and 10 MB, and one better way

| | 2 MiB (the build) | 4 MiB (the spec's proposal) | 10 MB (quinn's default, today's) |
| --- | --- | --- | --- |
| idles (region 1), of §2's eight links | 4: down to 90 Mbit/s at 150 ms | 1: US cellular p90, to 406 | none |
| the queue it allows under Cubic, 5 / 20 / 103 Mbit/s | 3.3 / 0.80 / 0.14 s | 6.7 / 1.6 / 0.30 s | 16 / 4.0 / 0.75 s |
| beside a 725 ms neighbour | 21 Mbit/s | 43 | 105 |
| quinn's BBR held in Startup (model, mode traced; *Corrected 2026-12-31*: this said c725, far, fast / c725, near-short / c725, fast) | 1 of 80 session-runs: slow-deep, the second of two sessions | none | none |
| memory, 1 000 sessions with 2 MB frames (W + two frames) | 6 GB | 8 GB | 14 GB |

**No fixed W keeps the queue short on a slow link and the link full on a fast far one** (as `LIST-IN-THEORY/page.md`
§4 found, now with the controllers read): at 20 Mbit/s, 0.29 MB fills the link and every byte above it waits under
Cubic; at 103 Mbit/s and 150 ms, 2.4 MB is needed.

**The better way found is not a different W but a controller that is not held by it.** W's two faults here are the
controllers': Cubic fills B (its design), and quinn's BBR has no working window of its own (a defect, §0 and §1.2): its
bandwidth sample reads about half the rate, its ack-height term then grows without reset while the link is busy, and W
is left as the only limit where the network queue is deep; on shallow ones its losses are (*corrected 2026-12-31, F1*). *Corrected 2026-12-31*: this said the defect was BBR held in Startup by W, repaired by growing
Startup's window only on acknowledgements not application-limited; that repair, RFC 9002 §7.8's rule, is built (draft
PR 1107) and moves the one model run where held Startup shows, nothing else. The repair the trace points to (theory,
read): take the ack rate once per ACK frame, over the bytes the frame acknowledged, so the estimate reads R and the
epoch resets whenever acknowledgements come no faster than that. Then BBR's window is about 2 × R m plus real
aggregation and its own queue about R m; where W is above that, W stands aside (region 3) except on rate falls. Not
run. A W that follows the link is not proposed: the owner
fixed W unless a dynamic one proves clearly better (12-31), and `LIST-IN-THEORY/page.md` §4 found its faults.

## Proposal

**W stays, fixed, at 4 MiB** (the spec's proposal, unchanged: it idles one of the eight links, against four at 2 MiB,
and allows 2.5× less queue than 10 MB on every link), with the spec's promise corrected and quinn's BBR repaired:

* **The promise, as the spec may state it:** under any controller, *the network queue this session adds is at most
  (W − R m) ÷ R, and never more than the controller alone would add*; on links under about 100 Mbit/s that bound is
  seconds, and only the controller shortens it. Not "W keeps the network queue short".
* **The fixes** (*Corrected 2026-12-31*: this named one, for held Startup, to be checked at c725, where the trace shows none):
  `BBR-HELD-STARTUP-FIX`, built (draft PR 1107), grows Startup's window only on acknowledgements not
  application-limited and moves the model's one held-Startup run; `BBR-BANDWIDTH-SAMPLE-FIX`, appended with its review,
  takes BBR's ack rate once per ACK frame, the fault that leaves quinn's BBR without a working window on every link.

Proposed lines for `LIST-DESIGN/page.md` (not edited there):
* §2.5, after "So what is under way has its own limit, W": "W never lengthens a queue the controller keeps short (in
  flight is min(C, W − U)); it shortens Cubic's to (W − R m) ÷ R, seconds below 100 Mbit/s (`LIST-LIMIT-AND-CONTROLLER`)."
* §4, after "Its size is open": "W holds the controller: Cubic and quinn's BBR count every acknowledgement as
  application-limited once W binds; quinn's BBR, its bandwidth sample reading about half the rate, then has a window
  far above W, and W is the only working limit on it where the network queue is deep; on shallow ones its losses are (`BBR-BANDWIDTH-SAMPLE-FIX`)." (*Corrected 2026-12-31*: this ended "quinn's BBR
  then never leaves Startup".)

## Verdict, with its scope

**Who decides:** whichever of W and the controller is smaller; W never adds queue, and under Cubic on a deep queue and
under quinn's BBR it is the one deciding (read, theory; model at c725 agrees within 10 %). **Does one undo the other:**
the controller never undoes W. *Corrected 2026-12-31*: this said "W undoes one thing: quinn's BBR's exit from Startup, by holding it, after which
BBR no longer bounds anything (read; model on five links)". W undoes BBR's exit from Startup only where it holds BBR in
Startup: read, and shown on one model run, a second session on a slow deep link. Elsewhere quinn's BBR has lost its own
bound before W holds it, with W or without, through its bandwidth sample; W is then the only limit on it where the network queue is deep, on shallow ones its losses are (F1), and W is not the
cause (read, derived; model: W binds on four of the eight links at 4 MiB). W keeps the queue short only on fast links (derived). Scope: the
eight links of §2, the model's eight (*Corrected 2026-12-31*: this said seven; no phone, no real receiver, MTU 1 200, the crate as published), quinn-proto 0.11.19, the spec's draft 8.

## For the owner, in plain words

W is a cap on how much one reader's session may have sent and not yet had confirmed. The congestion controller has its
own cap, and the smaller of the two wins at every moment. So W can never make the network's queue longer than the
controller would; it can only make it shorter, or leave the link idle when set too small.

Whether it actually makes the queue shorter depends on the controller. A controller that keeps queues short on its own
(BBRv3, which we do not have) is never reached by W, and W costs nothing but memory. Cubic fills whatever queue the
network has; there W is what limits it, but only to "W's worth of bytes", which is a fraction of a second on a fast
link and seconds on a slow one: 4 MB is 1.6 s at 20 Mbit/s. So the spec should promise a bound, not a short queue.

One real fault, corrected after a closer look: I first wrote that W traps our default controller, quinn's BBR, in
its start-up phase. Reading the controller's state inside the simulation shows that happens on one run only, a second
session joining a slow link whose queue is already full; a small fix for that is built. The larger fault does not
depend on W. quinn's BBR measures the link's speed one packet at a time, so when each acknowledgement covers two
packets it believes the link is half as fast as it is, counts the rest as bunched acknowledgements, and its own limit
grows by megabytes every second. With W, W is then the only thing limiting that session where the network's queue is deep; where it is shallow, or without W, only losses do.
Fixing that measurement is queued as its own row. With both fixes, I still propose keeping W fixed at 4 MiB.
