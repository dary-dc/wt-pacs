state: done
started: 2026-12-31 18:51 UTC
heartbeat: 2026-12-31 19:33 UTC
by: ajaUniUe
outputs: claude/bbr-bandwidth-sample 5f37568098, PR 1108

## Resume

2026-12-31 19:14 UTC: CI gate (product) failed on the line doc's 12 288-byte limit; fixed at 5f37568098; next: read CI again, then ledger.py done with /tmp result
2026-12-31 19:07 UTC: draft PR 1108 into claude/release-v0 at 20560ce5bd; local gate stops at prerequisites (no wasm-pack), server tests + new step pass by hand; next: read CI's gate on PR 1108, then ledger.py done
2026-12-31 19:03 UTC: evidence + design line + line doc pushed (b899d54359); next: gate --brief --log /tmp/wt-ledger/docs/queue/BBR-BANDWIDTH-SAMPLE-FIX/gate.log, then draft PR into claude/release-v0
2026-12-31 18:59 UTC: model A/B pushed (rows.tsv, compare.txt on the ledger); running both.sh (exploratory, with the held-Startup patch too); next: evidence doc docs/transport/evidence/bbr-bandwidth-sample.md, design.md line, lines/transport.md, gate, draft PR
2026-12-31 18:56 UTC: patch + test + gate step pushed on claude/bbr-bandwidth-sample (b55c6444f9); next: wsim A/B with bbr-modes.patch, published vs patched interleaved (ledger LIST-LIMIT-AND-CONTROLLER/run.sh)
2026-12-31 18:51 UTC: claimed. Next: the brief.

## Result

Done. The patch `patches/quinn-proto-0.11.19-ack-rate-per-frame.patch` (claude/bbr-bandwidth-sample, draft PR 1108 into claude/release-v0, not merged) makes quinn's BBR take one ack rate per ACK frame instead of per packet.
Test (read and run): steady 12 MB/s, ACK frames of 2 packets each. Patched, the estimate is within 10 %. The published code and one mutant both read 6 MB/s and fail. A new gate step runs the test in the crates.io crate.
Model (wsim.rs + bbr-modes.patch, published vs patched interleaved, 2 runs each, deterministic; the model's receiver and links, MTU 1 200, no reader's time):
- Cubic's 208 rows are unchanged; all 208 BBR rows and 208 mode rows move.
- The estimate is the link's rate everywhere (it was R/2, R/10, or 0.5 Mbit/s). The ack height is ≤ 12 kB, or 259 kB with 20 ms batches. The ProbeBw window is 2 × BDP (c725 63 MB → 674 kB).
- Busy single-session rows: median queue 102 → 42 ms, median loss 46 % → 0. BBR rows losing more than 1 %: 166 → 40.
Worse: the quiet phase's use, because the published queue no longer drains into it; the second of two sessions, now at its fair half; far W 2 MiB as the rate falls (queue 323 → 366 ms); far-thin10 at 10 MB (loss 48 → 53 %).
Still growing: Startup held by W on far, 119–206 MB. With the held-Startup patch as well (exploratory, one run) it is 4–15 MB. Plan step (2), the draft's delivery rate, was not needed: the ack height no longer grows.
Gate: green in CI on PR 1108 at 5f37568098, after a fix for the line doc's byte limit; the new step runs there (16 s). Locally the gate stops at prerequisites (no wasm-pack). Rows and scripts: docs/queue/BBR-BANDWIDTH-SAMPLE-FIX/ on the ledger. Evidence: docs/transport/evidence/bbr-bandwidth-sample.md.
For the owner: quinn's BBR estimated the link's speed from each acknowledged packet. A single acknowledgement usually covers two packets or more, so it saw half the speed or less. It then took the acknowledgements arriving faster than that as a burst to absorb, and kept enlarging its window, to 63 MB on a 100 Mbit/s link where under 1 MB is needed. Measuring once per acknowledgement fixes that in the model: the window comes back to twice what the path holds, and loss and queueing fall on every busy link. What remains is Startup held by the send window, which is the other patch's job. Both should be reviewed and then merged together.
