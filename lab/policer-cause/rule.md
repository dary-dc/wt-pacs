# POLICER-CAUSE: theory, candidates and the rule (written 2026-12-12 14:13 UTC, before any row)

The question: behind `policer-10` (H2-ARM-EXT, `claude/h2-arm-build` `12c6a0093` `docs/transport/evidence/h3-fetch.md` §The extension) our
WebTransport fetched one 467 kB clip in 33-38 s under `cubic-restart` and 2.3-66.9 s under `bbr` (3 of 12 checks stalled 15 s
without a byte), where nginx 1.29.8's HTTP/3 took 3.7-4.9 s and its HTTP/2 1.5-1.8 s, through the same 10 Mbit/s token bucket that
dropped 41 % of the packets offered to it (**measured** there). Why?

## Theory (sourced; quotes verbatim)

**The policer.** `tc-tbf(8)`: "Tokens arrive at a steady rate, until the bucket is full." / "If no tokens are available, packets
are queued, up to a configured limit." / "burst ... Size of the bucket, in bytes. This is the maximum amount of bytes that tokens
can be available for instantaneously." The host's `policer-10` is `tbf rate 10mbit burst 32kb limit 3kb` under a netem with no
rate (`lab/host/egress-profile` on `claude/h2-arm-build`): a 32 kB bucket, about two 1.2 kB packets of queue, the rest dropped.
So a sender above 10 Mbit/s for longer than the bucket lasts loses the excess, with no queue to delay it first (**theory**): no
delay signal, only loss.

**quinn 0.11.19's sender** (the release's; `quinn-proto` source):

* Pacing, `connection/pacing.rs`: "The bucket refills at a rate slightly faster than one congestion window per RTT"; "The 5/4
  ratio used here comes from the suggestion that N = 1.25"; burst `capacity.clamp(MIN_BURST_SIZE * mtu as u64, MAX_BURST_SIZE *
  mtu as u64)` with `MIN_BURST_SIZE: u64 = 10` and `BURST_INTERVAL_NANOS: u128 = 2_000_000; // 2ms`.
* Loss detection, `connection/mod.rs` `detect_lost_packets`: "if packet_too_old || largest_acked_packet >= packet +
  packet_threshold"; persistent congestion: "Two ACK-eliciting packets lost more than congestion_period apart, with no ACKed
  packets in between", `congestion_period = self.pto(SpaceId::Data) * self.config.persistent_congestion_threshold` (3 by default,
  `config/transport.rs` "persistent_congestion_threshold: 3").
* Cubic, `congestion/cubic.rs` `on_congestion_event`: "self.ssthresh = cmp::max((window * BETA_CUBIC) as u64,
  self.minimum_window());" and, "if is_persistent_congestion", "self.window = self.minimum_window();" where `minimum_window` is
  "2 * self.current_mtu".
* BBR, `congestion/bbr/mod.rs`: `on_congestion_event` only does "self.loss_state.lost_bytes += lost_bytes;", and `window()`
  applies the recovery window only "if self.recovery_state.in_recovery() && self.mode != Mode::Startup": in Startup a loss does
  not lower what BBR may send.
* MTU black holes, `connection/mtud.rs`: "When the number of suspicious loss bursts exceeds [`BLACK_HOLE_THRESHOLD`], we judge the
  evidence for an MTU black hole to be sufficient", "const BLACK_HOLE_THRESHOLD: usize = 3;" and a burst is suspicious if it
  "contains no packets that are (a) smaller than the minimum MTU or (b) smaller than a more recent acknowledged packet".
* The server's `cubic-restart` (`server/src/transport/tuning.rs`): "Cubic that restarts slow start after a silence instead of
  halving."

**nginx 1.29.8's QUIC sender** (`src/event/quic/ngx_event_quic_ack.c`): on a loss, "cg->ssthresh = cg->in_flight *
NGX_QUIC_CUBIC_BETA / 10;" (`NGX_QUIC_CUBIC_BETA 7`) "cg->window = ngx_max(cg->ssthresh, cg->mtu * 2);", after "cg->in_flight -=
f->plen;": the cut is taken from what is in flight, the lost packet already out of it; persistent congestion: "cg->window =
cg->mtu * 2;", but nginx computes it only over "packets mentioned within ACK ranges of the latest ACK frame". nginx has no pacer
in this tree (no pacing in `ngx_event_quic_output.c`), and GSO only when "qc->conf->gso_enabled" (`quic_gso`, off unless set).

**RFC 9002 §7.6**: "When a sender establishes loss of all packets sent over a long enough duration, the network is considered to
be experiencing persistent congestion", the duration "(smoothed_rtt + max(4*rttvar, kGranularity) + max_ack_delay) *
kPersistentCongestionThreshold".

**What theory makes firm on the relay** (checked first, else the result counts for nothing): with the bucket on, a back-to-back
burst passes 27 packets of 1 200 B and drops the rest, and a sender paced under 10 Mbit/s loses nothing
(`lab/policer-cause/policer_test.py`, mutants killed); in a run, the relay's `policed` count is above 0 under `POL10` and 0 under
`SH10`, and what the policer passes in any visit is at most 10 Mbit/s plus one bucket (**derived** from the tally and the drop log).

## The candidate causes, each with what separates it

| | candidate (**theory**) | reading | intervention |
| --- | --- | --- | --- |
| C1 | BBR keeps Startup's gain through the drops (loss-blind in Startup), so most of what it sends is policed and resent | the loss trace's lost bytes and the policed share per visit, BBR's mode in the cc trace | arm `bbr-bound` (the release's BBRv3 loss bound) against `bbr` |
| C2 | `cubic-restart` re-enters slow start after each quiet spell, so each visit overshoots the bucket again | the cc trace's window per visit start | arm `cubic` against `cubic-restart` |
| C3 | persistent congestion drops Cubic to two packets, and Cubic's growth from there is slow | loss-trace rows with `persistent: true`, window after = 2 MTU | a lab flag raising the threshold out of reach (built only if C3's reading shows it) |
| C4 | the policer's loss bursts of full-size packets trip quinn's MTU black-hole detector | `black_holes_detected` in the session's path stats | a lab flag turning MTU discovery off (built only if C4's reading shows it) |
| C5 | the client's flow-control credit holds the server while a hole is resent | `frame_tx` DATA_BLOCKED and STREAM_DATA_BLOCKED counts | none on the server: a reading only |
| C6 | the stalls are the probe timeout's backoff after lost tails | gaps over 1 s with no ACK batch in the cc trace, and the drop log in that gap | none in quinn 0.11's config: a reading only |

C3 and C4 are built only if their reading shows them in a slow visit: a lever for a cause that never fires is a cost with no
question behind it.

## The rule

**Forms** (`lab/scripts/link_impair.py`): `POL10` = `--delay-ms 60 --rate-kbit 53000 --queue-pkts 1000 --police-kbit 10000
--police-burst 32768` (round trip 120 ms, inside the runners' 113-145 ms H min RTT; the host's ~53 Mbit/s as the line; tbf's
10 Mbit/s and 32 kB); `SH10` = `--delay-ms 60 --rate-kbit 10000 --queue-ms 120`: the same mean rate as a shaper with one round
trip of queue, no policer. The relay does not model tbf's 3 kB queue (two packets): it drops them.

**Harness**: `lab/bbr-filter/run.mjs` of `claude/bbr-start` `6e4888b9b` (`lab/policer-cause/run.mjs` here, the forms above added), the
release's server at this branch with `lab/ranked-deep-cause/log.patch` and `lab/policer-cause/stats.patch` (path stats: black
holes, blocked frames), `telemetry`, `lab-levers`, `lab-classify`; fixture `dbts_b1-q8-g8` and its exact series `dbts_b1`; cells
**F** (the view's fill alone, timed to its last frame) and **X** (the exact frame on request after the fill), Chromium headless;
arms interleaved in Williams order per form and round (`lab/order.mjs`). Counters on: the relay's tally and `--drop-log`, the cc
and loss traces, the session's path stats.

**Step 1, does the relay reproduce it.** Arms **AB** (`bbr`, the release) and **R** (`cubic-restart`), forms `POL10` and `SH10`,
5 rounds. For an arm, **reproduced** if its median F under `POL10` is at least ×4 its median under `SH10` and every `POL10` round
is slower than the slowest `SH10` round (H2-ARM-EXT: W ÷ H ×21-22 on K1, S ÷ H ×2.4-2.7; ×4 sits between the two). Not reproduced
for both arms: the row stops there, says so, and proposes the host confirmation as its own row with what was learned.

**Step 2, readings** on every `POL10` visit of step 1: the table's readings. A candidate whose reading is absent in every slow
visit (F above the arm's `SH10` median ×4) is **refuted by its reading**, with the count.

**Step 3, interventions**, only for the candidates step 2 leaves, each its own pair of arms on `POL10`, 5 rounds, interleaved:
C1 `bbr-bound` against AB; C2 `cubic` against R; C3 and C4 their lab flag on against off on R (and on AB where the reading
showed it there). A candidate **holds** if switching it off brings the arm's median F to at most half its own on, and every off
round is faster than the on arms' median; **refuted** if the off arm's median is within ×0.8-1.25 of the on arm's; otherwise
**not decided**. A one-off check that moves the median is not a cause until it holds.

**The packet log**: one slow `POL10` visit of the slowest arm captured with `tcpdump` on the relay's ports if the container has it,
else the relay's drop log and the server's traces for that visit; read against the claim.

Nothing adopted; nothing run on the lab host. Fixtures and limits go with every result: one container (4 CPUs), loopback with a
userspace relay, Chromium headless with software decode, one DBT series; the relay's policer is a model of tbf, not a carrier's.

## Amendment 1 (2026-12-12 14:17 UTC, before any row)

The built fixture's view is 23.2 MB (`dbts_b1-q8-g8`, 50 frames): its fill takes about 19 s at 10 Mbit/s (**derived**), and under
a collapse like H2-ARM-EXT's (467 kB in 33-38 s) many minutes a visit, past run.mjs's 180 s wait. So **the measure is cell P**, frame
0 of the view shown (one keyframe, the visit's first transfer, the size class of H2-ARM-EXT's clip), timed on the page's clock from
its navigation, the page fetched straight from the static host so that only the WebTransport session crosses the relay (on both
forms alike: no shaped page load inflates `SH10`). A P visit that times out counts as 180 s, slower than any measured one. **F and
X are dropped from steps 1 and 3**; step 2's readings are read on P visits. **7 rounds** a pair, not 5 (P is short). Every other
line of the rule stands; "median F" reads "median P".
