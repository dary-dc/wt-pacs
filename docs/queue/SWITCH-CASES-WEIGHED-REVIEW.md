state: done
started: 2026-12-23 16:46 UTC
heartbeat: 2026-12-23 16:49 UTC
by: Di9VYuwz
outputs: claude/work-ledger docs/queue/SWITCH-CASES-WEIGHED-REVIEW/findings.md; reviewed claude/switch-cases da8ba198b, PR 762

## Resume

2026-12-23 16:46 UTC: Reading PR 762 (claude/switch-cases da8ba198b) in /tmp/wt-rev; next: rerun switch_cases.py and §5 flips, check sources, findings in docs/queue/SWITCH-CASES-WEIGHED-REVIEW/findings.md on the ledger
2026-12-23 16:46 UTC: claimed. Next: the brief.

## Result

Done, blind review of PR 762 (claude/switch-cases at da8ba198b, into claude/native-first-version): no blocker.
Ready to merge: claude/switch-cases, da8ba198b (not merged here; the coordinator merges).
Rechecked: switch_cases.py reproduces every printed line of §4 and every §5 figure; RFC 9308, 9000 and 6877 quotes verbatim with matching hashes; the repository facts as quoted; the model matches SD §1 and §4; a scratch merge is clean, line docs within size, comment budget ok. APNIC, ISOC, Apple and TN2277 quotes not fetched.
M1 (major, not a blocker): design.md now says the order is open in §First version but §Open item 2 still says "For the first version, re-dial" and the decision stays in §Decided; the order belongs in §Open.
m1 to m6: 1.16 s should be 1.18 s; the 0.1 s crossover is near 8.7 Mbit/s, not 8; the 2.53/h switch rate is, per a secondary index of the paper, 1.37 to 3.88/h by user kind and counts manual switches; the advocates read a pushed draft; each order at its best (SD §4) still ties; the default +0.000 s is a cancellation at the band's midpoint. None moves the verdict.
For the gathering row: docs/queue/SWITCH-CASES-WEIGHED-REVIEW/findings.md.
In plain words: the page holds up; its numbers rerun the same and its conclusion, a tie between the two orders, stands. Two small numbers are slightly off and the design page should list the order under Open instead of saying "re-dial first" in one place and "open" in another.
