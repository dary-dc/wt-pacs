state: done
started: 2026-12-22 01:59 UTC
heartbeat: 2026-12-22 02:02 UTC
by: TVrWC2Ra
outputs: findings in docs/queue/ROOTLESS-PUBLISH-DROPS-REVIEW/findings.md (claude/work-ledger 6a3e52d6c); PR 608 reviewed, not merged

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

done 2026-12-22: blind review of claude/rootless-publish 110ba2809 (draft PR 608). Ready to merge: claude/rootless-publish, 110ba2809. No blocker.
Checked: protocol 2c1f3589b and amendment 1fc1dd538 pushed before counted run 50935241662 (00:28); committed rows byte-identical to the run's artifact; every number on the page recomputed independently (recompute.py); CI rules of the queue file kept; nothing outside the brief changed, comment budget ok.
M1 (procedure): the protocol was pre-registered by the session that ran it, against network-mode.md §6 and CLAUDE.md; not blocking, the deciding rule (A: any tap drop) is §6's own, from a7a6e2d02.
M2 (scope): the verdict and design.md's Decided/T7 lines omit pasta 2024-02-20 and podman 4.9.3; the losing rootless arm was not re-checked on a current passt; not blocking, the decision keeps host networking.
m1 wrong datagram range for bbr on wifi (16 275-16 305, not 19 073-19 081); m2 server.log is an error line; m3 --cpus/nofile never tried alone; m4 Gbit/s range unlabelled derived, top 2.98.
Gate: --quick --no-browser stops at the WASM prerequisite here, as for the writer; no CI check on 110ba2809; no product code changed.
Findings: docs/queue/ROOTLESS-PUBLISH-DROPS-REVIEW/findings.md on claude/work-ledger (6a3e52d6c). Not merged (the row's output says so).
Owner: no decision needed.
