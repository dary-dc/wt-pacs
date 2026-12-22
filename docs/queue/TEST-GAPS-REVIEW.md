state: done
started: 2026-12-22 03:19 UTC
heartbeat: 2026-12-22 03:36 UTC
by: QzWWoGyS
outputs: docs/queue/TEST-GAPS-REVIEW/findings.md; ready to merge claude/test-gaps 1a0b0fecf (PR 619)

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

Blind review of TEST-GAPS: no blocker. ready to merge: claude/test-gaps, 1a0b0fecf (draft PR 619 into claude/release-v0, base aa8e4958e, still its tip).
Diff is tests only (decoder, dial-link, the server's mod tests) and one line-doc row; no product code.
Mutants redone from mutants.py: C01-C04, C11, C12 fail the new tests and pass the base's; S22's test 10/10 on the product, 5/5 failing on the mutant. Sample of killed ones (I01, S03, C06) killed again. 70/53/17/8/9 recomputed from the rows. C35 and S21 equivalent, agreed by reading.
Gate not runnable here (no transport WASM pkg; wasm-pack and the wasm32 target absent, building them is an install); ran the 28 node unit tests, series-server default (168) and telemetry (173), comment budget, link check: all green.
m1: the page says CI runs the gate's later steps on the PR; gate.yml does not run on PRs into claude/release-v0, only on the push after merge. m2: C18, C19 untracked. docs/queue/TEST-GAPS-REVIEW/findings.md.
For the owner: the new tests do what the page says: each one fails when its planted fault is put back and passes on the real code, and nothing but tests changed. It can be merged; CI will first run the full gate on it after the merge, not before.
