state: done
started: 2026-12-23 18:01 UTC
heartbeat: 2026-12-23 18:06 UTC
by: 8vu5RHv7
outputs: findings docs/queue/SHAPER-DROP-COUNT-REVIEW/findings.md; ready to merge claude/shaper-drop-count 713606600 (PR 767)

## Plan

Decides: whether PR 767 (`claude/shaper-drop-count` 713606600 into `claude/wt-start-window-read`) is ready to merge.
The queue file cites "§Reviews" but holds no such section: read as the standing review rules (a session that wrote none
of it, blind: re-derive before reading the writer's reasoning; blockers append FIX and FIX-REVIEW).
1. Kernel claim: re-read netem/tbf enqueue, drop accounting and `tbf_segment` at v6.8 myself; quote verbatim.
2. Rows: recompute from `lab/wt-start-mode/rows/300-40-run-6.jsonl` with my own script (sends per drop, quinn lost vs
   never-crossed, bytes per byte needed), before reading `shaper_drops.py`.
3. Diff read whole: every corrected number against (1)-(2); every page that quotes a drop count found by grep, not by the diff.
4. Code: `run.mjs` unit line, `shaper_drops.py` and its test run and mutated; comment budget.
5. Line-doc size step on the merged scratch tree. Findings in `docs/queue/SHAPER-DROP-COUNT-REVIEW/findings.md`.

## Resume

2026-12-23 18:05 UTC: Kernel source (v6.8) re-read, run 6 recomputed by own script, shaper_drops.py reproduced and mutated (4/4 killed), pages grepped: no blocker; two minors on read-time scope. Next: findings.md in the ledger, ledger done.
2026-12-23 18:01 UTC: claimed. Next: the brief.

## Result

PR 767 (`claude/shaper-drop-count` 713606600 into `claude/wt-start-window-read`): no blocker. Ready to merge: `claude/shaper-drop-count`, 713606600 (not merged, by the row).
- Kernel v6.8 re-read by this review: `tbf` passes a send under its 65 536 B `burst` whole to a byte FIFO that drops it whole and counts 1; netem counts the child's drop again; `Sent … pkt` counts segments. §18's quotes match.
- Run 6 recomputed with an independent script (measured, 60 visits, one cell): netem = tbf drops in all 60; quinn's lost at close ÷ drops 17.8–21.6; the server's UDP sends average 19 packets. shaper_drops.py reproduces its table exactly; 4 mutants each fail its test.
- Every page quoting a drop count was found by grep; all corrected; fast-link's 364 is a single count, not doubled.
- Minors m1–m4 (`docs/queue/SHAPER-DROP-COUNT-REVIEW/findings.md`): "≤ 24 a drop" assumes the counters were read at the page's end (unrecorded; next sample gives up to 25.2 in 11 plain visits), though quinn's lost count, independent of timing, gives ≤ 21.6; the 1.40/1.41 bytes ratios include ~2.2 MB sent after the page's end (1.34/1.37 at the end); line-doc pointer; the brief's "§Reviews" does not exist.
- Nothing was run; the whole gate not run here (the writer's container stopped at prerequisites; no CI on this branch).
Plain words: the fix is right. The test link counted each dropped bundle of about 20 packets as one, and the pages now say so. Two numbers lean slightly on when the counters were read; quinn's own loss count confirms them without that assumption.
