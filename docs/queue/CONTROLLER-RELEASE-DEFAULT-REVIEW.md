state: done
started: 2026-12-26 03:55 UTC
heartbeat: 2026-12-26 03:59 UTC
by: FeBqRppC
outputs: findings.md on claude/work-ledger 8dde3efc5; PR 959 not ready (B1, B2)

## Resume

2026-12-26 03:55 UTC: 2026-12-26 03:55 UTC: claimed, read brief (§Reviews), diff of PR 959 acfda0d47 and CONTROLLER-DECISION-FIX(-REVIEW). Next: rerun server tests + mutants in /tmp/wt-review (git worktree add --detach /tmp/wt-review origin/claude/controller-release-default), write findings.md on ledger
2026-12-26 03:55 UTC: claimed. Next: the brief.

## Result

Blind review of PR 959 (claude/controller-release-default acfda0d47): two blockers, not ready to merge. Findings: docs/queue/CONTROLLER-RELEASE-DEFAULT-REVIEW/findings.md (ledger 8dde3efc5).
Reran: server tests green; mutant (#[default] back on Bbr) fails three tests (two lib, one bin; the PR says two).
B1: the PR began before CONTROLLER-DECISION-FIX landed, so "what gets worse" omits its DEEP18 cost (jump ~2.6-3.7x, fill after it ~1.5-1.7x, relay) and bbr ahead in 8 of 12 random-loss readings; says x1.06-1.12 for x1.06-1.08; defaults.md:35 keeps the retracted "on every measured cell"; cites the page before its fix.
B2: the ranked-ask test, now pinned to bbr, fails under cubic-restart 3 of 3 (28-31 of 48 fill streams begun; cubic and bbr pass), and still 5 of 5 (30-36) with 4 MiB relay buffers, so the PR's cause ("the loopback relay's buffer", trace not pushed) is not supported. The release default has no test that a ranked ask is sent at its rank.
m1 (three tests fail, not two), m2 (a rationale comment in the test).
Fix rows appended: CONTROLLER-RELEASE-DEFAULT-FIX and its review.
Limits: 4-core cloud container, loopback, behaviour only, no time quoted. No line doc touched: a review with no output branch. Gate not run (nothing changed in code); CI not read.
For the owner: the switch to Cubic itself is a one-line change and correct. But the PR's list of what gets worse was written before the decision's correction and leaves out that, behind a very deep buffer, a jump took about three times as long under Cubic. And one test showing that an urgent image is sent ahead of the background download fails under Cubic for a reason not yet shown. Both are fixed before you merge.
