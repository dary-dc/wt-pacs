state: done
started: 2026-12-31 19:57 UTC
heartbeat: 2026-12-31 20:03 UTC
by: LWRgs4Gj
outputs: claude/work-ledger docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-REVIEW/ (findings.md, mutants.txt, compressed_acks.txt); fix rows BBR-BANDWIDTH-SAMPLE-FIX-2 and -REVIEW; PR 1108 reviewed, not merged

## Resume

2026-12-31 20:02 UTC: compressed-ack probe pushed: send_rate does not bound bursts, patched 20x / published 10x the link; next: rerun rows compared, then fix rows appended to docs/queue-list-2026-12-30.md, findings.md, ledger.py done
2026-12-31 20:00 UTC: patch read against bw_estimation.rs and connection/mod.rs: correct; mutants redone (71353c106e): M3, an overestimate, survives because send_rate caps it; next: recompute the model rows (ledger BBR-BANDWIDTH-SAMPLE-FIX/ab.sh, compare.py)
2026-12-31 19:57 UTC: claimed. Next: the brief.

## Result

Done: fix rows. Blind review of claude/bbr-bandwidth-sample at 5f37568098 (PR 1108, draft, not merged); findings in docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-REVIEW/findings.md on the ledger.
Holds (read and run): the patch does what it says against quinn-proto 0.11.19's bw_estimation.rs and connection/mod.rs. The model rerun with ab.sh gives rows byte-identical to the fix's (2 496 rows; BBR rows losing over 1 %: 166 → 40; c725 estimate 51.5 → 103 Mbit/s, window 63 MB → 674 kB). CI is green on the PR. Nothing outside the brief changed.
B1 (read, and a unit stand-in run): the evidence says the send rate bounds an over-high ack rate. It does not when packets go out together at one instant, which is how quinn sends a GSO batch and how the model's sender bursts. With acknowledgements released in bunches (an aggregating radio's pattern; theory, not in the model), the patched estimate reads 20× the link and the published one 10× (compressed_acks.txt).
B2 (run): the new test passes an over-estimating mutant. Sending each frame's two packets at one instant kills it (mutants.txt).
m1: without W the published window is 21.6 MB, not 63 MB.
Appended: BBR-BANDWIDTH-SAMPLE-FIX-2 and its review. The fix takes the frame's interval as the larger of the ack and send intervals (the draft's delivery-rate rule), adds both tests, and adds a bunched receiver to the model.
Not done here: the line doc lives on the fix's branch, which a review does not push.
For the owner: the fix is right on the links the model has. It counts all the packets one acknowledgement covers, so BBR now sees the link's real speed. But a phone's radio often holds acknowledgements back and then releases them in a burst. In that case BBR can now think the link is 20 times faster than it is, against 10 times before the fix. One more small change, timing each sample by how fast the packets were sent as well as how fast they were acknowledged, closes that before PR 1108 is merged.
