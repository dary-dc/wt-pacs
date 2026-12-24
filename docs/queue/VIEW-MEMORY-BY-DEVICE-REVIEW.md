state: done
started: 2026-12-24 03:21 UTC
heartbeat: 2026-12-24 03:26 UTC
by: s4WM9jAX
outputs: findings at claude/work-ledger 3532bbf68; reviewed claude/view-memory-by-device 2de315702 (PR 801), not merged

## Plan

Blind review (§Reviews, measurement) of PR 801, `claude/view-memory-by-device` at 2de315702, against VIEW-MEMORY-BY-DEVICE's brief.
1. Pre-registration: 827e9a812's push time against the first counted row's time; rows match the protocol (cells, rounds, order seeded).
2. Recompute every number in §2–§3 from `lab/view-memory/rows/rows.jsonl` with my own script, not `summary.py`.
3. Sources (§1): spot-check the quoted lines against the official pages (deviceMemory, measureUserAgentSpecificMemory, wasDiscarded, iOS os_proc_available_memory, Android onTrimMemory).
4. Claims inside the fixtures (container, no GPU, headless, one series); is any arm below its best (e.g. the 1 GiB cell dying at 64 MiB: the 430 MiB baseline, the load's share).
5. The brief's five parts each answered; the old page's "freed only at a collection" re-checked; VIEW-MEMORY-REPORT's fields right.
6. Rerun a slice of the rig if the container allows, interleaved.
Ends "ready to merge: branch, commit" (not merged) or fix rows appended with their review.

## Resume

2026-12-24 03:24 UTC: 03:50: pre-registration holds (827e9a812 pushed 02:24:36, first row 02:46:08, rig and §0 unchanged after); table recomputed from rows (all cells match); next: the formula 430+1.08x, cine add 130-350, P3's 'no exception' scope, §5 fields' timing, then findings
2026-12-24 03:21 UTC: claimed. Next: the brief.

## Result

Blind review of PR 801 (`claude/view-memory-by-device` at 2de315702, `docs/client/evidence/memory-window-by-device.md`): no blocker. Ready to merge: claude/view-memory-by-device, 2de315702 (not merged, §Merges).
Pre-registered: 827e9a812 pushed 02:24:36Z, first counted row 02:46:08Z; §0 and the rig unchanged after. 60 rows, 20 cells × 3 rounds in order.mjs's order.
Recomputed from the rows with an independent script (docs/queue/VIEW-MEMORY-BY-DEVICE-REVIEW/recompute.py): every cell of §3's table matches; 33 of 33 deaths are OOM kills. Links: the same 3 unresolved as release-v0 8d8f81d40; comment budget and line-doc size pass.
M1: brief part 2 measured for the whole tab, not split (the renderer's 286–400 MiB outside the view worker; no one-downloader arm); the decision does not move on it, one clause owed.
M2: §5's measureUserAgentSpecificMemory() "at the load's end" resolves at a GC up to 20 s later, after the hidden-time beacon: VIEW-MEMORY-REPORT should take it at rest after the fill and send the latest resolved total.
Minors m1–m5 for the minors row: the 430 + 1.08× formula under-reads by 58–81 MiB; a cine adds 130–350, not 130–330 (also in design.md and what-a-view-asks-for.md); "no exception" is unobserved (the rig hears only `failed`); §7's 1.1 GB is derived; Android API 38's per-app trim levels dropped from §1.
Findings: docs/queue/VIEW-MEMORY-BY-DEVICE-REVIEW/findings.md. Fixtures: one container, headless Chromium, software GL, one series (dbts_b_max); Apple's os_proc_available_memory page not re-fetched.
Owner: the study holds; its advice stands (keep 256 MiB, run the phone check, add the report fields with the memory total taken earlier in the visit).
