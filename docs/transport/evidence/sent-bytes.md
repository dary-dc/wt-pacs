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
  [`exact-frames-under-loss.md`](exact-frames-under-loss.md) §11's counted rows, `lab/htj2k-transports/rows/counted/c150-run-*.jsonl`).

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
  median (`lab/sent-bytes/timeouts.json`; pilot rows `lab/sent-bytes/rows/pilot/`, run 51088944865, 72 visits, none
  VOID): `c150` plain 96 905 ms, jump 63 439; `c150-q400` 47 364, 58 571; `c150-kernel` 54 949, 74 033. Nothing else
  changes. The smoke (`rows/smoke/`, one round a form) and the pilot are not counted and no claim rests on them.

## 8 · Fixtures and limits

The transports page's fixture (`dbts_b1`, HTJ2K lossless, 50 frames; frames 0–15 34.3 MB, frame 40 2.1 MB), its
page and downloader, headless Chrome on GitHub's `ubuntu-24.04` runners, a runner's 4 cores shared by the relay, the
server and the browser. One link rate (20 Mbit/s) and one round trip (150 ms) for the cause: a phone's radio, a real
bottleneck's AQM and cross traffic are not modelled. A runner's times are compared only between arms interleaved on
the same runner. The server is the telemetry build, which records per frame and per acknowledgement batch; its
times are the telemetry build's, the same for every quinn arm.

## 9 · Results

Not run yet.
