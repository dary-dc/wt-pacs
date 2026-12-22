state: done
started: 2026-12-22 17:44 UTC
heartbeat: 2026-12-22 17:45 UTC
by: dftN6unr
outputs: claude/waste-transport, 5fde34b7a, PR 631

## Resume

2026-12-22 17:44 UTC: claimed. Next: the brief.

## Result

Both roundings corrected in place in `docs/transport/evidence/transport-waste.md` only, each with a dated note, on `claude/waste-transport` at `2a81b3626` (line doc `5fde34b7a`), PR 631.
m1: L-on's exact median in MB is 16.9, not 17.0, at both places (the medians list and Amendment 4's verdict line).
m2: WT's exact relay range is 15.9–16.4 MiB, not 16.0–16.4.
Recomputed (derived, from `lab/transport-waste/rows/memory.jsonl`, 36 rows, 6 per arm and series; fixture: the relay at MTU 1 200 as the page names it): L-on exact median 16 552 KiB = 16.949 MB; WT exact smallest row 16 328 KiB = 15.945 MiB, largest 16 748 KiB = 16.355 MiB.
No verdict moves (Amendment 4 still missed on exact); no other text changed; `scripts/comment_budget.sh` ok; the gate not run (a docs-only change, no code touched).
For the owner: two numbers on the transport-waste page were off by one in the last digit from rounding twice; they now match the raw rows, and nothing the page concludes changes. WASTE-TRANSPORT-ROUNDING-REVIEW is next.
