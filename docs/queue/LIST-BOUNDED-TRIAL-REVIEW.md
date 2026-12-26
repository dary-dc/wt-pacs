state: started
started: 2026-12-26 11:41 UTC
heartbeat: 2026-12-26 11:47 UTC
by: Y6pB8ng4
outputs: (none yet)

## Plan

Blind (by: pvQt9vJx wrote the trial), §Reviews, against `claude/list-bounded` 359e7e706 (PR 891), not merged.
1. Page before rows: the commit of `docs/design/evidence/list-with-a-bound.md` §5 (and its amendment for R, LR) against the
   first counted row's commit, set by set.
2. Rows what the page says: counts per arm, cell, link, round; voids and left-out visits named.
3. Recompute §8/§9's table and deciding ratios from the raw rows with a script of my own, not `bounded.py`; then diff
   against `bounded.py`'s output.
4. The test page's code (`lab/want-message/`, page keys, downloader): any cost charged to one arm only.
5. Claims inside the fixtures (one container, userspace relay, no loss, padded frames); any arm below its best.
6. Code: rerun the lab levers' unit tests, redo two mutants; nothing outside the brief changed.
Ends "ready to merge: branch, commit" or fix rows (a blocker appends FIX and FIX-REVIEW).

## Resume

2026-12-26 11:47 UTC: 12:50 findings written (B1 the rig's lab-levers load by key; M1 B is A4+bound; M2 frame-session product path; m1-m3); next: append LIST-BOUNDED-TRIAL-FIX and its review, LIST-GESTURES-TRIAL's need, push, done.
2026-12-26 11:44 UTC: 12:25 steps 1-5 read: page before rows (yes), table and ratios recomputed by my own script (match), one cost found charged by key (the lab levers' load: every arm without a page key has the earlier first picture, 3 sets), B built as A4+bound not A*+bound, x on SMALL misstated. Next: lab levers' tests rerun and two mutants (server, cargo test --features lab-levers), then findings.md.
2026-12-26 11:41 UTC: claimed. Next: the brief.

## Result
