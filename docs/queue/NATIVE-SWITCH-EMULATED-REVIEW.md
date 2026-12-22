state: done
started: 2026-12-22 03:17 UTC
heartbeat: 2026-12-22 03:21 UTC
by: izKWoFhb
outputs: findings docs/queue/NATIVE-SWITCH-EMULATED-REVIEW/findings.md (8236950ef); PR 613 reviewed at 45d4b9475, not merged

## Plan
Blind review (§Reviews of queue-measure-2026-12-22.md) of claude/native-switch-emulated 45d4b9475, PR 613: a measurement.
Decides: whether the emulated arms' result stands for the phone sitting, or which fix rows it needs.
Checks, cheapest first: (1) the page's pre-registration commit precedes every counted row's commit and run (git log, run times);
(2) the rows are what the page's protocol says (cells, rounds, arms, seeded interleaved order, misses kept);
(3) every number in the results recomputed from the committed rows by a script of my own;
(4) the claims stay inside the fixtures (runner netem, no phone time, behaviour not time);
(5) any arm below its best (C0, D1, E-os, E-err as built at 3687932f5), and the in-place corrections (BBR window, ARP);
(6) nothing outside the brief changed in the diff; CLAUDE.md doc rules; check_links/comment budget.
Ends "ready to merge: branch, commit" or appends -FIX and -FIX-REVIEW rows for blockers.

## Resume

2026-12-22 03:19 UTC: counts recomputed from raw rows (match but C0 Wi-Fi-appears pace 80/80 is 40/40); B1 found: D1 break-before-make on Wi-Fi appears vs NM §4 make-before-break, verdict says go ahead. Next: rerun reader on run 50949525501 artifacts' pcaps for bound_early, then findings + fix rows.
2026-12-22 03:17 UTC: plan pushed; reviewing claude/native-switch-emulated 45d4b9475 (PR 613): page diff since 07621f4bc, recompute from runner-cells rows, C0 fill at its best. Notes in scratchpad only so far.
2026-12-22 03:17 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of claude/native-switch-emulated 45d4b9475 (draft PR 613); not merged. Findings: docs/queue/NATIVE-SWITCH-EMULATED-REVIEW/findings.md.
Held: page pre-registered at 07621f4bc before the first run, changed after only by labelled corrections; every count recomputed from the raw client rows of the 960 runs (one cell typo, m1); emulated_rows.py reproduces runs.tsv from run 50949525501's captures (two cells); 0/720 bound arms moved passively, with at least the one-way delay of margin; pace bands 462/480 as written; no core above 15 %.
B1 (blocker): D1 on Wi-Fi appears closes the old connection as it dials (break-before-make, run.rs:226), while the theory times and the phone run decides on make-before-break; the page notes it but its verdict sends the phone run ahead "as planned", against its own decision table.
M1: C0 dies in 78/80 Wi-Fi-lost fills; the phone run's C0 fill cells are not settled, and the finding is not scoped to a client without keep-alive.
m1-m5: a 80/80 that is 40/40, C0's appears-fill band unreported, 39+1 written as 40 below, the 30 s idle timeout and the two C0 survivors, captures' expiry.
Fix rows appended: NATIVE-SWITCH-EMULATED-FIX (D1 make-before-break, Wi-Fi-appears cells rerun, page corrected), NATIVE-SWITCH-EMULATED-FIX-REVIEW.
Fixtures: GitHub ubuntu-24.04 runners, netem namespaces, quinn 0.11.19, dbts_a1-q8-g8-cut frame sizes; no time here is a phone's. Not run: scripts/gate.sh (the run changes no product code).
For the owner: the run is honest and its counts check out, but one of the four methods (reconnecting when Wi-Fi comes back) was tested in a cruder form than the one the plan compares, so that comparison on the phone would be unfair to it until the test tool is fixed; and the "do nothing" method stalling during a whole-series download should be dropped from, or capped in, the phone sitting. Coordinator: PHONE-SITTING-PLAN does not wait on this fix; it may want to.
