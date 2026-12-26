state: done
started: 2026-12-26 03:47 UTC
heartbeat: 2026-12-26 03:50 UTC
by: Wi7KvKj7
outputs: findings.md on claude/work-ledger 4795028d3; PR 955 ready to merge at b7ebe7a2f

## Plan

Blind review (FIX by mx8S6MCW, decision by DiXwutBA; this session Wi7KvKj7). Decided: whether B1, B2, m1-m4 are closed as findings.md asks, and nothing else changed.
Steps: (1) diff the page 4b061a6d6..f3b0c56d9 on the ledger and PR 955 a00a8d076..b7ebe7a2f; every hunk mapped to a finding, any other hunk is a finding.
(2) B1 recomputed: 2.1 MB x 8 / 5.5 Mbit/s; B2's DEEP18 figures re-read at stream-shape.md on the branch; m1 24.5 %; m2's quotes against findings' re-read.
(3) K1's new form: a refuting prediction stated and testable. (4) link check and line-doc size on the PR tip; gate --brief logged.
Ends "ready to merge: claude/controller-decision, <commit>" or fix rows appended to the queue file.

## Resume

2026-12-26 03:49 UTC: page diff 4b061a6d6..f3b0c56d9 and PR 955 a00a8d076..b7ebe7a2f read: every hunk maps to B1,B2,m1-m4; figures recomputed (3.05 s; AB/A inverses 2.6-3.7, 1.5-1.7; 8 of 12; Fig.6 187 pkts 21.8); quotes re-read at PR comment and gist. Next: link check, line-doc size on merge into controllers-by-spec, gate --brief, findings.md
2026-12-26 03:47 UTC: claimed. Next: the brief.

## Result

Blind review of CONTROLLER-DECISION-FIX: no blocker. Ready to merge: claude/controller-decision, b7ebe7a2f (PR 955, into claude/controllers-by-spec; not merged).
B1 (jump at 1 % = 16.8 Mb / 5.5 Mbit/s = 3.05 s), B2 (ranked streams under Cubic x1.057-1.081 on DEEP18; AB/A bbr jump 0.27-0.39, fill 0.59-0.67, recomputed from stream-shape.md), K1's deep-FIFO form with a refuting fill bound, m1-m4 all closed; every hunk maps to a finding.
2481 quotes re-read at the PR comment and its gist through a page fetch (summarised by a small model, so not raw text): match.
Merged scratch tree: link check 3 unresolved (all predate), transport line doc 12 282 of 12 288 bytes; gate stops at its WASM prerequisite; CI did not run (not a release-* PR). Docs-only change.
Minors n1-n3 for the gathering row (common-case wording, K1 jump bound, stale a00a8d076 pointer); CONTROLLER-RELEASE-DEFAULT should carry the 8-of-12 random-loss AB/A reading in "what gets worse".
No line doc updated: a review row with no output branch, and the transport line doc is 6 bytes under its limit.
Findings: docs/queue/CONTROLLER-DECISION-FIX-REVIEW/findings.md on claude/work-ledger 4795028d3.
Owner: merging PR 955 is yours; the recommendation (cubic-restart) stands on bbr's code defect and your exclusion, not on Cubic winning every cell.
