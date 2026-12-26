state: started
started: 2026-12-26 04:43 UTC
heartbeat: 2026-12-26 05:20 UTC
by: cQC941uD
outputs: claude/controller-tests 8b995c593, draft PR 964

## Plan

Decided by the brief and CONTROLLER-DECISION §6: K1 and K2 run, arms `cubic-restart` and `bbr` (reference only). The candidate's review (CONTROLLER-CANDIDATE-IN-LAB-REVIEW) found two blockers, so it has not passed: its arm, K3 and K4 (the candidate's own tests) are not run; the page leaves the command that adds them.
Links: LINKS-FROM-RECORDINGS' windows the relay delivers (`lte-driving-2012` W3, `5g-lte-driving-2020` W4) with a queue of ~100 ms and a deep one at the trace's rate; DEEP18 (K1's added cell); `--idle-promote 11.5:260` for after a pause; K2's iid 0.01 · 0.1 · 1 % on the cellular median. Never a constant link alone (DEEP18 and K2's cells are named as constant, beside the recordings).
Tool, simplest first: (a) `lab/ranked-deep-cause/run.mjs`'s viewer harness (the product's viewer and server, the real thing for a jump's wait), extended with a trace link, a jump after a pause, bytes from the server's session line, the relay's sojourn; needs a demo series built here. (b) If no series can be built in this container, the server with `window-harness` for fill, bytes and queue only, and the jump's wait said not measured.
Checked by: the protocol page (predictions and refutations from §6) pushed before the first counted run; seeded order (`lab/order.mjs`); every new parser mutated; the host's ceiling (relay 50 Mbit/s, 4 cores) named; a losing arm rechecked once for its build.
Output: `claude/controller-tests` from `claude/release-v0`, `docs/transport/evidence/controller-tests.md`, rows under `lab/controller-tests/`, draft PR into `claude/release-v0`.

## Resume

2026-12-26 05:20 UTC: 05:20 results pushed, draft PR 964 at 8b995c593; next: scripts/gate.sh --brief --quick --log /tmp/wt-ledger/docs/queue/CONTROLLER-TESTS/gate.log, then ledger.py done
2026-12-26 05:09 UTC: 05:09 counted run at round 3 of 6, rows pushed 24ab9467d; next: rounds 4-5, then summary.py, results, PR
2026-12-26 04:58 UTC: 04:58 protocol final at b18bb562d (pushed before the run); counted run started 04:58 in this container, rows to lab/controller-tests/rows-2026-12-26.jsonl (not pushed until each round); a resume reruns: TREE=. DIR=demo-series RUNS=6 FIRST=<next round> OUT=lab/controller-tests/rows-2026-12-26.jsonl node lab/controller-tests/run.mjs after scripts/demo-series.sh demo-series dbts_b1 and lab/link-recordings/fetch.sh at 0c12a0c78
2026-12-26 04:52 UTC: 04:52 protocol pushed at 9de6bb596 on claude/controller-tests; next: series build (scripts/demo-series.sh demo-series dbts_b1), a pilot, then the counted run (lab/controller-tests/run.mjs head)
2026-12-26 04:43 UTC: claimed. Next: the brief.

## Result
