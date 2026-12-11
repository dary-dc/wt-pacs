state: done
started: 2026-12-11 17:05 UTC
heartbeat: 2026-12-11 17:09 UTC
by: gBvRFm12
outputs: claude/link-ceiling 5dfb44924 (lab/link-ceiling/fill_gap.py, fill_gap_test.py, fill-gap-1211.txt), c0c29e391 (docs/transport/link-ceiling.md §7, its owner paragraph and an in-place correction; docs/lines/transport.md); on PR 519 (draft), no new PR; nothing merged

## Resume

2026-12-11 17:09 UTC: done. Nothing to resume. `scripts/gate.sh --quick --no-browser` stopped at its prerequisites ("missing client/transport/wasm/pkg/transport_wasm_bg.wasm"); the change is docs and a lab script outside the gate; `python3 lab/link-ceiling/fill_gap_test.py` 4 pass, `floor_test.py` untouched.
2026-12-11 17:07 UTC: the model pushed (claude/link-ceiling 5dfb44924: fill_gap.py, fill_gap_test.py 4 pass, 5 mutants killed, fill-gap-1211.txt). Sources read: quinn-proto 0.11.19 cubic.rs, pacing.rs, config/transport.rs (MTU discovery to 1452); nginx 1.29.8 ngx_event_quic.c and _ack.c (Cubic 0.7, 12 000 B, no pacing, no HyStart); quiche main ack decimation.
2026-12-11 17:01 UTC (written 17:05): claimed (docs/queue-2026-12-09.md: nothing stalled; SMALL-XFER-CAUSE claimed 17:03 by CNym4qZE; this row next in table order, needs met: LINK-CEILING-FIX-REVIEW done 13:41, no blocker; claude/link-ceiling unmoved since 13:41).

## Mutants (fill_gap_test.py, each run against the test file, the file restored after)

* slow start's `cwnd += delivered` to `+= 0`: 2 failures
* `parts["repair"] += lost / rate` to `+= 0`: 1 failure
* the 0.7 cut removed (`max(cwnd * BETA, ...)` to `max(cwnd, ...)`): 1 failure
* goodput without the header overhead: 1 failure
* the bytes part scaled by 1.01: 2 failures

## Result

C2r (dbts_b1 frames 0-15, 34.3 MB, one range) is 1.2-1.5 s over its link floor (W 1 455 / 1 377 ms, S 1 223 / 1 312, H2 1 225 / 731, WS 1 402 / 1 064; derived). The parts for W, theory unless labelled:
1. QUIC and UDP headers 93-183 ms (a 1 452 B datagram saves ~70-90; quinn searches to 1 452, what it reached not read).
2. Slow start from 12 000 B, 585-662 ms (floor.py). Both quinn and nginx start at 12 000 B (read in their source).
3. The loss-based Cubic after its start, ~0.6-0.7 s: W's post-start rate 46.7-47.4 Mbit/s (derived) equals one Linux TCP flow's steady 46.85 (HOST-CEILING, measured), ~0.9 of the cap. Both stacks cut to 0.7 with no HyStart (source). The fluid model gives 100-620 ms with a queue of 0.25-1 BDP and is slower than every run with none, so the path holds some queue (theory).
4. ACKs ~0 (at most ~0.1), pacing ~0, the floor's uncertainty ±~50 ms. Left unexplained: ~0 within that.
S's start is not read (nginx keeps its window through a silence), so S's 1.7-4.0 % lead fits in part 2's range. After ranked + bbr: part 2 falls to ~125-150 ms (theory); part 3 is not measured on this path (H2-ARM-RUN has no bare-path fill yet), so the "after" column is provisional. The gap left under bbr is ~0.8-1.0 s, ×1.15-1.19 of the link floor, and part 3 (~10 % of a download) is the only lever.
Fixtures and limits: the rows of H3-HOST-RUN (eastus3, eastus2) and TCP-WAYS-RUN (us-west-2, eastus), 4-vCPU runners, Chromium 141, the host's ~53 Mbit/s cap (nothing claimed past it); the model is one fluid flow, round by round, queue depth swept; no server counters were read in any of these runs.
How it serves the value statement: it says whether a faster whole-series fill is still on the table on a real path (about a tenth of it, behind one lever) and which run decides it.
For the coordinator: what decides part 3 is C2r with W under bbr against cubic-restart, stats on, the cap read in the same run (a measuring row, holding HOST-LOCK).
For the owner, in plain words: the 34 MB download takes about 1.3-1.5 s longer than the link's floor, in our server and in stock nginx alike. About 0.1-0.2 s goes on packet labels and stays. About 0.6 s goes on the old controller's slow start from 12 kB, which today's BBR should cut to ~0.15 s. About 0.6 s comes from the old controller learning the limit by overflowing it and then running at ~90 % of the link, exactly as a TCP flow does there. Nothing is left unexplained. What remains worth chasing is that last part, about a tenth of the download, and one run of today's release will show whether BBR already takes it.
