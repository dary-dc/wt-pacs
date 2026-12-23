state: done
started: 2026-12-23 13:35 UTC
heartbeat: 2026-12-23 13:45 UTC
by: Cni7CvQK
outputs: claude/work-ledger 8aa3b316f docs/queue/GATHER-READY-2-REVIEW/findings.md; reviewed claude/release-gather-2 9b067f95b, PR 741

## Plan

Decided: nothing; this reads GATHER-READY-2's branch against its brief (§Reviews, code). Checks, simplest first:
1. Base: `claude/release-gather-2` starts at `19b9465fa`; every commit on it since is a merge of a PR's reviewed commit or a named files-only take.
2. Each PR in: its last review on the ledger says ready to merge at that commit, and the merge's second parent is that commit; none of 695/700/702/703 or other default-changing PRs in.
3. Merge resolutions: diff each merge against its parents where conflicts were resolved by hand (731 over 645 above all); mutant redone for the hand-composed part.
4. Nothing outside the brief: no default changed (server config, client defaults) by the diff `19b9465fa..9b067f95b` outside the PRs' own.
5. Rerun: server tests, gate --quick (container limits named), CI run read; line-doc size.
6. The list: every left-out PR named with its question, owner choices one plain line each.
Ends "ready to merge: branch, commit" or fix rows; not merged.

## Resume

2026-12-23 13:44 UTC: 14:35: server tests 163 + 182 (lab-levers) pass; 689 lever mutant caught; 731 mutant caught; local gate --quick stops at WASM prerequisite; next: client node tests, findings, result
2026-12-23 13:39 UTC: 14:15: gate.sh keeps every base run; CI tip green (product), lab green 14c1f04c3, native green 420fa4104 (no native path since); gate --quick running locally in /tmp/claude-0/g2; next 689/685/690 defaults, list accuracy (736 already in base; 730, 740 ready after cut)
2026-12-23 13:38 UTC: 14:05: merges = auto-merge except named conflict files; 731 composition read, paint check held, mutant (drop cached reset) caught; next: gate.sh steps vs base and 676, 689 flags, defaults, server tests, gate --quick
2026-12-23 13:37 UTC: 13:50: plan pushed; read: 31 merges + 4 file takes match list and reviewed commits, PR heads equal; next: per-merge diff vs PR's own diff (git diff PR-base..PR vs merge^1..merge), 731 composition mutant, defaults, gate --quick
2026-12-23 13:35 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: a blind review of `claude/release-gather-2` at `9b067f95b` (draft PR 741 into `claude/release-v0`). No blocker. **Ready to merge: claude/release-gather-2, 9b067f95b.** Not merged. Findings: `docs/queue/GATHER-READY-2-REVIEW/findings.md` (ledger `8aa3b316f`).
Holds:
- The branch starts at `19b9465fa`. Every merge's second parent is the PR's head and its last reviewed-ready commit, and no left-out PR is an ancestor of the tip.
- Redone with `git merge-tree`, each merge differs from the automatic merge only in its conflicted files, plus 731's named composition. That composition is correct: the paint check holds on headless Chromium, and its mutant fails it. Every run line of the base's gate is kept.
- 689's lab flags reach only `lab-levers` builds, and its mutant fails its test. The file takes bring only `docs/` and `lab/`.
- Server tests pass here: 163, and 182 with `lab-levers`. The local gate --quick stops at its WASM prerequisite. CI is green: product on the tip, lab on `14c1f04c3`, native on `420fa4104`.
Minors, for the row that gathers them (no fix row):
- m1: the list offers 736 as a choice, but the base already retries a failed first dial (PR 681), and with 725 it tries six times.
- m2: 730 and 740 became ready after the 12:55 cut. 730's line is stale and 740 is not named.
- m3: 676's line omits that the nightly schedule is removed, and 709 is a lab tool, not evidence.
- n1: the PR body has a Generated-by line, and nine single-branch workflows come in while one was removed.
Fixtures and limits: git objects, the ledger, the GitHub API and one cloud container. There was no WASM build and no lab host or phone.
For the owner, in plain words: the gathered branch is put together correctly. Every change in it is the version that was reviewed, its one hand-made combination works and is tested, and CI is green. One line of the list asks you to decide whether a failed first connection is retried, but the release already does that (six tries), so there is nothing left to choose there.
