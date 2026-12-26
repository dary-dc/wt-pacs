state: done
started: 2026-12-26 04:43 UTC
heartbeat: 2026-12-26 05:22 UTC
by: cQC941uD
outputs: claude/controller-tests c28cac7a0, draft PR 964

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

Done 2026-12-26: `docs/transport/evidence/controller-tests.md` and `lab/controller-tests/` on `claude/controller-tests` c28cac7a0, draft PR 964 into `claude/release-v0`. Protocol pushed at 9de6bb596 and amended at b18bb562d, both before the first counted visit (04:58:26).
Arms: `cubic-restart` (C) and `bbr` (B, the reference). The candidate's review found two blockers, so it has not passed: no arm, and K3 and K4 were not run. The page gives the command that adds them; K4's competing flow is new code.
Fixture: the product's viewer and server at 2c2fc1849, headless Chromium, series dbts_b1-q8-g8, through the relay. Links: LINKS-FROM-RECORDINGS' W3 (LTE 2012) and W4 (5G ↔ LTE 2020) behind 100 and 725 ms queues and with idle promotion, plus DEEP18 and K2's 103 Mbit/s iid cells, all interleaved. 108 visits, none VOID or errored.
K1 holds on the recorded 100 ms links: C's jump ×1.13 and ×1.00 of B's, fill a tie. On DEEP18 it holds too: fill ×1.76 and jump ×2.94. Behind recorded 725 ms buffers C's jump is ×2.24 and ×1.69, with the fill a tie (read, nothing registered).
K2 holds at 1 % (C's fill 12.2 s against 10.7 s ±25 %; B fills in 1.6 s, at the host's ~41 Mbit/s ceiling, so ×7.6 is a lower bound). It is refuted at 0.1 % on the fast side: 1.56 s against 3.41 s; both arms at the host's ceiling there, not a tie of the controllers. *(Corrected 2026-12-26 by CONTROLLER-TESTS-FIX: the ceiling measured by the lossless control cell K0, 41 Mbit/s both arms.)* A ~7 MB fill meets too few losses for Cubic's steady state.
Bytes sent ÷ needed, over the frames the view needed (the same for both arms): C 1.27–1.64 and B 1.76–2.20 behind 100 ms queues (B sent 1.07–1.73× C's bytes); behind 725 ms C 1.74–2.00 and B 1.46–1.71 (C 1.17–1.19× B's), on DEEP18 C 2.99 and B 1.66 (C 1.81× B's). C missed its registered bound (≤ 1.05); B met its (≥ 1.3). *(Corrected 2026-12-26 by CONTROLLER-TESTS-FIX: was over the bytes received, a different denominator per arm.)* After a 12 s pause the two tie.
Losing arms checked once for their build: each controller flag is right in its log and every session ended cleanly. Nothing was rerun.
Host: 4-core container, relay exact to 50 Mbit/s, p99 lateness ≤ 0.47 ms. The times compare the arms with each other here and none is a phone's.
Gate (--quick): prerequisites, comment budget, flags and line docs pass. It stops at the link check on the base's 3 unresolved links, so the later steps did not run here (log on the ledger). CI was running when read. New tests pass and every mutant was caught.
No fix row: the costs found (C behind deep buffers, B's bytes) are the trade CONTROLLER-RELEASE-DEFAULT (PR 959) puts to the owner.
In plain words: behind an ordinary buffer, going back to Cubic costs a reader nothing and saves BBR's extra bytes (up to 1.7× Cubic's). Behind a deep buffer, a jump waits 1.7–3× as long and Cubic sends up to 1.8× BBR's bytes. At one random loss in a hundred, the download takes at least 7.6× as long. At one in a thousand, both reach this machine's ~41 Mbit/s limit. *(Corrected 2026-12-26 by CONTROLLER-TESTS-FIX.)*
Owner decision: weigh these with PR 959. The open input is how often readers sit behind a deep buffer or a lossy link.
