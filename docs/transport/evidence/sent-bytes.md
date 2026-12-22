# The bytes the server sends for the frames a reader needs, and why quinn's sender offers twice them at 150 ms

*Pre-registered 2026-12-22 by the session that builds and runs it. **The protocol; what is measured is in §9 alone.**
Every prediction is **theory** (arithmetic marked **derived**); a number from a run cites its file. This page is pushed
before the first counted row, and every row names the commit that holds it (`page`). An amendment goes in before a
counted row or not at all.*

## 1 · The decision

The owner, 2026-12-22: a metric for how efficient the server-to-client transport is — the bytes the server sends, to be
brought down while the time stays or improves. Two things are decided here:

* **(a) The metric's definition** (§2), in [`../../glossary.md`](../../glossary.md) once.
* **(b) Whose the excess is at 150 ms, and its fix.** Through the relay at `c150` (no loss set), quinn's sender offers
  about 2.0 packets for each one that crosses (WT 2.02, WT′ 1.99, H3 2.08), the kernel's `bbr` 1.03; at `c40` every
  arm 1.00 (*measured*: medians of (sent + lost + overflowed) ÷ sent at the relay over the 20 plain visits per arm of
  [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11's counted rows, `lab/htj2k-transports/rows/counted/c150-run-*.jsonl` at `3f1c108eb`).

| outcome | what it leads to |
| --- | --- |
| **R.** Through a kernel qdisc of the same rate, delay and queue, WT's ratio is under 1.10 while the relay's is near 2 | the excess is the relay's: an artefact of the rig, recorded in `docs/rig-limits.md`; the transport page's overflow caveat narrows to the rig |
| **S.** WT's ratio is above 1.5 through both links | the excess is our sender's; its cause is the arm (§4) that removes it, and a fix is proposed only by the rule below |
| **N.** Neither (the links disagree but not as R says, or the kernel link cannot be built on the runners) | not decided; the cells are named |

**The rule for a fix (the brief's):** a variant is proposed if it brings the sent-bytes ratio down by **10 % or more**
against WT (median of round-paired ratios ≤ 0.90 in both runs) with F, J and G each `tie` or `better` by
`aa_rule.py --bar 0.05`, run 1 confirmed by run 2. A variant that is not a deployable default (the fixed send window,
§4) is a test of the cause, never proposed. **No default changes here**; a proposal goes to the owner.

## 2 · The metric

**Sent-bytes ratio**: the bytes the server puts on the wire toward one reader during a visit, IP headers included,
÷ the bytes of the frames that reader needed (each frame's envelope, `docs/WIRE.md` §The envelope). Split three ways:

* **headers**: IP, UDP and QUIC packet headers, the AEAD tag and frame headers (TCP's: IP and TCP headers, TLS records'
  overhead, WebSocket frame headers);
* **resent**: bytes sent again after a loss (quinn's `lost_bytes`; the kernel's `bytes_retrans`);
* **unshown**: frame bytes sent that the reader did not need (a fill frame past the ask, a frame cut short by an
  abort).

Beside it, the server's **CPU time per visit**, because fewer bytes is not always less work: quinn encrypts and
sends every packet it offers, crossed or dropped.

**Floor (theory, derived).** No loss, nothing unshown: headers only. A 1 500-byte IP packet carries at most
1 448 B of TCP payload with timestamps (52 B of IP and TCP header), a ratio of 1.036 before TLS's 22 B a 16 KB record
(+0.1 %); QUIC with a 1 452-byte UDP payload (quinn's ceiling under a 1 500 MTU) spends 28 B on IP and UDP, 1 + the
connection ID + 1–4 B on the short header, 16 B on the tag and about 4–12 B on the STREAM frame's header, so about
1.04–1.05. The floor is **about 1.04 for every arm**; the measured header share is computed per arm from the server's
packets (§5).

Where each number comes from, per visit:

| | quinn arms (WT, H3) | kernel arms (WS) | the relay (every arm) |
| --- | --- | --- | --- |
| sent | `udp_tx.bytes` + 28 B × `udp_tx.datagrams` (the telemetry build's closing path row: `sent_bytes`, `sent_packets`) | `ss -tin`'s `bytes_sent` + 52 B × `data_segs_out` | IP bytes offered server → client: sent + lost + overflowed |
| resent | `lost_bytes` (path row) | `bytes_retrans` | — |
| needed | the envelopes of the frames owed: plain 0–15, 34 277 479 B; jump 0–15 and 40, 36 400 919 B (`series.index.json`) | the same | — |
| unshown | the envelopes of delivered frames not owed, from the page's `lastByte` | the same | — |

**The check that the counts agree:** on every WT visit, the server's sent bytes equal the relay's offered IP bytes
toward the client within 1 % (both count the same packets; the TUN's own drops, `unread`, are added to the relay's
side). A visit outside it is VOID (§6).

**In the product's telemetry build** the numerator is already there: each session's closing path row
(`WTPACS_PATH_TELEMETRY`) carries `sent_bytes` (= `udp_tx.bytes`, tested by
`a_session_shorter_than_the_interval_leaves_its_totals`), `sent_packets` and `lost_bytes`, and the report
(`WTPACS_TELEMETRY`) each frame's bytes written. What a server cannot know is what the reader needed: that is the
client's, so the ratio is computed where both meet (here, the rig's row).

## 3 · Theory: why quinn's sender may offer twice what crosses, and the kernel's not

Sources, read 2026-12-22: quinn-proto 0.11.19 as built here (`patches/` touch neither file): `connection/pacing.rs`
(sha256 `0154f8f8…`), `congestion/bbr/mod.rs` (`60cf8196…`); Linux v6.8 `net/ipv4/tcp_bbr.c` (`31a75205…`;
each row carries the runner's own kernel version).

* quinn's pacer sends at 1.25 × window ÷ smoothed RTT: `let new_tokens = window as f64 * 1.25 * elapsed_rtts;`
  (`pacing.rs`), with `self.path.congestion.window()` passed in (`connection/mod.rs`). BBR's own pacing rate is
  computed and not read by it. In ProbeBW quinn's window is `cwnd_gain` × BDP plus the ACK-aggregation allowance:
  `const K_DERIVED_HIGH_CWNDGAIN: f32 = 2.0;` and `target_window += self.ack_aggregation.max_ack_height.get();`
  (`bbr/mod.rs`). Already on file as *On quinn's pacer any BBR is window-limited*
  ([`../transport-conclusions.md`](../transport-conclusions.md) §1, *quinn's BBR against BBRv3*).
* The kernel paces at BBR's rate: `bbr_set_pacing_rate(sk, bw, gain)` writes `sk->sk_pacing_rate` from the bandwidth
  estimate and `bbr_pacing_gain[]` (1.25, 0.75, then 1 for six phases); its `bbr_cwnd_gain = BBR_UNIT * 2` is a cap
  the rate rarely reaches.

**Derived.** A window-limited sender whose window W exceeds what the path holds, P = C × (R₀ + Q) (rate C, base round
trip R₀, queue Q), keeps W − P bytes that will be dropped in flight; each is declared lost about one round trip after
it is sent, so the drop rate is (W − P) ÷ (R₀ + Q) and **offered ÷ crossed ≈ W ÷ P**. Here C = 20 Mbit/s, R₀ = 150 ms,
Q = 100 ms: BDP = 375 000 B, P = 625 000 B. A ratio of 2.0 needs W ≈ 1.25 MB ≈ 3.3 × BDP, so 2 × BDP alone (ratio
1.2) does not explain it: either the BDP estimate (bandwidth × min RTT) or the aggregation allowance is inflated. At
`c40` P = 350 000 B against 2 × BDP = 200 000 B: no overflow, as measured. The kernel's rate ≈ C in cruise keeps its
in-flight near BDP + the probe's 0.25 × BDP < P: 1.03 (measured), Startup's overshoot the most of it.

Startup cannot carry it (derived): quinn ignores loss in Startup and leaves it after three rounds without 25 % growth,
so its excess is bounded by about (2.885 − 1) × P ≈ 1.2 MB once, against about 34 MB overflowed per visit at
ratio 2.0.

## 4 · Arms and links

One server binary for every arm: `series-server` built with `lab-get,telemetry,lab-levers`, its telemetry rows and
controller traces written per visit. The relay's link is the transports page's `c150` (20 Mbit/s each way, 75 ms each
way, no loss set), with its tail-drop queue as the form says.

| arm | server | what it isolates |
| --- | --- | --- |
| **WT** | the product's defaults (`bbr`, quinn's pacer, segmentation offload on) | the reference |
| **WT′** | the same, a second copy | the A/A arm `aa_rule.py` judges by |
| **WT-window** | `--send-window-bytes 625000` (= P at 100 ms) | the window: in-flight capped at what the path holds. Not deployable (the server does not know P): a test of the cause |
| **WT-bound** | `--congestion bbr-bound` (BBRv3's loss bound over quinn's BBR, `server/src/transport/loss_bound.rs`) | a deployable fix for a window the path cannot hold |
| **WT-burst** | `--segmentation-offload false` | the bursts: one packet per `sendmsg` instead of up to 24 back to back. quinn's pacer gain itself has no setting without a patch of quinn-proto; this is the pacing variant the build has |
| **WS** | `--websocket`, kernel `bbr`, `tcp_notsent_lowat` 16 384 (as the transports page) | the kernel's sender on the same link |

**Forms** (one job each, per run): `c150` (the relay, queue 100 ms), `c150-q400` (the relay, queue 400 ms: P = 1.375 MB),
and `c150-kernel` (a kernel qdisc instead of the relay, §5). Kinds: plain (frames 0–15) and jump (frame 40 asked when
frame 4 lands), as the transports page; metrics F, G, J from its §6.

## 5 · The kernel link

`c150-kernel`: three network namespaces in the driver's user namespace — the client's (the browser), a router's, the
server's — joined by two veth pairs. The router's egress toward the client: `netem delay 75ms` with a `tbf` child at
`rate 20mbit`, `limit` 250 000 B (100 ms), `burst` 3 028 B; toward the server the same delay and rate. Neither
endpoint's own qdisc shapes, so no sender sees local back-pressure (TCP small queues, `ENOBUFS`). Its counts are the
router's qdisc statistics toward the client (`tc -s qdisc`: bytes and packets sent, dropped, overlimits), taken before
and after each visit. If the runner refuses a qdisc or a namespace, the form is not run and §9 says what was refused.

## 6 · Predictions (theory), and what refutes each

| | prediction | refuted by |
| --- | --- | --- |
| P1 | WT and WT′ at `c150`: ratio 1.8–2.2, as the transports page measured | a median outside it |
| P2 | WT's window in ProbeBW (controller trace, median over the visit's lossy second half) ≈ ratio × P, within 20 % | outside 20 % |
| P3 | WT at `c150`: under 10 % of its resent bytes are sent in Startup | 10 % or more |
| P4 | WT at `c150-q400`: ratio under 1.2 (P = 1.375 MB > the window P2 reads at 100 ms) | 1.2 or over |
| P5 | WT-window at `c150`: ratio under 1.10 and F `tie` | either missed |
| P6 | WT-burst at `c150`: ratio within ×0.9–1.1 of WT's | outside it |
| P7 | WT-bound at `c150`: ratio under 1.20; F, J, G `tie` | either missed |
| P8 | `c150-kernel`: WT's ratio within ×0.9–1.1 of its ratio through the relay (outcome S) | outside it |
| P9 | WS: ratio under 1.10 on every form | any form at 1.10 or over |
| P10 | server CPU per visit ∝ packets offered: WT's CPU ÷ WT-bound's ≈ their packets' ratio, within 25 % | outside 25 % |

## 7 · The rule, fixed before any row

* **Order.** Per form a job on one runner; the six arms in a Williams order (`lab/order.mjs`) per round, plain then
  jump, 10 s idle; a fresh relay (or qdisc), server and browser per visit. **Pilot**: 2 rounds per form, which only
  sets each form's visit timeout (3 × the slowest arm's median), amended here before the counted rows. **Counted**:
  10 rounds per form in each of two runs (two runners per form).
* **Verdicts.** Per form and metric, `aa_rule.py --bar 0.05` with WT the reference and WT′ the A/A arm, run 1
  confirmed by run 2. Metrics: F, G (plain), J (jump) as the transports page; **B**, the sent-bytes ratio, on plain
  visits and **BJ** on jump visits.
* **VOID** (a machine fault only): the transports page's checks 1–3 and 5 (controller read back, the relay's drop log,
  the protocol, every frame exact), a core over 95 % busy, the relay's guard; and here the count check (§2). A VOID
  visit is not rerun; a form over 25 % VOID is read strict and round-paired, as the transports page.
* **Saturation.** The busiest core per visit and the server process's CPU time are in every row; a form whose server
  core exceeds 0.95 over a visit claims nothing about time.
* Raw rows are committed under `lab/sent-bytes/rows/` as they land.
* **Amended 2026-12-22, after the pilot and before any counted row:** the visit timeouts, 3 × the slowest arm's pilot
  median (`lab/sent-bytes/timeouts.json`; pilot rows `lab/sent-bytes/rows/pilot/` at `ff95d10b7`, run 51088944865, 72 visits, none
  VOID): `c150` plain 96 905 ms, jump 63 439; `c150-q400` 47 364, 58 571; `c150-kernel` 54 949, 74 033. Nothing else
  changes. The smoke (`rows/smoke/`, one round a form) and the pilot are not counted and no claim rests on them.

## 8 · Fixtures and limits

The transports page's fixture (`dbts_b1`, HTJ2K lossless, 50 frames; frames 0–15 34.3 MB, frame 40 2.1 MB), its
page and downloader, headless Chrome on GitHub's `ubuntu-24.04` runners, a runner's 4 cores shared by the relay, the
server and the browser. One link rate (20 Mbit/s) and one round trip (150 ms) for the cause: a phone's radio, a real
bottleneck's AQM and cross traffic are not modelled. A runner's times are compared only between arms interleaved on
the same runner. The server is the telemetry build, which records per frame and per acknowledgement batch; its
times are the telemetry build's, the same for every quinn arm.

## 9 · Results, 2026-12-22 (measured)

**Run.** Run 51092858650 on `ubuntu-24.04` runners (kernel 7.0), at `4ca20cf5b`, every row naming the protocol's commit
`81fd58b36` (this page with the pilot's timeouts, pushed before the run was started). Six jobs (three forms × two
runs), 10 rounds each, six arms × plain and jump: **720 visits, none VOID, none TIMEOUT, every frame exact.** Rows:
`lab/sent-bytes/rows/counted/` at `ff95d10b7` (they name the runner's checkout path, which the release's personal-path check refuses); verdicts `summary.md` there (`lab/htj2k-transports/summary.py`, `aa_rule.py --bar
0.05`, run 1 confirmed by run 2); per-arm medians `medians.md` (`lab/sent-bytes/analyse.py`). **The count check held on
every visit**: the server's sent bytes equal the link's offered bytes to 0.0 % (median and every visit within 1 %).
Saturation: the busiest core over a visit, median 0.06–0.12 per form, at most 0.16; over any second at most 0.50. No
form is near a limit.

**The ratio and its split**, medians of 20 visits (B plain, BJ jump; resent, unshown and headers as shares of the bytes
needed; offered ÷ crossed at the link toward the client):

| form | arm | B | resent | unshown | headers | offered ÷ crossed | BJ | F s | G s | J s | server CPU ms (plain) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c150` | WT | 2.11 | 1.05 | 0 | 0.059 | 2.03 | 2.70 | 15.07 | 1.58 | 3.18 | 705 |
| | WT′ | 2.16 | 1.10 | 0 | 0.060 | 2.08 | 2.70 | 15.07 | 1.56 | 3.34 | 720 |
| | WT-window | 1.49 | 0.45 | 0 | 0.046 | 1.44 | 1.61 | 31.54 | 2.59 | 3.08 | 325 |
| | WT-burst | 2.13 | 1.07 | 0 | 0.059 | 2.05 | 2.73 | 14.78 | 2.18 | 3.02 | 750 |
| | WT-bound | 1.13 | 0.09 | 0 | 0.039 | 1.09 | 1.44 | 14.94 | 1.21 | 2.17 | 290 |
| | WS | 1.07 | 0.03 | 0 | 0.039 | 1.03 | 1.06 | 15.79 | 1.35 | 1.77 | 100 |
| `c150-kernel` | WT | 2.05 | 1.00 | 0 | 0.058 | 1.98 | 2.66 | 15.25 | 1.58 | 2.66 | 1 025 |
| | WT-window | 1.27 | 0.23 | 0 | 0.042 | 1.22 | 1.35 | 26.56 | 2.51 | 3.00 | 310 |
| | WT-burst | 2.22 | 1.16 | 0 | 0.061 | 2.14 | 2.73 | 15.01 | 2.67 | 2.79 | 1 185 |
| | WT-bound | 1.12 | 0.08 | 0 | 0.039 | 1.08 | 1.43 | 15.53 | 1.24 | 2.01 | 300 |
| | WS | 1.07 | 0.03 | 0 | 0.039 | 1.03 | 1.06 | 15.61 | 0.91 | 1.79 | 180 |
| `c150-q400` | WT | 1.63 | 0.56 | 0 | 0.049 | 1.55 | 2.20 | 14.97 | 2.55 | 3.39 | 545 |
| | WT-window | 1.04 | 0 | 0 | 0.038 | 1.00 | 1.10 | 15.59 | 1.04 | 1.77 | 255 |
| | WT-burst | 1.91 | 0.84 | 0 | 0.055 | 1.83 | 2.45 | 14.77 | 2.56 | 4.43 | 645 |
| | WT-bound | 1.06 | 0.02 | 0 | 0.038 | 1.02 | 1.38 | 15.00 | 1.52 | 2.19 | 285 |
| | WS | 1.04 | 0 | 0 | 0.038 | 1.00 | 1.04 | 15.79 | 1.34 | 1.78 | 90 |

The fill's floor at 20 Mbit/s is 13.7 s (derived: 34.3 MB of frames). **The floor of B is met**: 1.038 where nothing is
lost (WS and WT-window at `c150-q400`), the headers' share §2 derived.

**Verdicts against WT** (round-paired median ratio, run 1 / run 2, and `aa_rule.py`'s word):

| form | arm | B | BJ | F | G | J |
| --- | --- | --- | --- | --- | --- | --- |
| `c150` | WT-bound | 0.53 / 0.53 better | 0.53 / 0.53 better | 0.992 / 0.993 better | 0.72 / 0.86 better | 0.70 / 0.66 better |
| | WT-burst | 1.02 / 1.00 tie | 1.00 / 1.03 not conclusive | 0.981 / 0.981 better | 1.48 / 1.44 not conclusive | 0.99 / 0.95 not conclusive |
| | WT-window | 0.71 / 0.68 better | 0.58 / 0.60 better | 2.08 / 2.11 worse | 1.46 / 1.56 worse | 1.04 / 0.86 not conclusive |
| | WS | 0.51 / 0.50 better | 0.39 / 0.40 better | 1.049 / 1.048 worse | 0.78 / 0.93 better | 0.57 / 0.53 better |
| `c150-kernel` | WT-bound | 0.55 / 0.54 better | 0.54 / 0.54 better | **1.018 / 1.015 worse** | 0.81 / 0.78 better | 0.80 / 0.76 better |
| | WT-burst | 1.07 / 1.12 worse | 1.02 / 1.06 not conclusive | 0.983 / 0.986 better | 1.58 / 1.85 worse | 1.12 / 1.02 not conclusive |
| | WT-window | 0.65 / 0.60 better | 0.58 / 0.48 better | 1.83 / 1.70 worse | 1.57 / 1.55 worse | 1.22 / 1.06 not conclusive |
| | WS | 0.53 / 0.52 better | 0.40 / 0.40 better | 1.038 / 1.025 worse | 0.65 / 0.58 better | 0.71 / 0.65 better |
| `c150-q400` | WT-bound | 0.75 / 0.68 not conclusive | 1.00 / 0.58 better | 1.004 / 1.001 tie | 0.93 / 0.52 not conclusive | 0.81 / 0.65 better |
| | WT-burst | 1.15 / 1.07 not conclusive | 1.59 / 1.03 not conclusive | 0.986 / 0.990 better | 1.24 / 1.00 not conclusive | 1.48 / 1.27 not conclusive |
| | WT-window | 0.70 / 0.63 not conclusive | 0.81 / 0.46 better | 1.044 / 1.034 worse | 0.45 / 0.39 better | 0.70 / 0.49 better |
| | WS | 0.70 / 0.63 not conclusive | 0.76 / 0.43 better | 1.056 / 1.055 worse | 0.58 / 0.51 not conclusive | 0.71 / 0.49 better |

At `c150-q400` WT's own spread is wide (WT′ ÷ WT on B 1.28 / 1.00): its overflow comes and goes between visits, so B
there is `not conclusive` for every arm.

**Each prediction (§6):**

* P1 **held**: WT 2.11, WT′ 2.16 (offered ÷ crossed 2.03, 2.08), as the transports page's 2.02.
* P2 **held**: WT's window over the second half 2.03 × P at `c150` (1.27 MB), offered ÷ crossed 2.03; at
  `c150-q400` 1.64 × P against 1.55; through the kernel link 2.00 × P against 1.98. **Offered ÷ crossed ≈ window ÷
  what the path holds**, as §3 derived.
* P3 **held**: 1.8 % (median) of WT's lost bytes at `c150` were sent in Startup; the rest in Drain and ProbeBW.
* P4 **refuted**: at `c150-q400` WT's B is 1.63, not under 1.2. Its window grew with the queue (2.25 MB, 6 × BDP),
  so the excess is not a fixed 2 × BDP that a deep enough queue absorbs.
* P5 **refuted**: WT-window at `c150` is 1.49 and its fill takes twice as long (F ×2.08). A send window caps the data
  written and not yet acknowledged in order (`send_window_retains_selectively_acked_data`, quinn-proto 0.11.19), not
  the bytes in flight: after a loss everything behind the hole stays counted until the hole is repaired. *Theory, not
  measured here*: the window then opens all at once with quinn's pacer no brake (the controller's window grew to
  40 × P), so it leaves as one burst into the 250 kB queue.
* P6 **held**: WT-burst's B 1.02 / 1.00 of WT's at `c150` (`tie`); through the kernel link 1.07 / 1.12, `worse`,
  inside the predicted ×0.9–1.1 on run 1 only. Its fill is 1–2 % faster on every form (`better`).
* P7 **refuted, favourably**: WT-bound's B 1.13 at `c150` is under 1.20, but F, G and J are `better`, not `tie` as
  predicted.
  Through the kernel link its F is **1.5–1.8 % slower** (`worse`).
* P8 **held, outcome S**: through the kernel qdisc WT's B is 2.05 against the relay's 2.11 (×0.97); the overflow is
  our sender's, not the relay's.
* P9 **held**: WS 1.07, 1.07, 1.04.
* P10 **refuted**: WT's server CPU is 2.4 × WT-bound's at `c150` and 3.4 × through the kernel link, against 1.9 × and
  1.8 × the packets: the CPU falls faster than the packets (theory, not measured: the retransmission bookkeeping and the
  acknowledgement processing of a lossy flight cost beyond the packet's own crypto).

**Why the window settles near twice what the path holds (theory, from the sources, not measured apart).** quinn's
bandwidth estimate is the maximum over ten rounds of per-acknowledgement samples, each the smaller of the last two
sends' rate and the last two acknowledgements' rate (`bw_estimation.rs`, sha256 `02eed27e…`:
`let bandwidth = send_rate.min(ack_rate);` then `self.max_filter.update_max(round, bandwidth)`), not a delivery rate over
a flight; and after the first loss quinn stays in recovery while losses continue, its recovery window losing the bytes
lost and gaining the bytes acknowledged (`self.recovery_window -= bytes_lost;` … `self.recovery_window += bytes_acked;`,
floored at `in_flight + bytes_acked`). The traces show the BBR pacing rate it computes at a median, over the second half, of 59.5 Mbit/s at `c150` (3 × the
link), 38.9 through the kernel link and 20.4 at `c150-q400`, and the min RTT right (151 ms). Which of the two holds the window at about 2 P is not
separated here.

**The jump's duplicate frames (measured).** On a jump WT's server writes 45.0–47.1 MB of frames (median per form)
where the reader needed 36.4 MB (unshown 0.24–0.29 of needed, for WT, WT′, WT-burst and WT-bound on every form; 38.5 MB
for WT-window, whose capped window leaves less of the fill written at the ask): the frames in the fill at the ask are written again after the
reader re-asks them, as [`../../client/evidence/ask-during-a-fill.md`](../../client/evidence/ask-during-a-fill.md)
found for its scroll ("T's re-asks resend frames"). WS's server writes exactly the frames needed (unshown 0). This
costs bytes on any link, also where nothing overflows.

**Corrected 2026-12-22, after the run's review** (§1–§8 stay as pre-registered; no new run):

* **40 ms.** §1's "at `c40` every arm 1.00", §3's "At `c40` … no overflow, as measured" and the scope's "where the
  transports page saw 1.00" read a median. *Measured*, from the transports page's clean `c40` rows
  (`lab/htj2k-transports/rows/counted/c40-run-*.jsonl` at `3f1c108eb`, 20 plain visits an arm, offered ÷ crossed at the relay toward
  the client): WT 6 visits of 20 over 1.001, the largest 2.00; WT′ 5 of 20, 2.09; H3 4 of 20, 2.06; WS and H2 0 of
  20. So about a quarter to a third of quinn's visits at 40 ms send about twice what crosses, as
  [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11 reads for its 40 ms forms (15–60 % of visits). §3's
  theory (2 × BDP under what the path holds) does not explain those visits; why they overflow is not measured here.
* **§2's kernel count** is `bytes_sent` + 52 B × `segs_out` (the code, `checks.mjs` `sentBytes`), not `data_segs_out`:
  `segs_out` includes the server's pure acknowledgements and is what agrees with the link to 0.004 %.
* **Headers** in the table above is the remainder (sent − needed − unshown − resent), so on a lossy arm it carries the
  28 B IP and UDP headers of every lost packet: WT at `c150`, one visit, 24 861 × 28 B = 0.70 MB, 0.020 of needed,
  most of WT's 0.059 against WT-bound's 0.039.
* The table's `c150-kernel` WT-bound resent is 0.08 (median 0.0846), printed 0.09 before.

**Verdict.**

* **(a)** The metric is defined (§2) and in the glossary; its numerator is the telemetry build's path row, its count
  agrees with the link's to 0.0 %.
* **(b) Outcome S: the excess is our sender's.** quinn's `bbr` holds about twice the window the path holds at a 150 ms
  round trip, through a userspace relay and through a kernel qdisc alike; the kernel's `bbr` does not (1.03).
* **The rule for a fix:** `bbr-bound` meets it on `c150` through the relay (B ×0.53, F, G, J `better`, both runs). It
  does not meet it through the kernel link, where F is `worse` by 1.5–1.8 % while B is ×0.54 and G and J `better`; nor
  at `c150-q400`, where B is `not conclusive`. **So nothing is proposed as a default by the rule as written; `bbr-bound`
  is the candidate, for the owner (below).** No default changed.
* **Scope**: one rate (20 Mbit/s), one round trip (150 ms), no random loss, tail-drop queues of 100 and 400 ms, the
  `dbts_b1` HTJ2K series, headless Chrome on runners. Not a phone, not a radio link, not cross traffic, not 40 ms (a
  quarter to a third of QUIC visits overflow there: the correction above).

**For the owner, in plain words.** We now have one number for how wasteful the server is on the wire: bytes it sends ÷
bytes the reader needed, with 1.04 as the floor (packet headers). On a 150 ms round trip our server's congestion
control sends about twice what reaches the reader's browser — half its packets are thrown away at the bottleneck — and it does so
through two different link models, so it is the server, not the test rig; at a 40 ms round trip about a quarter to
a third of its visits do the same; the ordinary kernel sender on the same link
wastes 3–7 %. The server already ships an alternative controller setting (`bbr-bound`) that cuts the bytes sent by
almost half (2.1 → 1.13) and the server's CPU per visit by more than half, and on the test relay it was also faster
on every time we measure. On the kernel link it made the whole fill 1.5–1.8 % slower (about a quarter of a second in
15) while making the wait for a jumped-to frame 20–25 % shorter. The rule you set says a change must not be slower on any
of the times, so it is not proposed as the default; whether a quarter of a second on the full fill is worth half the
bytes and CPU and a faster jump is your call. Separately, a jump during a fill makes our server send about five frames
twice (29 % more bytes) because the client re-asks them; the WebSocket path does not.
