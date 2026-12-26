state: started
started: 2026-12-26 10:28 UTC
heartbeat: 2026-12-26 10:28 UTC
by: vmVnR3A2
outputs: (none yet)

## Plan

Decided: a blind review of `claude/disk-readers-runners` 9b56c6ddd (PR 942 into `claude/disk-readers`); no merge (row: "not merged").
1. Page pushed before the first counted run: the protocol commit `461b927e0` and the workflow commit against run 51859140962's head and start time.
2. Rows are what the page says: `rows.tsv` and `host.txt` per runner under `lab/disk-readers/rows/2026-12-25-runners/`, against the artifacts' file list.
3. Recompute the summary from `rows.tsv` on both hosts with a script of my own (not run.sh's summariser), every number of the dated Results.
4. The A/As' spread (the same-arm repeat) against every contrast judged: a contrast inside its A/A is a tie, never a win.
5. Claims inside the fixtures (forced misses, loopback, 4 vCPU runners, SATURATED as marked); no arm below its best.
6. The workflow by §CI machines (push trigger on its branch only, contents: read, pinned actions, no secret, no existing workflow changed).
7. Line-doc size step on a scratch merge onto `claude/disk-readers`.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-26 10:28 UTC: claimed. Next: the brief.

## Result
