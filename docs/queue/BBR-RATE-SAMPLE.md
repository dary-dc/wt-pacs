state: started
started: 2026-12-11 19:03 UTC
heartbeat: 2026-12-11 19:53 UTC
by: vXXVyXph
outputs: claude/bbr-rate-sample (from claude/bbr-cost a22d0bf4a, with claude/bbr-filter-fix and claude/bbr-cubic-random merged --no-ff for the rig and the arms): the carried patch at 619f48cb7; the run, verdict and bbr-cost.md §9 to come
## Resume
2026-12-11 19:53 UTC: run done (300 visits, 0 errors, 10 void), pushed with its verdict (`lab/bbr-filter/verdict-rate-1211.txt`), banners and the early estimate; bbr-cost.md §9 and the transport line at claude/bbr-rate-sample 436801597. `scripts/gate.sh --quick` running on it. Next: the gate's outcome, the Result, state done, DONE.log.
2026-12-11 19:14 UTC: server tests pass (179, `cargo test -p series-server --features lab-levers,telemetry,lab-classify`); smoke (4 visits, DEEP18 J1, AB AR R C, not counted): banners `congestion=bbr`, `congestion=bbr,bbr_delivery_rate`, `congestion=cubic-restart`, `congestion=cubic-classify`; AR's taken peak 1.03x the link, AB's estimate 2.0x. Counted run started (the command below), rows to `lab/bbr-filter/rows-rate-1211.jsonl` on claude/bbr-rate-sample, pushed as they land. A resume rebuilds the rig and continues with FIRST=<the next round>.
2026-12-11 19:11 UTC: pushed to claude/bbr-rate-sample 3a6fd313e: `lab/bbr-filter/mutants-rate.txt` (D1-D8 killed), `verdict.py --rate` (the rule above; its tests, V1-V4 killed). The rig server rebuilding at 3a6fd313e in /home/user/rs/srv (stash, checkout, stash pop of log.patch; `CARGO_TARGET_DIR=/home/user/rs/tgt cargo build --release -p series-server --features lab-levers,telemetry,lab-classify`); the server tests running. Next: smoke, then the counted run (command below).
2026-12-11 19:10 UTC: the rule below committed before any row. Built: `patches/quinn-proto-0.11.19-bbr-delivery-rate.patch` (9 tests of `congestion::bbr` pass in the patched crate; 8 mutants D1-D8 each fail one, the log to be committed as `lab/bbr-filter/mutants-rate.txt`), `--bbr-delivery-rate` (lab-levers), the trace's `taken`, arms AR, R, C in `lab/bbr-filter/run.mjs`, the rig built with `lab-classify` too. Rig building in /home/user/rs (`R=/home/user/rs A=<commit> bash lab/bbr-filter/build-rig.sh`). Next: rebuild the server at the branch's head, the server's tests, a smoke (not counted), then the counted run: `cd /home/user/brs && BIN=/home/user/rs/tgt/release/series-server TREE=/home/user/rs/client DIR=/home/user/rs/demo-series FORMS=LOSS,DEEP18,JIT CELLS=J1,J3,K,X ARMS=AB,AA,AR,R,C RUNS=5 OUT=/home/user/brs/lab/bbr-filter/rows-rate-1211.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/bbr-filter/run.mjs`; a resume adds FIRST=<next round>; read by `python3 lab/bbr-filter/verdict.py <rows> --rate`.
## Result
(pending)

## Theory and rule (written 2026-12-11 19:10 UTC, before any row)

**What quinn samples (source, quinn-proto 0.11.19 `congestion/bbr/bw_estimation.rs`, the checksummed crate).** `on_ack` is called once per
acknowledged packet, every packet of one ACK frame with the same `now` (`connection/mod.rs` 1618). Its two halves:
`send_rate` = `Self::bw_from_delta(self.total_sent - self.prev_total_sent, sent_time - prev_sent_time)`, the last datagram's
bytes over the gap between the **last two sends of the connection** (`on_sent` keeps `prev_sent_time = self.sent_time`), not
the acknowledged packet's; `_ => u64::MAX, // will take the min of send and ack, so this is just a skip` when those two sends
share an instant. `ack_rate` = `Self::bw_from_delta(self.total_acked - self.prev_total_acked, now - prev_acked_time)`, the one
packet just acked over the gap since the previous `on_ack`; the parameter that carries the acked packet's send time is unused
(`_sent: Instant`). So the frame's first packet reads **one packet over the gap between two ACK frames**, the rest read 0
(`bw_estimation.rs` `.unwrap_or(0)` on a zero gap; `bbr-cost.md` §2 m2).

**What the authors specify (source, draft-cheng-iccrg-delivery-rate-estimation-02, verbatim).** "ack_elapsed = C.delivered_time -
P.delivered_time"; "send_elapsed = (P.sent_time - P.first_sent_time)"; "delivery_elapsed = max(ack_elapsed, send_elapsed)"
and "delivery_rate = data_acked / delivery_elapsed", where "data_acked = C.delivered - P.delivered". Why not a packet's own
gap: "Because of this effect, drastic over- estimates can happen if a sender were to attempt to estimate bandwidth by using
the round-trip time." On compression: "ACK arrivals can temporarily make it appear as if data packets were delivered much
faster than the bottleneck rate." And in GenerateRateSample: "if (rs.interval <  MinRTT(tp))" … "return false  /* no
reliable sample */". One sample per ACK, from "the most recently sent packet, i.e., the packet with the highest
\"P.delivered\" value".

**Why two close ACK frames read far above the link (derived from the two).** quinn's reading is 1 200 B over the gap between two
ACK frames: two frames handled 100 µs apart read 12 MB/s, 4.8× a 2.5 MB/s link; 10 µs, 48×. Its `send_rate` cap does not
help: it is the gap between the connection's last two sends, which the pacer's bursts make short or zero (a skip). The
draft's interval runs from the ACK before the packet's send to the ACK of it, at least a round trip, and is discarded under
the minimum RTT; a close pair of ACK frames moves its end by the pair's gap, a fraction of an RTT, not the whole of it.

**The intervention** (`patches/quinn-proto-0.11.19-bbr-delivery-rate.patch`, off by default, `--bbr-delivery-rate`): per send
instant the connection's delivered count, delivered time and first-sent time are kept (the draft's `P.`); each acked packet
adds to `C.delivered`; at the end of a batch (quinn's `on_end_acks`, its ACK frame) the newest acked send makes one sample
over the longer interval, none under BBR's `min_rtt`; the filter is offered it by upstream's rule unchanged (only above its
maximum: one change at a time). Departures from the draft, named: app-limited is quinn's connection flag at the ACK, not the
packet's at its send; bytes in flight are quinn's `in_flight` at each batch's end, counted forward between batches (the
draft's "no packets in flight" reset); sends sharing an instant share one snapshot (quinn's GSO batch). Its tests: compressed
ACK frames (every tenth held to 10 µs before the next) read within 0.75-1.25× the link where upstream reads over 10×; the
interval is the longer half; under min RTT no sample.

**Arms** (one binary, `telemetry,lab-levers,lab-classify`, log.patch): AB the release (`--congestion bbr`), AA the release again
(the noise floor), AR AB with `--bbr-delivery-rate`, R `--congestion cubic-restart`, C `--congestion cubic-classify`
(BBR-CUBIC-RANDOM's arm). **Forms** LOSS, DEEP18, JIT (BBR-FILTER-FIX's, `lab/bbr-filter/run.mjs`); **cells** J1, J3, K, X;
Williams order per form and cell, 5 rounds: 300 visits. Fixture `dbts_b1-q8-g8` with its exact series `dbts_b1`.

**Firm differences, checked before any verdict** (a run that does not show them is void): the banners name `congestion=bbr`
for AB, AA, AR, AR's adds `bbr_delivery_rate`, R's `congestion=cubic-restart`, C's `congestion=cubic-classify`; under AR, on LOSS and
DEEP18 (no jitter), **no taken sample above 3× the link in any visit** (*derived* bound: the interval is at least the min RTT,
40 and 46 ms, and an ACK's timing moves by at most the client's ack delay, 25 ms, so at most 40 / (40 − 25) = 2.7×); under AB
and AA the estimate never falls (BBR-FILTER-FIX: 120 of 120); AR's trace has `taken` rows in every visit.

**Predictions (theory).** Readings: AR's estimate peaks at 0.75-1.5× the link at the median visit on LOSS and DEEP18, under 2× on
JIT (its ±20 ms ordered jitter can shrink an interval of ≥ 80 ms by up to 40 ms), against AB's 5-26× (§7). Wire: AR has
**fewer blown visits** than AB+AA on LOSS and on JIT (Fisher p < 0.05), and a tie on DEEP18 (AB blows ~0 there); its
median lost bytes fall to the random loss's own share on LOSS (C's 0.24-0.33 MB a visit, BBR-CUBIC-RANDOM). Time: AR ties AB's
fill on LOSS and DEEP18 and beats it on JIT (AB lost 4-12 MB every JIT visit there); AR helps DEEP18's jumps (a window of 2× a true
BDP queues less in its 800 ms FIFO). R and C against AB as BBR-CUBIC-RANDOM found (LOSS C slower than calm `bbr`, faster
than blown; DEEP18 `bbr` faster; JIT C faster). **Risks named**: an estimate at the link may leave Startup early or cut
ProbeBW's gain, so AR's fill could be slower where AB's over-estimate happened to fill a deep queue usefully (DEEP18).

**The rule.** Per test arm (AR, R, C), form and cell, against AB: the ratio of medians with a bootstrap 95 % interval for
`firstShown`, the fill (`fillMs`), the jump (`jumpMs` in J1, J3, K), K's `refillMs`, X's `exactMs`; floor = the larger of 30 ms
over AB's median, 5 % and |AA/AB − 1|; **helps** where the ratio is under 1 − floor and the interval's top under 1, **costs** where
over 1 + floor and the bottom over 1, else a **tie**; under 4 kept visits **provisional**, one **one visit**, none
**unreadable**, every reading printed. Timings from kept visits only (the relay's VOID guard), bytes from all. **Wire**, per
form, 20 visits an arm: blown (`lost_bytes` > 1 MB) against AB+AA pooled (40), one-sided Fisher p < 0.05 each way for
**fewer** or **more blown visits**; the median lost and sent bytes and the relay's overflow beside it. **Readings**: per arm and
form, the estimate's peak over the link (median and max visit), the time above 2× the link, AR's taken samples' peak and how many
sat above 2×. **Verdict**: AR is **the sample fix worth carrying to the host plan** where the firm differences show, it has fewer
blown visits on LOSS or on JIT, and it costs on no form × cell × measure; anything else is said as it fell. AR beside C (the
other candidate) is reported, lost bytes and time medians, and not ruled. Nothing is adopted here.

**Never claimed here**: a real link, a phone, a radio, the lab host and its profiles; one DBT volume; the container's userspace
relay and its 4 CPUs (servers and browser on 0-2, the relay on 3); the `telemetry` build in every arm; the patch's
departures from the draft above; BBR's other parts (gain cycle, ProbeRTT, the ack-aggregation term), unchanged.
