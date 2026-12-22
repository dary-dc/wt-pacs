# The window from the delivered rate: does it halve quinn's bytes on the wire without slowing the fill?

*Pre-registered 2026-12-22 by the session that builds and runs it. **The protocol; what is measured is in §9 alone.**
Every prediction is **theory** (arithmetic marked **derived**); a number from a run cites its file. This page is pushed
before the first counted row, and every row names the commit that holds it (`page`). An amendment goes in before a
counted row or not at all.*

## 1 · The decision

[`sent-bytes.md`](sent-bytes.md) §9 found the excess ours: quinn's `bbr` sends 2.11 × the frame bytes a reader needs
through the relay at 150 ms and 2.05 through a kernel qdisc, the kernel's `bbr` 1.07; its window settles near twice
what the path holds. `bbr-bound` halves the bytes but makes the whole fill 1.5–1.8 % slower through the kernel link, so
its rule proposed nothing. Decided here: **whether a fix of the cause, not of the loss response, halves the bytes
without slowing anything**, and so whether `bbr-bound` still earns its place in the server.

| outcome | what it leads to |
| --- | --- |
| **D.** WT-delivered passes the rule (below) on every form | proposed to the owner as the default; `bbr-bound` then has no case left and its removal goes ahead |
| **T.** WT-delivered's bytes fall by the rule's 10 % but one of F, G, J is `worse` on some form | the trade, beside `bbr-bound`'s, shown to the owner; nothing proposed |
| **N.** WT-delivered's bytes do not fall by 10 % on `c150` | the window is not where the excess is held: §3's theory refuted; the next candidate is a pacer at a corrected rate (§3) |

**The rule** is [`sent-bytes.md`](sent-bytes.md) §1's: a variant is proposed if its sent-bytes ratio is **≤ 0.90** of WT's
(median of round-paired ratios, both runs) with F, J and G each `tie` or `better` by `aa_rule.py --bar 0.05`, run 1
confirmed by run 2, here on each of five forms. **No default changes here.**

## 2 · The metric

The sent-bytes ratio B (plain) and BJ (jump) as [`sent-bytes.md`](sent-bytes.md) §2 defines them, with its split and its
count check (server's sent bytes = the link's offered bytes within 1 %, else VOID); F, G, J as there. Beside them the
server's CPU per visit and, on a jump, the **frame bytes the server wrote ÷ the frame bytes needed** (the report's
`server_bytes_sent` summed over frames, against 36 400 919 B).

## 3 · Theory

**Is "a pacer patch alone" still set aside for a good reason?** [`../transport-conclusions.md`](../transport-conclusions.md)
§1 *Priced in a browser* gives its reason: "a prototype pacing a controller at its own rate overflowed as much (57.6 %
against 47.8 %, 3 rounds, 1 %). The excess is BBR's own estimate or window." That prototype ran at 80 ms with 1 % random
loss and counted overflowed datagrams over 3 rounds, not this page's bytes at 150 ms on a clean link, so its text alone
does not carry here. [`sent-bytes.md`](sent-bytes.md) §9 gives a stronger reason, measured on these forms: the pacing rate
quinn's BBR computes is a median 59.5 Mbit/s over a `c150` visit's second half, 3 × the 20 Mbit/s link, and 38.9 through
the kernel link. **Derived:** quinn's own pacer at that window runs at 1.25 × 1.27 MB ÷ 0.25 s ≈ 51 Mbit/s, so a pacer at
BBR's rate would brake nothing; its in-flight stays window-limited. **The reason holds**, and more sharply than it was
written: the rate is as inflated as the window, so the arm the brief calls "the pacer following BBR's own rate" is
predicted to equal WT and is **not built**. The cause to remove is upstream of both.

**The cause (sources, read 2026-12-22, quinn-proto 0.11.19 as built here).** quinn's bandwidth sample is one packet's
bytes over the gap between two acknowledgements, bounded by the gap between the last two sends:
`let bandwidth = send_rate.min(ack_rate);` (`congestion/bbr/bw_estimation.rs`), kept as the maximum over ten rounds
(`self.max_filter.update_max(round, bandwidth)`). Two acknowledgements that arrive close together — the receiver's
batching, a queue on the return path — give a sample far over the link's rate, and the maximum keeps it. BBR's window
is then `cwnd_gain` (2.0) × that estimate × min RTT plus the aggregation allowance, or, in recovery, a window that loses
the bytes lost and gains the bytes acknowledged (`mod.rs`, `calculate_cwnd`, `calculate_recovery_window`). Which of
these holds it near 2 P is not separated (sent-bytes §9); a cap does not need to know.

**The fix, `bbr-delivered`** ([`server/src/transport/delivered_window.rs`](../../../server/src/transport/delivered_window.rs)):
quinn's BBR, its window held to 2 × (the best delivery rate of the last ten rounds not app-limited × min RTT), the
delivery rate being a round's bytes acknowledged ÷ the round's duration — BBRv1's own window measured over a flight
instead of per acknowledgement. Over the public `Controller` trait, as `bbr-bound` is; it reads no loss, so it keeps
BBR's indifference to random loss, which is why `bbr` is the default.

**Derived, per form** (C = 20 Mbit/s = 2.5 MB/s; BDP = C × R₀; P = C × (R₀ + Q), what the path holds; a window-limited
sender offers ≈ W ÷ P of what crosses when W > P, sent-bytes §3):

| form | R₀ | Q | BDP | P | W = 2 × BDP | offered ÷ crossed | standing queue W − BDP |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c150`, `c150-kernel` (shallow: Q = 0.67 BDP) | 150 ms | 100 ms | 375 kB | 625 kB | 750 kB | **1.20** | full (250 kB), as WT's |
| `c150-q400` (deep) | 150 ms | 400 ms | 375 kB | 1 375 kB | 750 kB | **1.00** | 375 kB = 150 ms, against WT's full 400 ms |
| `c40` | 40 ms | 100 ms | 100 kB | 350 kB | 200 kB | **1.00** | 100 kB = 40 ms |
| `r1-150` (1 % random loss each way) | 150 ms | 100 ms | 375 kB | 625 kB | ≈ 750 kB | **≈ 1.21** (1.20 + the 1 %) | full |

W ≥ BDP on every form, so the link never idles for want of window: the fill should not slow. On a queue shallower than a
BDP, BBRv1's 2 × BDP still overflows by up to 2 × as Q → 0 (derived); only a sender paced at the corrected rate (the
kernel's way, 1.03–1.07 measured) removes that, which needs a patch of quinn's pacer: the next step if the owner wants
the last 15 %, not this page's. A round's rate can exceed C only by the acknowledgements bunched at its two ends, a few
packets in a round of hundreds (derived: under 2 % at `c150`).

`bbr-bound` under random loss (theory): its cap engages when a round loses over 2 %; at `r1-150` the random 1 % plus
its own overflow can cross that, so its F may fall behind WT's there, as [`../transport-conclusions.md`](../transport-conclusions.md)
§1 *The bound, measured* found above 2 % loss. `bbr-delivered` has no such term.

**The jump's duplicate frames.** sent-bytes §9 measured the server writing 45.0–47.1 MB of frames on a jump where the
reader needed 36.4 MB (1.24–1.29): the frames in the fill at the ask are written again after the reader re-asks them.
[`a-jump-during-a-fill.md`](a-jump-during-a-fill.md)'s change, merged here, stops those frames on the client at the
jump. Theory: what the server wrote of each stopped frame before the stop reached it is still written twice, so the
ratio falls but not to 1; a smaller window (WT-delivered, WT-bound) leaves less of each written ahead.

## 4 · Arms and forms

One server binary for every arm, built as sent-bytes §4's (`lab-get,telemetry,lab-levers`); the client is this branch's,
with the stop of frames at a jump.

| arm | server | what it isolates |
| --- | --- | --- |
| **WT** | the product's defaults (`bbr`) | the reference |
| **WT′** | the same, a second copy | the A/A arm `aa_rule.py` judges by |
| **WT-bound** | `--congestion bbr-bound` | the loss bound, the candidate sent-bytes measured |
| **WT-delivered** | `--congestion bbr-delivered` | the window from the delivered rate (§3) |
| **WS** | `--websocket`, the kernel's `bbr` | the kernel's sender on the same link |

**Forms**, one job per form and run: `c150`, `c150-q400`, `c150-kernel` (sent-bytes §4, §5), `c40` (the 40 ms overflow,
sent-bytes §9's correction) and `r1-150` (1 % random loss each way at 150 ms, the transports page's). Kinds plain and
jump. Ten rounds a run, two runs, arms in a Williams order (`lab/order.mjs`); seeds from the rig's `seedOf`.

## 5 · Predictions (theory), and what refutes each

* **P1.** WT-delivered's B at `c150` and `c150-kernel` is 1.15–1.32 (1.20 × the 1.04–1.06 of headers, ± a tenth), ≤ 0.65 of
  WT's. Refuted outside that range.
* **P2.** At `c150-q400` and `c40` WT-delivered's B ≤ 1.08, and none of its 20 plain visits on `c40` offers more than
  1.10 × what crosses. Refuted by either.
* **P3.** WT-delivered's F is `tie` or `better` against WT on every form. Refuted by one `worse`.
* **P4.** WT-delivered's G and J are `tie` or `better` on every form; `better` J at `c150-q400` (150 ms of standing queue
  against WT's 400). Refuted by a `worse`.
* **P5.** WT-delivered's window over a `c150` visit's second half (the controller trace) is 600–900 kB, against WT's
  ≈ 1.27 MB. Refuted outside.
* **P6.** At `r1-150` WT-delivered's B ≤ 0.70 of WT's and its F `tie`.
* **P7.** WT-delivered's server CPU per plain visit at `c150` ≤ 0.6 of WT's.
* **P8.** On a jump, frame bytes written ÷ needed is under 1.24 for WT on every form (the stop is in) and over 1.00.
  Refuted by ≥ 1.24, or by exactly 1.00 (then nothing is left to fix).
* **P9.** WS's B 1.03–1.08 on every form but `r1-150`, as sent-bytes measured.

## 6 · Checks and VOID

As sent-bytes §6 and the rig's: a visit whose counts disagree by over 1 %, whose frames are not exact, or whose server
banner names another controller than its arm's is VOID and reported; a visit past its form's timeout is TIMEOUT and
counted as its timeout. Timeouts: 3 × the slowest arm's pilot median per form and kind, from this page's pilot
(`lab/sent-bytes/fix-timeouts.json`), amended in before the counted run.

*Amended 2026-12-22, before any counted row:* the pilot (run 51123895812 at `e3a24094d`, 2 rounds per form, 100
visits, none VOID; rows `lab/sent-bytes/fix-rows/pilot/`) set the timeouts in ms, plain / jump: `c150` 47 405 / 60 948,
`c150-kernel` 46 799 / 62 024, `c150-q400` 47 414 / 58 475, `c40` 44 096 / 59 558, `r1-150` 49 126 / 64 067. Nothing
else is changed; the pilot's numbers are not results.

## 7 · The run

`.github/workflows/sent-bytes-fix.yml`, `lab/sent-bytes/fix-plan.json` set to `counted` with this page's commit; rows
to `lab/sent-bytes/fix-rows/counted/`, judged by `lab/htj2k-transports/summary.py` and `aa_rule.py --confirm --bar 0.05`,
medians by `lab/sent-bytes/analyse.py`. Nothing else is run.

## 8 · Fixtures and limits

GitHub `ubuntu-24.04` runners (4 vCPU), headless Chrome, the `dbts_b1` HTJ2K series (frames 0–15, 34.3 MB; 40 on a
jump); 20 Mbit/s each way; the relay's tail-drop queue (100 or 400 ms) or a kernel `tbf`; one reader, one connection.
Not a phone, not a cellular link, not a shared bottleneck: a neighbour's share is not measured. BBRv1 as quinn ports it;
the TypeScript client only. Times are compared only between arms interleaved on the same runner.

## 9 · Results

*Empty until the counted run.*
