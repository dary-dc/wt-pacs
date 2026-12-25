state: done
started: 2026-12-25 02:18 UTC
heartbeat: 2026-12-25 02:21 UTC
by: nN6CX3CC
outputs: ledger 56ca235f9 (findings; RELEASE-REQUIRES-GATE appended); reviewed PR 849 at 850e867ae, not merged

## Resume

2026-12-25 02:18 UTC: claimed. Next: the brief.

## Result

There is no blocker. Ready to merge: `claude/gate-on-release-prs`, `850e867ae` (PR 849). It is not merged here. The findings are in `docs/queue/GATE-ON-RELEASE-PRS-REVIEW/findings.md` (ledger `56ca235f9`).
Rerun, measured through GitHub's API: the cancelled runs 51696467482 and 51696640317 are as stated. The README-only push started all three legs, which fits parts taken from the whole diff. Run 51697083194 failed product on attempt 1 and was green on attempt 2. The base's `gate.yml` lacks the trigger, yet the PR ran. README §5 agrees with the YAML. The procedure's sentence is on the ledger.
Copies, sampled: 14 of the 87 drawn with a seeded draw and recomputed at `2b7610d05`. All 14 match. `claude/release-gather-7` (01:52) came after the list and is PR 854, not a copy.
Paths left, from GitHub's docs and the API (nothing was pushed to test them): (1) `claude/release-v0` is unprotected and has no ruleset, so a PR merges with its gate red, pending or absent. (2) A `[skip ci]` head commit runs no gate at all; 3 commits in the release carry such a marker. (3) A direct push, or a merge on a base that has moved, is read only by the push run after it lands, and `image.yml` publishes alongside that run. Each of these existed before 849.
RELEASE-REQUIRES-GATE (the owner's) and its review are appended. Minors: m1, stale "push a `claude/release-*` copy" instructions (network-change §Merges, coordination.md:395, two briefs); m2, 17 PRs stacked on release-* bases; m3, copies.md is a snapshot.
For the owner: the change does what it says. A pull request into the release is now tested combined with the release. Nothing yet stops a merge when that test is red, skipped or missing. One repository setting fixes that: require the `gate-passed` check (PR 793) on `claude/release-v0`, as on `main`. Only you can make it.
