# What the congestion controllers we could run really implement, line by line against their specifications

*Opened 2026-12-25 for the controller decision (the owner's word of 2026-12-25: the controller is to be solved now, and the
arguments may not be our own numbers). Theory from source: no product change, no new measurement.* Labels: **source**
(quoted verbatim, file:line at the commit named), **derived** (worked here from the source), **measured** (someone's run;
whose and on what is said each time), **theory**. Where one of our own measurements is quoted, what of it belongs to our
implementation or our relay is said.

## 0 · Sources, pinned

| what | where, revision |
| --- | --- |
| quinn-proto **0.11.19**, as the server builds it | the crates.io tarball, SHA-256 `0e750cca…befbe` (the checksum `scripts/patch_crate.sh` pins); the tag `quinn-proto-0.11.19` = `8192ed39` (2026-09-30) |
| quinn's release branch `0.11.x` | `ae95a333` (2026-12-22): two BBR commits after 0.11.19, unreleased (§3) |
| quinn `main` | `72f03d46` (2026-12-22) |
| quinn PRs 3101, 3102 (into `0.11.x`); 2968, 3014 (into `main`); 2481 (BBRv3, draft) | heads `e213a9f7`, `639b2338`, `0fc3030c`, `04e4bc4c`, `0ebaf7e2`; issues 1254, 3017 |
| noq (a fork of quinn) `main`; its PR 936 (draft) | `e8516f8c` (2026-12-23); head `27f1334d` |
| Google QUICHE, Cloudflare quiche, picoquic, msquic, ngtcp2, s2n-quic, mvfst | `211fce41`, `39247d72`, `2c0fc2b0`, `26aef115`, `560ed2ec`, `21651ab5`, `7e9d5cbd` (each default branch, 2026-12-17 to 12-25) |
| ours | `claude/release-v0` at `f238db91`: `server/src/transport/{restart,loss_bound,tuning}.rs`, `lab/cc-classify/src/lib.rs`; `bbr-delivered` at `bd137bdb5` (not in the release) |
| specifications | RFC 9002, RFC 9438, RFC 9406, `draft-cardwell-iccrg-bbr-congestion-control-00` (BBRv1), `draft-ietf-ccwg-bbr-07` (BBRv3, 2026-11-02, the newest posted on 12-25) |
| advisories | RustSec `advisory-db` at `bc59f0e1` (2026-12-24) |

The PR and issue pages (descriptions, tables, maintainers' replies) were read through a page reader on 2026-12-25, not
the API (closed to this session): their figures are quoted as the reader gave them, and the review should check each
against the page. The code of every PR was read at its head commit, above. No person is named; maintainers are "a
maintainer", authors "the PR's author".

## 1 · quinn 0.11.19's BBR, the brief's claims checked

`quinn-proto/src/congestion/bbr/` at 0.11.19 (paths below are under it). Each claim **source**; consequence in the last
column.

| the brief's claim | verdict | the code |
| --- | --- | --- |
| it calls itself "Experimental! Use at your own risk." | **confirmed** | `mod.rs:19` `/// Experimental! Use at your own risk.`; `:22-23` "Based on google's quiche implementation … of BBR <draft-cardwell-iccrg-bbr-congestion-control>" — BBRv1. Still so on `main` (`mod.rs:19`). |
| the bandwidth filter is offered only samples above its maximum, so it never forgets one | **confirmed** | `bw_estimation.rs:65-66` `if !app_limited && self.max_filter.get() < bandwidth { self.max_filter.update_max(round, bandwidth); }`. `update_max` only ever sees a new maximum, so it takes `min_max.rs:58` `sample.value >= self.samples[0].value` → `fill(sample)`: the 10-round window (`min_max.rs:25` `window: 10`) never runs. The estimate is the largest sample of the connection's life. |
| a sample is one packet over the gap between two acknowledgements | **confirmed, and narrower** | `bw_estimation.rs:55-64`: `ack_rate` = the bytes of *this* `on_ack` call over `now − prev_acked_time`; `send_rate` = the bytes of the *last packet sent* (not the one acknowledged: `_sent` is unused, `:31`) over the gap between the last two sends; the sample is their minimum. quinn calls `on_ack` once per acknowledged packet with one `now` for the whole ACK frame (`connection/mod.rs:1615-1621`), so every packet after the first of a frame gives `now − prev = 0` → `bw_from_delta` `None` → 0 (`:56-60`): one packet per ACK frame over the gap between ACK frames is the only sample that counts. Packets sent in one GSO batch share `now`, so `send_rate` is `u64::MAX` (`:52`) and the sample is the ACK side alone. |
| the pacer refills at 1.25 windows a round trip and never reads `pacing_rate` | **confirmed** | `connection/pacing.rs:92` `let new_tokens = window as f64 * 1.25 * elapsed_rtts;` over `smoothed_rtt` (`:91`). `pacing_rate` leaves the controller only in `metrics()` (`mod.rs:498`) and reaches only path statistics (`connection/paths.rs:204, 284`). On `main` too: `pacing.rs:107`, plus a fixed cap `max_outgoing_bytes_per_second` (`dc864005`, not in 0.11.19). |
| the min RTT is the connection's lifetime's | **confirmed** | `mod.rs:411-412` `if self.is_min_rtt_expired(now, app_limited) \|\| self.min_rtt > rtt.min() { self.min_rtt = rtt.min(); }` — even on "expiry" it takes `RttEstimator::min`, which is `cmp::min(self.min, self.latest)` over the connection (`connection/paths.rs:338`) and never rises. ProbeRtt therefore cannot learn a longer path. |
| ProbeRtt starts at the first acknowledgement | **confirmed** | `mod.rs:213-218` `!app_limited && self.probe_rtt_last_started_at.map(… > 10 s).unwrap_or(true)`: `None` until the first ProbeRtt, so the first ACK that is not app-limited enters it (`:229-235`). At that moment the bandwidth estimate is 0, so `get_target_cwnd(0.75)` returns `init_cwnd` (`:269-271`): the window sits at 240 000 B for 200 ms (`:246`) plus the round that must end it (`:250`). |
| Startup compares a gain with a window in bytes | **confirmed** | `mod.rs:327` `} else if (self.cwnd_gain < target_window as f32) \|\| (self.acked_bytes < self.init_cwnd) {` → `self.cwnd += bytes_acked` (`:330`). `cwnd_gain` is 2.885 (`:80, :638`), `target_window` bytes: true for any window ≥ 3 B. In Startup the window grows by every acknowledged byte with no target. |
| the initial window is 240 000 B | **confirmed** | `mod.rs:534` `initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`, `:648` `200`, `congestion.rs:105` `1200`. RFC 9002 §7.2: "Endpoints SHOULD use an initial congestion window of ten times the maximum datagram size … while limiting
  the window to the larger of 14,720 bytes or twice the maximum datagram size" = 12 000 B: 240 kB is 20× it. quinn's own doc comment on the setter quotes that recommendation (`mod.rs:524`). |

**Found besides** (source):

* **Startup never ends while the sender is app-limited.** `check_if_full_bw_reached` returns at once on `app_limited`
  (`mod.rs:373-375`), and only a non-app-limited round counts towards the three without 25 % growth (`:386`). With
  `:327`, an app-limited connection stays in Startup and its window grows without bound — issue 3017 saw "~29 MB"
  (**measured** by its reporter, two Linux namespaces, 10 Mbit/s, 10 ms).
* **`app_limited` is the connection's flag at the time of the ACK, not the packet's.** `connection/mod.rs:947`
  `self.app_limited = buf.is_empty() && !congestion_blocked;` is set when sending; the controller is handed it for
  every acknowledged packet (`:1620`). The specifications mark each packet when sent (v3 `P.is_app_limited`, §4.1.1.3).
* **Loss does not move the model.** `on_congestion_event` only adds to `lost_bytes` (`mod.rs:475`); the bandwidth, the
  min RTT and the window target are untouched; recovery caps the window at `max(in_flight + acked, …)` for about a
  round (`:339-368`), and **not at all in Startup** (`:488` `in_recovery() && self.mode != Mode::Startup`). An ECN CE
  reaches every controller as `on_congestion_event(now, largest_sent_time, false, 0)` (`connection/mod.rs:1606`): 0
  lost bytes, so BBR ignores it; Cubic and NewReno cut.
* **No restart from idle.** `exiting_quiescence` is initialised `false` (`mod.rs:90`), cleared (`:261`) and never set:
  BBRv1's restart from idle is missing (draft-00 §4.3.4.4: "When restarting from idle, BBR leaves its cwnd as-is and paces
packets at exactly BBR.BtlBw"). After a quiet
  read the window is whatever it was, sent at the pacer's 1.25 × window / srtt.
* **A change of network keeps the state when the peer's IPv4 address is unchanged.** `connection/mod.rs:3068-3069`
  `if remote.is_ipv4() && remote.ip() == self.path.remote.ip() { PathData::from_previous(…) }` clones the controller
  (`paths.rs:116`); any other change builds a new one (a fresh Startup, with the first-ACK ProbeRtt).
* **Tests.** One test in `bbr/` (`min_max.rs`, the filter alone); none of the controller's behaviour. Cubic has two.

## 2 · The table: each rule of the specification against each implementation

followed **F**, changed **C**, missing **M**, not applicable —. "The reader pays" is **derived** for an image viewer:
an opening fill of a few MB, a scroll asking a few hundred kB at a time, a jump that must overtake, quiet reads of
seconds between gestures — app-limited most of the time.

### 2.1 quinn 0.11.19: NewReno, Cubic, the pacer

| rule (specification) | NewReno `new_reno.rs` | Cubic `cubic.rs` | the reader pays |
| --- | --- | --- | --- |
| initial window, ten datagrams capped at 14 720 B (RFC 9002 §7.2) | **F** `:162` = 12 000 B | **F** `:266` | nothing; the opening fill needs ~log₂(fill/12 kB) rounds |
| slow start: window += acked (RFC 9002 §7.3.1) | **F** `:56-58` | **F** `cubic.rs:96-98` | — |
| HyStart++ (RFC 9438 §4.10, RFC 9406) | — | **M** (no delay-based exit; slow start ends at the first loss) | a fill that outgrows the queue ends its slow start by overflowing it, then waits out recovery (RFC 9438 §4.10: "CUBIC SHOULD use the HyStart++ slow start algorithm") |
| no growth when the window is underused ("SHOULD NOT be increased", RFC 9002 §7.8) | **F** `:52` | **F** `:88` (both on the connection's flag, §1) | — |
| one reduction per recovery period (RFC 9002 §7.3.2) | **F** `:52`, `recovery_start_time` | **F** `:148-154` | — |
| β = 0.7, fast convergence (RFC 9438 §4.6, §4.7) | — (½, RFC 9002 `kLossReductionFactor`) | **F** `:156-167` | a radio loss costs 30 % of the window; nothing tells it from congestion (`restart.rs` and the classifier act on that, §2.3) |
| W_est, the Reno-friendly region (RFC 9438 §4.3: accumulated per ACK) | — | **C** `:41-46` RFC 8312's closed form `W_max·β + 3(1−β)/(1+β)·t/RTT` (the file's own comment, `:9`: "recommended value in RFC8312") | near nothing at our windows |
| *t* excludes application-limited periods ("it is required that _t_ … not include application-limited periods, such as idle periods", RFC 9438 §5.8) | — | **M** `:113` `let t = now - ca_start_time;` counts the quiet read | after a quiet read the cubic target has run on; the first acknowledgements of the next gesture each add up to `(W_cubic − cwnd)/cwnd · mtu` (`:124-128`): a burst into the queue, theory, size not derived |
| persistent congestion: window to the minimum (RFC 9002 §7.6.2) | **F** | **F** `:170-179`, but `ssthresh` is reduced twice (`0.7 × 0.7 W`); fixed on `main` (`2a9f45e4`), not on 0.11.x | rare (three PTOs) |
| pacing `rate = N * congestion_window / smoothed_rtt`, N = 1.25 (RFC 9002 §7.7) | **F** `pacing.rs:92` | **F** | for loss-based controllers this is the specified pacer |

### 2.2 quinn 0.11.19's BBR against BBRv1 (its own model) and BBRv3

| rule | BBRv1, draft-00 | BBRv3, draft-07 | quinn 0.11.19 | the reader pays |
| --- | --- | --- | --- | --- |
| rate sample: per packet, delivered over the interval it was in flight, app-limited marked per packet | §4.1.1 ("delivery rate sample") | §4.1, `P.is_app_limited` (§4.1.1.3) | **C** one packet per ACK frame over the gap between frames (§1); the flag the connection's | a compressed pair of ACKs (Wi-Fi block acks, LTE grants) reads as a rate far above the link; a quiet read can mark busy packets app-limited and the reverse |
| max-bandwidth filter | "BtlBwFilterLen is 10 packet-timed round trips" (§2) | "BBR.MaxBwFilterLen … = 2 (representing up to 2 ProbeBW cycles …)" (§2.11) | **M** the window never runs: lifetime maximum (§1) | the estimate only rises; after one high sample the window and the queue stay high for the connection's life |
| min-RTT filter | "RTpropFilterLen is 10 secs" | "BBR.MinRTTFilterLen is 10 secs" | **M** lifetime minimum (§1) | after a move to a longer path the BDP is undervalued; ProbeRtt cannot correct it |
| ProbeRTT | every 10 s, cwnd 4 packets, 200 ms | "Up to once every BBR.MinRTTFilterLen = 10 seconds", 0.5 × BDP, 200 ms (§5.3.4.1); not entered on a restart from idle (§5.3.4) | **C** 0.75 × BDP (`:277-279`), 200 ms; **wrongly at the first ACK** (§1); suppressed while app-limited (`:214`) | +200 ms + a round to every opening fill (PR 3101: 0.59 → 0.33–0.38 s for 2 MiB at 50 ms, **measured** by its author) |
| Startup gains | pacing 2/ln 2 ≈ 2.89, cwnd 2.89 | pacing 2.77, cwnd 2 | pacing 2.885 unused (the pacer); cwnd: **M** grows by every acked byte (`:327`) | Startup is slow start with no ceiling; app-limited, it never ends (§1) |
| Startup exit | 3 rounds < 25 % growth | the same, or a round losing > 2 % ("BBR.LossThresh"), or ECN | **F** the 3 rounds (`:376-389`), counted only on non-app-limited rounds; or in recovery at a round start | — |
| loss response | none in the model | `inflight_hi`, `bw_lo`, `inflight_lo`, β = 0.7, 2 % threshold (§5.5.10) | **M** about a round of packet conservation, none in Startup (§1) | a policer's drops never lower the rate: the loss is sustained (§3) |
| ProbeBW | 8 phases `[1.25, 0.75, 1 × 6]`, one min RTT each | DOWN / CRUISE / REFILL / UP, next probe in 2–3 s or ≤ 63 rounds | **F** v1's cycle (`:642`), but the gains act only through the window, since the pacer ignores them | v1's probing as a window, not a rate |
| pacing at `pacing_gain × BtlBw` | the primary control (§4.2.1) | "Both the control of the data rate (via the pacing rate) and data volume … are important" (§3.1) | **M** computed (`:284-307`), never used (§1) | the in-flight is bounded only by the window: 2 × the (over-)estimated BDP + aggregation, sent in pacer bursts of 2 ms of window, 10 to 256 datagrams (`pacing.rs:145-151`) |
| cwnd = gain × BDP + ACK aggregation | `cwnd_gain` 2 | `cwnd_gain` 2 + `extra_acked` | **F** in form (`:313-326`), on the faulty bandwidth and min RTT | the queue a jump waits behind: about (2 k − 1) × BDP, k the overestimate (derived) |
| restart from idle | leave cwnd, pace at BtlBw (§4.3.4.4) | §5.4 | **M** (§1) | the first flight after a quiet read leaves at the old window |
| ECN | none | "does not specify a specific response to ECN" (§3.8) | ignored (§1) | — (ECN is rarely on a phone's path) |
| initial window | the transport's | "C.InitialCwnd: The initial congestion window set by the transport" | 240 000 B (§1) | a 240 kB first flight into a fresh path: fast on a clean one, an overflow on a shallow one |
| tests | — | — | the filter only | no defect of §1 was caught by a test |

### 2.3 Ours, over quinn's public `Controller` trait

| controller | what it changes | against which rule | what it leaves |
| --- | --- | --- | --- |
| `cubic-restart` (`restart.rs`) | a congestion event whose lost packets all predate an ACK silence of 4 RTTs (`:15` `SILENCE_RTTS: u32 = 4`) rebuilds Cubic: slow start from 12 000 B, no ssthresh (`:103-104`); an idle spell with nothing in flight is not a silence (`:65-67`) | RFC 9438 has no outage rule; RFC 9002 §7.6 (persistent congestion) is the nearest, and harsher | everything of §2.1, HyStart++ and *t* over idle included |
| `bbr-bound` (`loss_bound.rs`) | v3's loss bound alone: a round losing > 2 % (`:12`) caps the window at 0.85 × `inflight_hi` (`:16`), `inflight_hi` ≥ 0.7 × BDP (`:14`), regrown 1, 2, 4 … packets a clean round; BDP from rounds delivered (its own 10-round filter, `:18`, `:94`) | v3 §5.5.10 in part | quinn's BBR underneath: the lifetime filter, the first-ACK ProbeRtt, Startup's window, the ignored pacing rate; v3's `bw_lo`, its probing and its ProbeRTT |
| `cubic-classify` (lab only, `lab/cc-classify/src/lib.rs:54-57`) | drops a loss that met no queue (round trip at the loss near the min) before Cubic sees it | none (research) | not in the release |
| `bbr-delivered` (`bd137bdb5`, not in the release) | holds BBR's window to 2 × a BDP from the rate a round delivered | v1's cwnd rule on a round-based rate | the rest of quinn's BBR |

The release's default is `bbr` (`tuning.rs:16-17` `#[default] Bbr,`, the default since 2026-12-11), with no change of ours to it.

<!-- §2.4 the BBRv3 implementations, §2.5 the other stacks: below -->

## 3 · quinn's BBR as released, on four links

**Derived** from §1, then set beside what others measured. *k* is the bandwidth overestimate, BDP the true one.

* **Jitter.** The sample is one packet over an inter-ACK gap; jitter or aggregation shortens some gaps, and the lifetime
  maximum keeps the shortest. *k* grows with the connection's exposure and never falls. The window is 2 *k* BDP +
  aggregation, so the standing queue is about (2 *k* − 1) BDP: at *k* = 2.9 on 1 MB/s × 100 ms, (590 − 100) kB / 1 MB/s ≈
  0.49 s. *Beside it:* PR 3102's author, a simulated 1 MB/s, 100 ms path: estimate 2.9 MB/s, window 590 kB, "standing
  queue about 0.5 s" before; 1.0 MB/s, 209 kB, 0.11 s after (**measured**, simulation). Issue 3017's reporter, 10
  Mbit/s, 10 ms, two namespaces: pacing 4–14 × the link, a 64-byte request's p95 0.4–2.4 s against ≈ 0.15 s
  (**measured**). Ours: at 150 ms quinn's `bbr` sent about twice what the path holds (sent-bytes ratio 2.1 through the
  relay, 2.05 through a kernel qdisc; the kernel's `bbr` 1.07: [`evidence/sent-bytes.md`](evidence/sent-bytes.md),
  **measured** — the excess is our sender's, not the relay's).
* **A deep queue.** Nothing bounds the in-flight but the window, and nothing in the window falls without the filter
  falling. A jump is queued behind ≈ (2 *k* − 1) BDP; at *k* = 2 on a 20 Mbit/s, 50 ms path that is 375 kB ≈ 150 ms
  added to every ask (derived). Ours: on the viewer through the relay (20 Mbit/s, a 100 ms queue, no random loss), 56 of
  80 `bbr` sessions overflowed the queue from their first second and a far jump in them waited × 2; `cubic-restart`
  none (`design.md` §Open, **measured**; the 240 kB first flight is quinn's, the queue the relay's).
* **A policer.** Drops above the policed rate do not lower the estimate or, after a round, the window: the sender keeps
  sending at the old rate and the policer keeps dropping. *Beside it:* PR 2481's thread, a shaped lab, 5 runs, a 50
  Mbit/s policer: loss 50.6 % for quinn's current BBR, 17.0 % for the PR's BBRv3, 0.23 % for Cubic (**measured** by a
  user of the PR, not a maintainer). Each lost byte is resent: the sent-bytes ratio is ≥ 1 / (1 − loss), ≈ 2 at 50 %.
* **A change of network.** Same IPv4 address (a NAT rebinding, our `port-only-mapped` case): the old maximum and the old
  minimum RTT carry over (§1); moving from Wi-Fi to a slower LTE path keeps the Wi-Fi rate as the estimate for the
  connection's life, and the window 2 × (old rate) × (old min RTT) overfills the new queue (derived). Any other change
  (a new address, IPv6): a new controller, so a new 240 kB first flight and the first-ACK ProbeRtt again.
* **App-limited, our common case.** Between gestures the flag holds the filter and the round count; Startup does not end
  (§1); the window keeps every byte acknowledged while in Startup. The next gesture leaves at the pacer's 1.25 × window /
  srtt, which for a grown window is close to the line rate: the gesture's whole ask lands in the bottleneck queue at once
  (derived; issue 3017 measured "~29 MB" on an app-limited side).

**What the other measurements say against this.** BBR's strength under random loss is real in quinn's code too: loss
does not move it, so on the lab's 1 % iid links quinn's `bbr` filled in 0.11–0.12 of Cubic's time
(`transport-conclusions.md` §1, **measured**, our relay's iid loss, exogenous by construction). That is the same line
of code that keeps a policer dropping: §1's "loss does not move the model" is the gain and the defect at once.

## 4 · The smallest upstream repair on 0.11.19, and what would remain

**Source** for what each PR changes (the diff at its head against its base); **derived** for what remains.

| patch | base | lines (+/−, tests included) | repairs | state on 2026-12-25 |
| --- | --- | --- | --- | --- |
| `c5bb306b` overflow in BBR's bandwidth arithmetic | `0.11.x` | 96 / 16 (2 files) | an overflow | merged on `0.11.x`, unreleased |
| `ae95a333` the RTT for the target window floored at 1 ms | `0.11.x` | 28 / 1 | loopback and LAN windows | merged on `0.11.x`, unreleased |
| PR 3101: no ProbeRtt at the first ACK; the min RTT's age from its own sample "as quiche does" | `0.11.x` | 90 / 10, `bbr/mod.rs` | §1's first-ACK ProbeRtt; the min RTT's expiry | open since 12-08, no review |
| PR 3102: one delivery-rate sample per ACK batch, "as Linux's `tcp_rate.c` does"; Startup compares the window | `0.11.x` | 311 / 85, `bw_estimation.rs`, `mod.rs` | the filter that never forgets; the sample; Startup's comparison | open since 12-08, no review |
| PR 2968: the min RTT over a 10 s window | `main` | 62 / 4 | the lifetime min RTT | open since 10-28; a maintainer pointed to PR 2481 |
| PR 3014: ProbeRtt at the first ACK | `main` | 78 / 9 | as 3101 | closed by its author the same day after a maintainer's "The current BBR implementation is deprecated." |

*Checked here:* 3101 and 3102 each apply alone on `0.11.x`'s tip; applied one after the other they conflict in
`bbr/mod.rs` (textual: both edit the expiry and the window code), so carrying both is a hand merge of about **400 lines
changed** (derived from the two diffs). 2968 is written for `main` and overlaps 3101's purpose; it is not needed with
3101.

*What would remain after 3101 + 3102* (derived from §2.2): the pacer still ignores the controller's rate, so BBR stays
window-limited and its pacing gains do nothing; no loss response beyond a round of conservation, so the policer case of
§3 is unchanged (`bbr-bound` is our answer to it over the trait); no restart from idle; the connection-wide app-limited
flag; the 240 kB initial window (a setter, `BbrConfig::initial_window`, already lets us lower it); BBRv1's probing and
ProbeRTT, not v3's. Making the pacer read `pacing_rate` is not in any PR on 0.11.x; PR 2481 rewrites the pacer for that
(`connection/pacing.rs`, 832 lines changed), on `main` only.

*Who reviews it upstream.* Three code owners are requested on every BBR PR; on the old BBR their stated position is to
move to PR 2481 ("Better to try the new BBR implementation. If it doesn't work well, please add feedback in that PR.",
a maintainer on issue 3017). On 2026-12-25, 3101 and 3102 had no review after 17 days. If carried, we would carry them
alone through `patches/` as we carry three quinn-proto patches today (64 lines together); that would multiply what we
carry by about seven.

<!-- §5 how each project says its BBR may be used: below -->
