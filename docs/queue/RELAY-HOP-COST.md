state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:52 UTC
by: VGsr1Zjc
outputs: claude/relay-hop-cost 269a3f1e5, draft PR 611 into claude/release-v0; claude/release-relay-hop-cost for CI

## Resume

2026-12-22 00:37 UTC: 01:50 run on cell 4 of 4 (/tmp/rh-run); 3 cells' rows pushed; 200/20/0 undecided (fill interval to 1.053): next per protocol 20 more rounds there: lab/relay-hop/run.sh /tmp/rh-run2 20 200000:20:0, then results
2026-12-22 00:28 UTC: 01:20 run going (/tmp/rh-run, cell 2 of 4); first cell's rows pushed 0b72c815a; next: wait run, copy rows+link logs to lab/relay-hop/rows/2026-12-22/, summarize.py, results in the evidence page
2026-12-22 00:19 UTC: 00:50 protocol pushed fc9ea8a30 (docs/native/evidence/relay-hop-cost.md, lab/relay-hop); counted run started: lab/relay-hop/run.sh /tmp/rh-run 20 (4 cells x 20 rounds); next: push rows to docs/native/evidence/relay-hop-cost/ as cells land, summarize.py, write results, PR
2026-12-22 00:13 UTC: started 00:25: branch claude/relay-hop-cost from release-v0 aa8e4958e; next: pre-register docs/native/evidence/relay-hop-cost.md, build lab/relay-hop (raw-QUIC to loopback WS relay) and its page, pilot, counted runs
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

Done. A page relayed through a native part over a loopback WebSocket ties with the page's own WebTransport session on all four cells (measured; protocol pushed first at fc9ea8a30, rule as the brief: loses only if the fill's 95 % interval lies above +5 % or the ask's above +10 ms).
Fixtures: one 4-core cloud container, headless Chromium on Linux, the product's downloader both arms, `link_impair.py` at 50 and 200 Mbit/s, 20 ms each way, 0 and 1 % iid loss; a seeded 128 x 262 144 B series (33.5 MB); 20 interleaved rounds a cell, 40 on 200 Mbit 0 % (undecided at 20, as the rule says).
Fill ws/wt: 1.016, 1.012, 1.000, 0.955 (intervals all under 1.05). Ask ws-wt: +2.4, +7.5 [+0.8, +9.5] (50 Mbit 1 %), +2.2, +2.3 ms. First frame 44-55 ms sooner through the relay (one fewer round trip to open).
Seen, not judged: under loss the relayed asks' p90 is 16-20 ms longer (quinn's QUIC stack against Chromium's, not split). Relay CPU 9-18 ms of a desktop core per MB, including QUIC decryption.
Host: the link held its timing in every counted cell (p99 <= 0.70 ms late); the 200 Mbit 1 % pilot was VOID, so nothing is claimed above 200 Mbit. A phone's CPU is not measured: a core twice as slow would bring the lossy 50 Mbit ask to the 10 ms bound (derived); the Android probe's W1t decides it.
Not run: scripts/gate.sh (no wasm-pack here; log in docs/queue/RELAY-HOP-COST/gate.log); CI's gate runs on claude/release-relay-hop-cost at 269a3f1e5. Owed: the line in docs/native/design.md §Open 4 (on claude/lab-tools, PR 601, not this branch).
Plain words: the go-between costs about 2 ms a picture on this machine and nothing on a whole series; a phone is slower, so its probe should check the 2 ms. Owner's decision: none.
