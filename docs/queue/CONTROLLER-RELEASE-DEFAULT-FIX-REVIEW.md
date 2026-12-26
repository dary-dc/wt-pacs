state: done
started: 2026-12-26 04:16 UTC
heartbeat: 2026-12-26 04:22 UTC
by: sepn5Ur7
outputs: findings.md on claude/work-ledger 2516fc36b; PR 959 not ready (B1)

## Plan

Decided: blind review of PR 959 at `9a6a006bc` against B1, B2, m1, m2 of `CONTROLLER-RELEASE-DEFAULT-REVIEW/findings.md` and the fix brief; findings in `docs/queue/CONTROLLER-RELEASE-DEFAULT-FIX-REVIEW/findings.md`.
Simplest first: (1) B1, m1, m2 read in the diff and PR body against the decision page at `f3b0c56d9`. (2) B2 reran: the test on the default 5×; the paced relay removed (unpaced) on the default, red expected; the mutant (rank never set) red; `cargo test -p series-server`. (3) The pacing is a fixture change only: nothing in the product changed by it, and a 20 µs pace is not so slow that ranking is moot (the bound still bites: mutant red). (4) Rows of `rows.tsv` recomputed against the claims.
Rules out ready-to-merge: any claim not reproduced, a mutant that passes, a product file changed beyond the brief.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 04:20 UTC: reran at 9a6a006bc: cargo test green 2 of 3 (1 flake in a session-bound test), ranked test 5/5, mutant 3/3 red 48/48, unpaced 3/3 red 29-36; next: B1 docs and PR 959 body, findings.md
2026-12-26 04:17 UTC: plan pushed; next: cargo test -p series-server in /tmp/wt-review (worktree at 9a6a006bc), the ranked test 5x on the default, unpaced and mutant variants
2026-12-26 04:16 UTC: claimed. Next: the brief.

## Result

Blind review of PR 959 (`claude/controller-release-default` `9a6a006bc`): one blocker, not ready to merge. Findings: `docs/queue/CONTROLLER-RELEASE-DEFAULT-FIX-REVIEW/findings.md` on claude/work-ledger.
The fix's own claims hold (measured, behaviour; one 4-core cloud container, loopback): the ranked test on the default passes 5 of 5; the mutant (rank never set) fails 3 of 3, 48 of 48; the relay unpaced again fails 3 of 3 (29-36 of 48), so the fixture's unpaced relay is the cause; rows.tsv matches the evidence table; B1's 2.6-3.7x and 1.5-1.7x recomputed from the decision page (derived); m1, m2 closed; comment budget and line-doc size pass on the merged tree.
B1 (new): CI's gate (product) on 9a6a006bc is red: "LINK docs/transport/design.md:54: controllers.md -> missing docs/transport/controllers.md". That page is only in PR 955, unmerged. The gate stops there, so CI ran none of its later steps on this PR. Present since acfda0d47.
Minors: n1 "(one provisional)" dropped beside the 8 of 12; n2 a Generated-by footer in the PR body; n3 an unrelated test, one_session_past_the_bound_is_refused_on_either_carrier, failed 1 of 3 full-suite runs (passes alone 3 of 3).
Fix rows appended: CONTROLLER-RELEASE-DEFAULT-FIX-2 and its review. Gate here not run (no code changed by a review; the WASM prerequisite missing in this container); CI read.
For the owner, plainly: the switch to Cubic and the repaired test are right, and I could reproduce every claim the fix made. But the automatic check on the pull request fails because one design page links to a document that only exists in another, unmerged pull request. It is a one-line fix; once it is made and the check is green, this can go to you for the merge.
