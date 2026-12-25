state: done
started: 2026-12-25 15:18 UTC
heartbeat: 2026-12-25 15:36 UTC
by: VetqkXs8
outputs: review of claude/release-gather-7 d6cd8154b (PR 854); findings docs/queue/RELEASE-GATHER-7-ON-TIP-REVIEW/findings.md; ledger ccfbd3b8d

## Plan

Decided: a blind review of `claude/release-gather-7` at `d6cd8154b` (merge `661fb8bd0`, fix `271730d14`, line doc); no code change here.
1. Each conflicted file: `git diff` of the merge against each parent, line by line; the resolution is the union both meant, nothing dropped, nothing new.
2. Files merged clean but broken by the union (view-worker.test.mjs, the server tests): read the change against both parents.
3. Rerun the client tests that touch them and the server tests; redo 805's, 861's and 798's mutants named in the merge.
4. CI on the tip: read each check run; the red `gate (product)` on `d6cd8154b` is BOTH-DOWN-FLAKE's, already queued: judged, not refixed.
5. Nothing outside the brief changed: the merge's diff against a plain `git merge-tree` of the parents is only the named resolutions.
6. Line docs within the gate's size on the tree merged onto the release.
Ends "ready to merge: claude/release-gather-7, <commit>" or fix rows with their reviews.

## Resume

2026-12-25 15:23 UTC: Server mutant (exact read never) fails 4 of 5 as named; merge touches only the 6 conflicts + view-worker.test; line docs within size. CI on d6cd8154b red: gate (product) the BOTH-DOWN-FLAKE test, present on both parents. Running downloader.test 30x interleaved tip vs release (scratchpad loop.sh). Next: findings, verdict.
2026-12-25 15:21 UTC: Conflicts read against both parents (union, nothing new); client tests green; 798's two and 861/805's four mutants fail as named; 5 exact-file server tests green. Next: the server mutant, CI on d6cd8154b, line-doc size on the merged tree.
2026-12-25 15:18 UTC: plan pushed. Next: conflicts against both parents (git diff 661fb8bd0^1/^2), tests and mutants, CI on d6cd8154b.
2026-12-25 15:18 UTC: claimed. Next: the brief.

## Result

No blocker. The six conflicts were checked against both parents line by line: each is the union of what both sides meant, and the merge changes nothing beyond them and 798's test, which was moved onto 861's single session (`findings.md`).
Tests green here. The seven named mutants were redone and each one fails (798 ×2, 861 ×2, 805 ×2, the server's exact read). Line docs are within size.
CI on `d6cd8154b` is red only in `gate (product)`, on `bothDownRemembersNothing`. That test is on both parents, and the same code was green at `271730d14`. BOTH-DOWN-FLAKE owns it.
Measured in a cloud container, behaviour only: 30 runs each, interleaved. The release went red 0 times, the tip once, in a second test with the same decoder 10 s timeout. That is too few to tell them apart. The second test is added to BOTH-DOWN-FLAKE's brief.
Minors m1–m4 (wording in the line docs, and one stale design name that was already on the release) are left for the closing gather.
No line doc was updated: this review has no branch of its own.
ready to merge: claude/release-gather-7, d6cd8154b (owed first: a green gate on it, from a re-run of the failed job or after BOTH-DOWN-FLAKE's fix)
For the owner: this merge joins the release, which now has one connection for a series and its exact copy, with the gather's break reporting. The reporting survived the join: one dropped connection still gives the page one break. The only red mark is an old test that sometimes waits on a real 10-second timer and fails at random. It fails the same way on the release without this merge, and a row is already queued to fix it.
