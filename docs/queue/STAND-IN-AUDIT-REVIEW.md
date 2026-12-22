state: done
started: 2026-12-22 14:38 UTC
heartbeat: 2026-12-22 14:43 UTC
by: JJ53r63g
outputs: claude/work-ledger a360a11bc, docs/queue/STAND-IN-AUDIT-REVIEW/findings.md

## Plan

Decided: whether STAND-IN-AUDIT's page (e071ad929) stands: each of its cases cites what it claims, the ranking follows its own
rule, and no case the brief covers is missing. A paper review: nothing is run (the audit ran nothing).
1. Read the brief and the page; check the page against the brief (scope: the decisions open and those the release rests on,
   defaults.md, transport/design.md, client/design.md, the last three queues; per case: what the stand-in lacks, whether theory
   turns the verdict, the cheapest real run; ranked; at most ten; no run).
2. For each case, open the cited source at the cited commit and check the quoted facts and numbers (verbatim or recomputed).
3. Sweep the three design files for a claim about the viewer or a real network resting on a stand-in that the page misses.
4. Check labels (theory/derived/measured) and the public-repo rule.
Outcome: no blocker -> "ready to merge" does not apply (a page on the ledger): the verdict is "stands" with minors; a blocker
(a wrong fact that moves a rank, a missing case that outranks one listed) -> a fix row and its review appended.

## Resume

2026-12-22 14:42 UTC: 2026-12-22 15:00 UTC: every quote and figure checked against its source (all hold); B1 the ranking breaks its own rule; m1-m5. Next: docs/queue/STAND-IN-AUDIT-REVIEW/findings.md, fix rows appended to docs/queue-measure-2026-12-22.md, then ledger.py done.
2026-12-22 14:38 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind paper review of `docs/queue/STAND-IN-AUDIT/page.md` at e071ad929; findings in `docs/queue/STAND-IN-AUDIT-REVIEW/findings.md` (a360a11bc). Nothing run.
Checked: every quote verbatim at its named commit or branch (all hold); F1 against `tuning.rs` (holds); F2 (holds); the derived data figures recomputed (hold); labels and the public-repo rule.
B1 (blocker): the ranking breaks the page's own rule ("first what ships as a default, then open decisions"): shipped defaults 5 (pacing) and 6 (`decoders`) sit below open decisions 2 to 4, so the plain-words top three is not the rule's.
m1: case 1's 1.6 GB counts Wi-Fi fills (mobile about 0.8 GB). m2: JUMP-WAIT quoted more strongly than its brief. m3: the native pack (decided on a cloud host) and `optimizeForLatency` missed, both unlikely to turn. m4: T2's `--initial-rtt-ms` half is not moot; F1 also hits transport-conclusions §9 item 3. m5: status-file sources unnamed in What was read.
STAND-IN-AUDIT-FIX and STAND-IN-AUDIT-FIX-REVIEW appended to `docs/queue-measure-2026-12-22.md`.
For the owner: the audit's facts are right; its order is not the one its own rule gives, and a short fix makes them agree.
