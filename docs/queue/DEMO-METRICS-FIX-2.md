state: started
started: 2026-12-02 20:26 UTC
heartbeat: 2026-12-02 20:44 UTC
by: T3WTnoN4
outputs: claude/demo-metrics (PR 470)
## Resume
Found at claim: claude/demo-metrics already held two merges of the release, 2d4aaa492 (f939a78bf, PR 466) and
cf3661519 (d5def12b7, PR 472), pushed 20:07 and 20:23 UTC by a session with no ledger claim. Read: the resolution keeps
metrics() on ViewWorker -> CALLS.metrics -> controller.metrics() only; check.mjs has no --view. Kept, not redone.
Done: feecb3cd4 fill.sh page arm and --view dropped; mutants 9 of 9 + review 4 of 5 (5th equivalent) + 2 of 2 browser mutants of the view-worker path (mutants.txt); full gate green on feecb3cd4 (gate.log, docker rebuild ran). Next: timing in ../dm against ../tip (d5def12b7).
(gate done.) Timing running (started ~21:20 UTC): cd ../dm; lab/demo-metrics/fill.sh ../tip 200 48 > fill-fix2-worker48.tsv; WINDOW=v0 ... 200 16 > fill-fix2-v0.tsv; then summary.py each, push rows to lab/demo-metrics/rows/ on the branch, PR 470 body, line doc, finish.
WINDOW=v0 against a checkout of origin/claude/eval-release: lab/demo-metrics/fill.sh ../tip 200 N > rows.
## Result
