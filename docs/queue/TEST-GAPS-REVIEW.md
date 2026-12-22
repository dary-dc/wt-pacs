state: started
started: 2026-12-22 03:19 UTC
heartbeat: 2026-12-22 03:23 UTC
by: QzWWoGyS
outputs: (none yet)

## Plan

Decides: whether PR 619 (claude/test-gaps 1a0b0fecf) and its page may merge into claude/release-v0, or which fix rows.
Checks, cheapest first: (1) the diff touches only tests and the line doc (nothing outside the brief); (2) each new test
passes on the product and fails on its mutant (C01-C04, C11, C12, S22), rerun here; (3) the survivors' rows recomputed
from rows.tsv/rows-stage2.tsv and the page's counts (70, 17, 9) match; (4) a sample of killed mutants redone (one per
area) and the equivalence claims (C35, S21) read; (5) the simpler form looked for in each test; comment budget.
Ends "ready to merge: claude/test-gaps, <commit>" or fix rows appended to the queue file.

## Resume

2026-12-22 03:23 UTC: 04:05 UTC: C35 and S21 equivalence agreed by reading; comment budget ok; CI's gate.yml does not run on PRs into claude/release-v0 (finding). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/TEST-GAPS-REVIEW/gate.log in /home/user/rv, then cargo test -p series-server default and telemetry
2026-12-22 03:23 UTC: 03:55 UTC: rerun: C01-C04, C11, C12 fail on new tests, pass on old; S22 test 10/10 product, 5/5 mutant fail; counts 70/53/17/8/9 recomputed from rows; sample I01, S03, C06 killed again. Next: read C35, S21, C18, C19 claims; comment budget; findings
2026-12-22 03:20 UTC: 03:35 UTC: diff read (tests + line doc only); C01-C04, C11, C12 rerun: new tests pass on 1a0b0fecf, fail on each mutant; base tests pass on each mutant. Next: S22 (cargo test -p series-server a_goodbye in /home/user/rv, worktree of claude/test-gaps), then sample of killed mutants, survivors' equivalence, findings
2026-12-22 03:19 UTC: claimed. Next: the brief.

## Result
