state: started
started: 2026-12-22 03:19 UTC
heartbeat: 2026-12-22 03:20 UTC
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

2026-12-22 03:20 UTC: 03:35 UTC: diff read (tests + line doc only); C01-C04, C11, C12 rerun: new tests pass on 1a0b0fecf, fail on each mutant; base tests pass on each mutant. Next: S22 (cargo test -p series-server a_goodbye in /home/user/rv, worktree of claude/test-gaps), then sample of killed mutants, survivors' equivalence, findings
2026-12-22 03:19 UTC: claimed. Next: the brief.

## Result
