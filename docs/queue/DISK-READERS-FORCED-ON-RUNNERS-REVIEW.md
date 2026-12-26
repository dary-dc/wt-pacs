state: done
started: 2026-12-26 10:28 UTC
heartbeat: 2026-12-26 10:32 UTC
by: vmVnR3A2
outputs: docs/queue/DISK-READERS-FORCED-ON-RUNNERS-REVIEW/findings.md; fix row DISK-READERS-RUNNERS-THREADS-FIX; PR 942 not merged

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

Done 12-26. Blind review of `claude/disk-readers-runners` 9b56c6ddd (draft PR 942 into `claude/disk-readers`); not merged. Findings: `docs/queue/DISK-READERS-FORCED-ON-RUNNERS-REVIEW/findings.md`, with the review's own recompute scripts.
Holds: protocol `461b927e0` (12-22) precedes the counted run 51859140962 on `834a3c208`, whose only code change is the workflow (§CI machines met); 84 rows a host, none left out, seeded interleaving; every CPU, use and wait number of §Results 2026-12-25 recomputes from `rows.tsv`; every contrast a tie against its A/A (nearest: arm64 s1 ring vs pool one slot, CPU -4.2 %, 6/6 signs, against 4.5-6.5 %); s16 SATURATED right (0.91-0.97 every row).
B1: the threads bullet quotes medians of two-mode rows (x64 A3 "29" where rounds were 4/55/5/53/50/8) and says arm64's one-slot pool arms stay at 3-4, but 4 of their 18 s16 rows held 17-18; the pool's own A/A spans -83 to +467 % on threads. The ring is at most 4 in every row, so the direction holds and is stronger than written. Fix row DISK-READERS-RUNNERS-THREADS-FIX and its review appended (words only).
Minors: m1 summary.py's p90 of 6 is the 5th value (name it); m2 "cells took 32-36 s" is all 84 together; n1 a line-doc trim outside the row.
Line-doc size step green; full gate not run (workflow, rows, docs only; CI gate does not run into `claude/disk-readers`). No output branch, so no line doc updated by this row.
For the owner: the numbers in the runners' report check out, and the ring and the thread pool really do cost the same CPU. One sentence about threads was wrong in a way that undersold the ring: on ARM the pool did sometimes jump to 17-18 threads, the ring never above 4. A small wording fix is queued.
