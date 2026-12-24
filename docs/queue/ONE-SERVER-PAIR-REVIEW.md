state: done
started: 2026-12-24 05:46 UTC
heartbeat: 2026-12-24 06:08 UTC
by: gvcjFZAJ
outputs: claude/one-server-pair, e9e576fbf, PR 811 (reviewed, ready to merge after M1); CI branches claude/release-one-server-pair, claude/release-one-server-pair-mutant

## Plan

Blind code review (§Reviews) of PR 811, `claude/one-server-pair` e9e576fbf, against ONE-SERVER-PAIR's brief and
`docs/proposals/next-simplifications.md` §3 item 3 form (a) with SIMPLIFY-SEARCH-12-24-FIX-REVIEW n1–n3.
1. Diff against its merge base with `claude/release-v0`: every removal the brief names, nothing outside it.
2. Rerun the claims: compose_test, runner_test, arms/path-stats/server_start tests, comment budget, the `git grep`.
3. Redo the mutants (exact back, pair accepted, --remove-orphans dropped, the path-stats branch).
4. Readers left: any `exact`/`pair` reference the worker missed (docs, README, CI workflows, lab scripts).
5. What could not run here (nginx, Docker): check_equivalence --local, R5's nginx arm; try what is possible, name the rest.
6. The simpler form looked for. Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-24 06:03 UTC: CI run 51521301953 on e9e576fbf (claude/release-one-server-pair): deploy job's check_equivalence green (21 paths, 26 hidden, one-origin CSP); product gate red only on release.md 12905 B; mutant 5cc5339b4 (template /wt/<id>/ location removed) pushed to claude/release-one-server-pair-mutant, next: read its deploy job, write findings, done
2026-12-24 05:51 UTC: diff read, local tests rerun and mutants redone (one survives: deploy.sh pair alone); release.md 12905 B over 12288; pushed e9e576fbf to claude/release-one-server-pair for CI's gate; next: read that run (gh api actions/runs?branch=claude/release-one-server-pair), write findings
2026-12-24 05:46 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/one-server-pair, e9e576fbf (PR 811), once M1's trim lands.
Checked (run): the diff against the page's list, nothing outside the brief, server-start.sh untouched; compose/runner/arms/ceiling/h3/server_start/entrypoint tests and the comment budget pass; git grep for the removed names empty.
CI (run): e9e576fbf pushed as claude/release-one-server-pair, run 51521301953: deploy green, check_equivalence "equivalent on 21 paths, 26 hidden", both ids' metadata and transport served, the CSP naming one server; lab and native green; product red at the line-doc step only (M1).
Mutants redone, each killed: exact back (compose.yml, compose.host.yml), --remove-orphans dropped, extra words, path-stats' branch, and the template's /wt/<id>/ location removed (5cc5339b4 on claude/release-one-server-pair-mutant, run 51522992186: NOT equivalent).
M1: docs/lines/release.md 12 905 bytes, over 12 288 (release-v0's is 12 280); the line-doc minor this file gathers, but the merged tree's gate is red until it is trimmed ~620 bytes.
m1: runner_test refuses `pair a b` only by its word count; `pair` alone put back in the mode regex survives; add ["pair"] at runner_test.py:396.
m2: R5's nginx arm (n1) right by reading, not run (no nginx or R5 fixtures here); owed at R5's next run. n1, n2 wording and a test nit.
Findings: docs/queue/ONE-SERVER-PAIR-REVIEW/findings.md. No line doc changed: the release line doc is over its size and the output branch is not this row's.
For the owner, in plain words: the change removes the second server the deploy started only to serve a pair's lossless copy; the one server already serves both series by name under EVERY_SERIES, and CI's web-image check confirms the page finds both series' files and its security policy names one server. Before merging, the release line doc needs about 620 bytes cut, or the gate stays red.
