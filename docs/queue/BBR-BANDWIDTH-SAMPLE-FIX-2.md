state: done
started: 2026-12-31 20:05 UTC
heartbeat: 2026-12-31 20:43 UTC
by: HAKFe49e
outputs: claude/bbr-bandwidth-sample 172c116c81, PR 1108 (draft, not merged); ledger docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/

## Resume

2026-12-31 20:34 UTC: waiting on CI's last check run on 172c116c81 (PR 1108); result drafted; next: ledger.py done --state done
2026-12-31 20:23 UTC: PR 1108 body updated at 172c116c81; local gate stops at prerequisites, steps by hand pass (gate.log); next: read CI's check runs on 172c116c81, then ledger.py done
2026-12-31 20:22 UTC: evidence §5, design line, line doc pushed; next: gate --brief --log /tmp/wt-ledger/docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/gate.log, PR 1108 body, CI read, ledger.py done
2026-12-31 20:16 UTC: step 1 left the model's bunched receivers at 18.6x the link (step1/compare.txt); step 2 (draft per-packet delivery rate) pushed at 4c693ecc66, patch renamed delivery-rate-sample; running ab.sh with arms u f s n; next: compare, evidence, design line, line doc, gate, PR 1108
2026-12-31 20:09 UTC: model pushed (ledger 1ba8c68e44: wsim.rs + bunch2/bunch20 receivers, ab.sh arms u f n); running: bash docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/ab.sh > rows.tsv 2> order.txt in the ledger tree; next: compare, evidence §, design line, line doc, gate, PR 1108 update
2026-12-31 20:08 UTC: 2026-12-31 20:08 UTC: steps (1) and (3) pushed at add8c70b91 (patch + 2 tests), mutants on the ledger (9623b35758); next: wsim.rs model with a bunched receiver, arms published/per-frame/(1) interleaved, per LIST-LIMIT-AND-CONTROLLER/run.sh and BBR-BANDWIDTH-SAMPLE-FIX/ab.sh
2026-12-31 20:06 UTC: 2026-12-31 20:06 UTC: claimed; brief has its plan; draft-04 §4.1.1.2.4 quote fetched; next: step (1) in patches/quinn-proto-0.11.19-ack-rate-per-frame.patch + two tests, on claude/bbr-bandwidth-sample
2026-12-31 20:05 UTC: claimed. Next: the brief.

## Result

Done. Plan step (1), the per-frame interval as the longer of the ack and send intervals (add8c70b91), passes the review's unit probe but in the model still reads 18.6x the link with bunched receivers: the sender bursts at one `now`, so frame-to-frame send intervals are 0. Step (2) was taken: draft-ietf-ccwg-bbr-04's per-packet delivery-rate sample, max(ack_elapsed, send_elapsed) (§4.1.1.2.4, §4.1.2.3, quoted). It is in `patches/quinn-proto-0.11.19-delivery-rate-sample.patch` (renamed), only in bw_estimation.rs, on claude/bbr-bandwidth-sample 172c116c81, PR 1108 updated, not merged.
Tests (read, run): the frames-of-two test now sends each pair at one `now`. The bunched test is the review's probe with true send times and bursts of 1, 2 and 10. Both fail on the published update; the bunched one also fails on per-frame (240 MB/s) and on step 1. Five of eight mutants fail (D4 is M3's form). D1, the ack interval alone, survives: no fixture makes the send interval bind. D5 and D7 are equivalent here.
Model (wsim.rs + bunch2/bunch20 receivers, four arms interleaved n n u f u s f s, deterministic; the model's receivers, MTU 1 200, no reader's time): Cubic unchanged. Bunched receivers: estimate 18.6x → 1.02/1.28x, loss 44–49 % → 0, queue 97 → 44/71 ms. Two sessions: queue 96 → 57 ms, each at its fair half. BBR rows losing >1 %: 57 → 41 of 232.
Worse: the even receivers' mean queue rises (median +12 ms, p90 +45, max +66) at the same estimate and window, not traced. Use falls 2–4 points with every-10, 20-ms and bunched receivers. With frames every 20 ms the estimate is 24–30 % above the link.
Evidence §1 risk line and m1 are corrected in place, and §5 is added, along with the design line and the line doc. Gate: locally it stops at prerequisites (no wasm-pack); its steps run by hand pass, and so do the server's 214 tests. CI: every job green on PR 1108 at 172c116c81 (gate product, native, lab; deploy; parts). Rows: docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2/ on the ledger.
For the owner: quinn's BBR guesses the link's speed from how fast acknowledgements come back. When a radio holds acknowledgements and releases them in a burst, the first fix read that burst as a link 18 times faster and flooded the queue. The fix now follows the published BBR draft: each sample spans at least the time the data took to send, so a burst can no longer look faster than the sender actually sent. In the model that removes the overestimate and the loss under bursty receivers, at a cost of about 12 ms more queue on ordinary ones. The review should look at that cost. A run on a real link still decides whether bbr stays the default.
