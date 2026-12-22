state: started
started: 2026-12-22 01:59 UTC
heartbeat: 2026-12-22 02:02 UTC
by: TVrWC2Ra
outputs: (none yet)

## Plan

Decided: a blind review of claude/rootless-publish 110ba2809 (PR 608) by §Reviews of queue-measure-2026-12-22.md; nothing is rerun on a runner unless a check needs it.
Checks, simplest first: (1) the page's pre-registration commit precedes the first counted run (git log order, workflow run's head_sha and created time);
(2) the rows in lab/network-mode/rows/counted/ are the arms, counts and fields the page names; (3) recompute every number the Result and the page quote
from the raw rows with an independent script; (4) the claim stays inside the fixtures (runner, veth+netem, synthetic series) and design.md T7 says no more;
(5) any arm below its best (pasta options, GSO, buffer sizes, server/client settings identical across arms); (6) the harness and workflow obey the file's
CI rules (own branch trigger, contents: read, actions pinned, no secret); (7) nothing outside the brief changed (diff against claude/release-v0), comment budget.
Ends "ready to merge: claude/rootless-publish, <commit>" or fix rows (ROOTLESS-PUBLISH-DROPS-FIX and its review) appended to the queue file.
Findings go to docs/queue/ROOTLESS-PUBLISH-DROPS-REVIEW/findings.md on claude/work-ledger.

## Resume

2026-12-22 02:02 UTC: 2026-12-22 02:25 UTC: checks 1-7 done (rows = artifact byte for byte, every number recomputed, gate --quick stops at the WASM prerequisite here). Next: findings.md in docs/queue/ROOTLESS-PUBLISH-DROPS-REVIEW/, then ledger done.
2026-12-22 01:59 UTC: claimed. Next: the brief.

## Result
