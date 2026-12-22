state: done
started: 2026-12-22 15:46 UTC
heartbeat: 2026-12-22 15:51 UTC
by: 71NVR2UH
outputs: docs/queue/WASTE-DISK-REVIEW/findings.md (ledger a9c2ff3ae); reviewed claude/waste-disk b11678b9c; no PR

## Plan

Blind review of WASTE-DISK (by KeYwgSXH; this session wrote none of it), by §Reviews of `docs/queue-measure-2026-12-22.md`.
Decides: whether the page's table and its waste/needed verdicts stand, and whether GOODBYE-ENDS-FILL is the right fix row.
1. Page before rows: page commit c40cae002 (ledger) vs the first rows commit on `claude/waste-disk` (commit times, and the
   page text at c40cae002 vs the Result's claims: predictions not edited after the rows).
2. Rows are what the page says: fixtures, cells, rounds, seeded order, misses reported.
3. Recompute every number in the table from `lab/waste-disk/rows.jsonl` with a script of my own.
4. Claims inside fixtures; theory floor checked against the bundle layout in code; each ratio > 1.2 traced to the
   function named; any arm below its best (e.g. the forced-miss lever, a reader the product can pick left out).
5. Code: the harness only (lab/); nothing outside the brief changed on the branch.
6. Rerun a cell here if the build allows, interleaved, to check counts reproduce.
Ends "ready to merge: branch, commit" or fix rows appended. Not merged (row says so).

## Resume

2026-12-22 15:47 UTC: page at c40cae002 pushed 15:36:26, rows 15:38:25 (GitHub activity); page above §Result unchanged since; every table number recomputed from rows.jsonl and holds; forward/steps code claim confirmed. Next: rebuild at b11678b9c in /tmp/wd (cargo build --release -p series-server -p pack-series --features series-server/lab-levers; client/transport/ts/build.sh) and rerun the stop cells to check the late reads reproduce; then findings.
2026-12-22 15:46 UTC: claimed. Next: the brief.

## Result

Blind review of WASTE-DISK, done 2026-12-22: no blocker, not merged; ready to merge: claude/waste-disk, b11678b9c.
Page c40cae002 reached the ledger 15:36:26 UTC, before the first rows (15:38:25, GitHub's push log); its decision,
floor, predictions and limits are unchanged since. Every number on the page recomputed from its rows by a script of
my own. The code claim read and confirmed (`forward` drops the goodbye; `steps` reads a closed channel as no ask).
Rerun here at b11678b9c (same harness, 3 rounds, 4-vCPU container, loopback, synthetic s164k and s2500k, WebSocket,
one session at a time, counted not timed): open, fill, scroll and jump give the original's counts; stop reads on after
the close, 1–46 frames (s164k) and 2–5 (s2500k), ratio up to 2.17: the waste reproduces. GOODBYE-ENDS-FILL is the right
fix row. Minor: m1 the before-close range is 0–28 in the page's own 5 s rows, not 0–7; m2 jump's advice count varies;
m3 traces not kept; m4 thread hops, allocations and the ring reader not counted; n1 the gate stopped at its
prerequisites, a result line in a line doc. docs/queue/WASTE-DISK-REVIEW/findings.md, raw rerun rows beside it.
In plain words: the study is sound and reproduces; the one real waste (a reader leaving mid-fill over the WebSocket
still costs tens of frames of disk and network) is real, and its queued one-line fix is the next step.
