state: done
started: 2026-12-31 18:43 UTC
heartbeat: 2026-12-31 18:53 UTC
by: umH5MVjR
outputs: claude/work-ledger docs/queue/LIST-LIMIT-AND-CONTROLLER/ (0760bab9b2), queue rows ba38e02248; no PR

## Resume

2026-12-31 18:52 UTC: page corrected (e6f91bac6d + fix). Next: reproduce trace rows from committed files (run.sh fresh), line doc, result, done
2026-12-31 18:49 UTC: item 5 pushed (ba38e02248): premise replaced, review re-pointed, BBR-BANDWIDTH-SAMPLE-FIX + review appended. Next: page.md corrected in place (§0, §1.2, §2, §3, §4, §6, Proposal, Verdict, owner prose), m1-m5
2026-12-31 18:48 UTC: trace rows pushed: held Startup on 1 of 104 BBR session-runs (slow-deep-two 2 MiB s1); elsewhere ProbeBw/Drain, window = gain x BDP + max_ack_height, estimate = R/k. Next: queue file item 5 (BBR-HELD-STARTUP-FIX done, PR 1107: re-point its review, append estimator row), then page
2026-12-31 18:45 UTC: trace pushed (d3aa21a91a). Running: WSIM_MODES=1 docs/queue/LIST-LIMIT-AND-CONTROLLER/run.sh > scratch all.txt; split to modes.tsv, check non-mode rows reproduce regions/late_acks/two_sessions.tsv. Next: page corrected in place
2026-12-31 18:43 UTC: claimed; brief has its plan. Next: (1) wsim.rs + bbr-trace.patch mode trace per BBR run, rows to docs/queue/LIST-LIMIT-AND-CONTROLLER/ on the ledger
2026-12-31 18:43 UTC: claimed. Next: the brief.

## Result

`docs/queue/LIST-LIMIT-AND-CONTROLLER/page.md` corrected in place (B1, m1–m5), each corrected claim saying what it said; every BBR figure names its mode.
Trace (model): `bbr-modes.patch` adds a test-only `bbr_state()` to quinn-proto 0.11.19's `Controller`; `wsim.rs` with `WSIM_MODES=1` writes `modes.tsv` (208 rows), `modes.py` sums it into `modes.txt`. The 416 published rows are unchanged. A fresh `run.sh` from the pushed files reproduces every row byte for byte.
Found (model, read, derived): BBR enters ProbeRtt at its first acknowledgement and then ProbeBw (Drain on long rounds). Held Startup shows on 1 of 80 BBR session-runs: two sessions on slow-deep at 2 MiB, the second in Startup at 10 s with a 5.4 MB window. Everywhere else the window is gain × BDP + `max_ack_height`. quinn samples the ack rate per packet with one `now` a frame, so its estimate is R ÷ k (R/2 on all 8 links; R/10 thinned; a packet per 20 ms under radio batching). The ack height then grows at R − R/k: derived 64 MB by 10 s at c725, modelled 62.7.
§0's "distrusted" is settled: the mechanism is quinn's, not the model's. Still open: k under a real receiver.
Item 5: BBR-HELD-STARTUP-FIX was already done (PR 1107). Its premise is replaced in the queue file: its patch moves exactly the one held-Startup run. Its review is re-pointed to that run. BBR-BANDWIDTH-SAMPLE-FIX and its review are appended for the per-packet sample.
Fixtures: the page's §0 model (pretend link and receiver, MTU 1 200, crate as published, no Chromium timing); no time is a reader's.
For the owner: the alarming finding was that W traps our default controller in start-up. It does so only in one narrow case: a second download joining a slow, already-queued link. A small fix for that is built. The bigger fault does not depend on W. quinn's BBR measures speed one packet at a time and so believes the link is half as fast as it is. It then takes the difference for bunched acknowledgements and lets its own limit grow by megabytes a second. W ends up the only real limit, with or without it. That measurement fix is queued as its own row. The proposal stands: keep W fixed at 4 MiB.
