state: started
started: 2026-12-26 08:14 UTC
heartbeat: 2026-12-26 08:17 UTC
by: UtEW8wzr
outputs: (none yet)

## Plan

Decided: a blind review of PR 975 (`claude/controller-studies-gather` 68364e04b); nothing merged (the row says not merged).
Checks, simplest first:
1. Each of the ten PRs: the commit its last review named is an ancestor of the tip (git merge-base), and that commit's diff
   against its own base is present at the tip outside the line doc (per-file `git diff` of the PR's added lines).
2. Conflicts: re-merge each in a scratch tree, compare the conflicted files with the tip; 963's `CubicClassify` removal checked against #905.
3. Minors: each finding file's items read, each mapped to a commit or a one-line answer.
4. No default changed: diff tip vs the base 26597eb66 on server defaults (tuning, main.rs flags, config).
5. 958 and 959 heads not ancestors and their added lines absent.
6. `link_facts.py` vs `docs/queue/PHONE-SITTING-C.md` facts; its test run.
7. cargo test, CI run read by number; line doc size in a scratch merge onto the target.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 08:17 UTC: 08:40 ten PR tips = named review commits, all ancestors of 68364e04b; 958/959 not in; every added line present at each merge except 963's tuning.rs doc line (merged with #905's removal, right); minor commits read (numbers unchanged, reorder/end_rtt recomputed); ledger M1-M4 and link_facts.py read against PHONE-SITTING-C.md, consistent; next: tests, mutants, defaults diff, CI read, line doc size
2026-12-26 08:14 UTC: claimed. Next: the brief.

## Result
