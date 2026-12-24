state: done
started: 2026-12-24 21:39 UTC
heartbeat: 2026-12-24 21:44 UTC
by: asUHr88o
outputs: claude/work-ledger, e37078135, docs/queue/APP-RESOURCES-THEORY-REVIEW/findings.md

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

Blind review of docs/app/evidence/resources-by-route.md (claude/app-resources-theory 94bb98bb9, PR 832); not merged, as the brief says.
Holds (derived from the committed samples): every per-process median of §1-§2; K/C PSS 1.98 x peak, 1.56 x after, 4.1 x outside frames; D1 exact (Compose 207 and 219 ticks in rounds 1 and 5's first sample, Chrome 99 in round 2; K/C 1.707 (1.649-1.802)); D2 and D3 read in the code; the code reads (VIEW_MEMORY, decoders, quiet(), DEPTH, quinn's 15 MiB); 14 of the sources fetched 2026-12-24, all verbatim.
B1: R1's rule-out bound (over 6 x or 600 MiB) does not follow from its derivation (410.2 + 131.6 = 541.8 MiB, 5.4 x) and leaves 5-6 x neither predicted nor refuting.
M1: dbts_a1's coded size is 34 MB in switch-designs.md, 67.8 MB in docs/av1/snr-preview.md §3; the page uses one source for dbts_a1, the other for dbts_b1 (the cache, ring and residual rows move with it). M2: most quotes are not in the raw sources file the page names. M3: R3 contradicts itself, 2.2 x underived. m1-m5 (2.78 not 2.7; 1.2-1.8 against 1.3-2.0; 10.6 not 10.4; ~79 and ~99 are lower bounds; 405.4 against 410.2).
Action: APP-RESOURCES-THEORY-FIX and its review appended (docs/queue-measure-2026-12-22.md). Findings: docs/queue/APP-RESOURCES-THEORY-REVIEW/findings.md.
Fixtures and limits: one series, one emulator run (unreviewed), no phone or iOS number; nothing built or run here. No line doc written: the row has no output branch of its own.
For the owner: the page's account of where the memory goes checks out against the emulator's rows: the extra cost is the web engine, not our decoders. What doesn't hold yet is the line it draws for a phone: the number at which the page would be ruled out isn't what its own arithmetic gives, and the series' size on the wire comes from two of our pages that disagree. Both are corrections to the page, not new runs.
