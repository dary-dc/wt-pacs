# BBR's bandwidth sample across the packets of one ACK frame

Question, 2026-12-31: quinn's BBR takes an ack rate per acknowledged packet, but quinn hands it every packet of one
ACK frame with the same `now`. Does a sample taken once per frame read the link's rate, take away the window growth
that followed from reading half of it, and cost any link?

**The decision.** Whether `patches/quinn-proto-0.11.19-ack-rate-per-frame.patch` is kept in the server. Kept if a test
shows the published estimate wrong and the patched one right at a steady rate, and the model of the list beside the
controller shows no link's queue, loss or use worse than the published crate's, except where the row says why. Written
2026-12-31 by the session that wrote the patch. Labels: **read** (code, file and line), **theory**, **model**.

## 1 · Sources and theory

* quinn-proto 0.11.19, **read**, `congestion/bbr/bw_estimation.rs` `on_ack`: every call sets `prev_acked_time` to the
  last call's `now` and `prev_total_acked` to the bytes before this packet, then takes
  `ack_rate = bw_from_delta(this packet's bytes, now - prev_acked_time)`; `bw_from_delta` gives `None`, taken as 0,
  for a zero interval. The sample is `min(send_rate, ack_rate)`, kept in a max filter unless application-limited.
* quinn-proto 0.11.19, **read**, `connection/mod.rs`: `on_ack_received` calls `on_packet_acked` for each newly
  acknowledged packet (1503–1528), which calls the controller's `on_ack` with one `now` (1620), then `on_end_acks`
  once (1531).
* **Theory:** with k packets a frame, the frame's first packet reads one packet ÷ the time since the previous frame
  and the other k − 1 read 0, so the estimate is R ÷ k at a steady rate R. The window target in ProbeBw and Drain is
  gain × BDP + `max_ack_height`, and `update_ack_aggregation_bytes` resets its epoch only when acknowledgements fall
  to the estimate; at R ÷ k they never do, so the ack height grows by about R − R ÷ k a second.
* **The patch** (one guard in `on_ack`): `prev_acked_time` and `prev_total_acked` move only when `now` differs from
  the last call's, so the rate spans the bytes the frame acknowledged so far ÷ the time since the previous frame, and
  its last packet carries the frame's whole sample. Frames read at one `now` (one receive batch) count as one, which
  is the rate they arrived at. Nothing else of BBR changes; the send rate is unchanged.
* **Theory, the risk:** a frame that follows another closely after a radio's batching reads a rate above the link's
  for that short interval; the max filter keeps it for its window. `min(send_rate, ·)` bounds it by the sender's own
  rate. Not measured on a real receiver.

## 2 · The test

`ack_frames_of_two_packets_estimate_the_steady_rate`, added by the patch to `bw_estimation.rs` and run by the gate in
the crates.io crate with the patches applied: one packet of 1 200 B sent every 100 µs (12 MB/s), each ACK frame
acknowledging two at one `now`, a round trip of 100 packets. Patched: passes. The published update: estimate
6 000 000 B/s, fails. Mutated (bytes counted from each packet, time from each frame): 6 000 000 B/s, fails.

## 3 · The model, published against patched

`wsim.rs` of the list's controller study with its BBR mode trace (`WSIM_MODES=1`), inside quinn-proto 0.11.19 as
published and with this patch alone; the other patches of `patched/quinn-proto` are not in either arm. Two runs an
arm, interleaved in a seeded order (p u u p). **Fixtures and limits:** the model's links (eight, 5 to 309 Mbit/s, 26
to 150 ms, network queues 64 kB to 9.3 MB), its receiver (an acknowledgement every 2 packets or after 25 ms; variants:
every 10, or released every 20 ms), not Chromium's; MTU 1 200; no jitter, no loss but the queue's; W of 2 MiB,
4 MiB, 10 MB and none; one and two sessions. The model is deterministic: no run differed from its arm's other run. No
time from it is a reader's.

**Cubic's 208 rows are unchanged; all 208 BBR rows and all 208 mode rows move** (model).

* **The estimate** reads the link's rate on every link and receiver: 5, 20, 103 and 309 Mbit/s, where the published
  crate read half of each with an acknowledgement every 2 packets, a tenth with one every 10, and 0.5 Mbit/s when
  frames come every 20 ms (patched there: 20.2 and 103.7, within 1 %).
* **The ack height** falls from megabytes (3 MB at 5 Mbit/s, up to 249 MB at 309) to at most 12 kB, except where frames come every 20 ms: 50 kB at 20 Mbit/s,
  259 kB at 103, about the rate × 20 ms, the batching it is meant to cover.
* **The window in ProbeBw** is 2 × BDP: c725 (103 Mbit/s, 26 ms) 63 MB → 674 kB, with W or without.
* **Busy phases, one session (152 rows):** median mean queue 102 → 42 ms, median loss 46 % → 0, median use 0.983 →
  0.996. BBR rows losing over 1 %: 166 → 40 of 208.
* **Two sessions:** the two now share the link (0.40–0.60 each, from 0.13–0.34 against 0.65–0.87), the queue lower.

**Worse, and why** (`compare.txt`'s 43 flagged rows): the quiet phase's use 0.10 → 0.05 median is the published
crate's standing queue draining into it (its mean queue there 92 ms → 16, loss 21 % → 0), not a loss of service; the
second session's use falls to its half share; far at W 2 MiB while the rate falls to a quarter: mean queue 323 → 366
ms, loss 9.1 → 9.0 %. far with acknowledgements every 10 packets, W 10 MB: loss 48 → 53 %, and the quiet phase's queue
on far (W 4 MiB) and fast rises 10–15 ms.

**What still grows** (model, read from the trace): on far (103 Mbit/s, 150 ms) at W 2 MiB, and every 10 packets at W
up to 10 MB, the sender is held by W in Startup and the window grows to 119–206 MB: Startup's own growth, which the
held-Startup patch (`bbr-held-startup.md`, on `claude/bbr-held-startup`) removes. Run with both patches (exploratory,
one run): those 11 rows' window peak falls to 4–15 MB, no other row moves. The rest of the loss is BBRv1's 2 × BDP
against a queue under a BDP (fast, far), its 10-round max filter when the rate falls to a quarter, and on far a Drain
that quinn's pacer, which ignores BBR's pacing rate, never finishes ([`controllers-in-code.md`](../controllers-in-code.md)
§1): neither patch is about those.

Raw rows, the scripts and the comparison: `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX/` on `claude/work-ledger` (`ab.sh`,
`rows.tsv`, `compare.py`, `compare.txt`, `summary.txt`, `both.sh`, `both_rows.tsv`, `mutants.txt`).

## 4 · Verdict

Keep the patch (model and test, 2026-12-31): quinn's BBR then reads the link's rate in the model, its window in
ProbeBw is twice the path's BDP instead of tens of megabytes, and its loss and queue fall on every busy link. Scope:
the model's receiver and links, not a phone or Chromium's acknowledgement timing; a blind review is owed, and a run on
a real link decides whether `bbr` stays the default ([`../design.md`](../design.md) §Open, T1).
