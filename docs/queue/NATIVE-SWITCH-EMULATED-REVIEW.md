state: started
started: 2026-12-22 03:17 UTC
heartbeat: 2026-12-22 03:19 UTC
by: izKWoFhb
outputs: (none yet)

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
