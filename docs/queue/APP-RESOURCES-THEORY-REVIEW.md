state: started
started: 2026-12-24 21:39 UTC
heartbeat: 2026-12-24 21:42 UTC
by: asUHr88o
outputs: (none yet)

## Plan

Decides: whether `docs/app/evidence/resources-by-route.md` (PR 832, 94bb98bb9) stands as the resources theory for the app routes.
(1) Every part with no source first: list each MiB and ms figure, mark it read (code at a path), sourced (quote found verbatim) or derived (arithmetic redone); an unlabelled or wrong one is a finding.
(2) Recompute the sums against the committed emulator rows (`lab/app-client-cost/` rows on the branch): the 5 MiB closure, K/C 1.71x (1.65-1.80), 4.1x outside frames.
(3) Check D1-D3 against `costs.py`, `serve.sh`, the trial's store.
(4) Check the quotes (iOS/Android kill limits, OpenJPH SIMD) against their sources.
(5) The predictions R1-R6: each has a bound that rules the page out.
Blocker: a claim the page's own sources contradict, a sum that does not close, an unlabelled number the decision rests on. Ends with findings and fix rows, not merged.

## Resume

2026-12-24 21:42 UTC: 2026-12-24 21:42 UTC: plan pushed; rows recomputed (all medians, K/C 1.707, D1 hold; outside-frames after 2.78 not 2.7); code reads checked; most §Sources quotes are nowhere else in the repo (the page says they are in raw §8-9): checking them on the web. Next: findings.md in docs/queue/APP-RESOURCES-THEORY-REVIEW/ on the ledger, then done.
2026-12-24 21:39 UTC: claimed. Next: the brief.

## Result
