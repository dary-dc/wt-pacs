state: done
started: 2026-12-27 01:55 UTC
heartbeat: 2026-12-27 01:59 UTC
by: EEF9wQKL
outputs: docs/queue/OPEN-PRS-AFTER-GATHER-13-REVIEW/findings.md on claude/work-ledger; fix rows OPEN-PRS-AFTER-GATHER-13-FIX, -FIX-REVIEW

## Plan

Blind review (§Reviews) of `docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md`; the risk is a close that loses work.
1. Re-list open PRs by REST; any opened or moved since 00:35 named.
2. Rerun the ancestry test myself (not cmp.py's output): every "close once 999" head an ancestor of f85ee6319; every
   "close now" head an ancestor of release-v0, or its reason (content share, replaced by a merged PR, not adopted) checked.
3. Spot-check the content-share verdicts below 100% and every "replaced" against the replacing PR.
4. Lists: disjoint, cover all 400; each "keep" has a next step and an owner (the brief's words).
5. STUDY-PAGES-GATHER and its review appended as the brief asks; the two forgotten PRs against "a problem found gets its action".
Ends "ready to merge" (nothing to merge: a ledger table) or fix rows. Closes, deletes, merges nothing.

## Resume

2026-12-27 01:58 UTC: 02:20: ancestry rerun (45 close-999 all ancestors of f85ee6319; 54 close-now ancestors of release-v0, 106 by reason); 4 PRs opened since 00:35 (1043-1046), 8 moved; findings so far: close-now holds 739, 744, 775 ('close when #785 is decided', 785 open), 17 keeps with next 'none'. Next: write findings.
2026-12-27 01:57 UTC: 02:20: ancestry rerun (45 close-999 all ancestors of f85ee6319; 54 close-now ancestors of release-v0; 106 by reason); 4 new PRs since 00:35 (1043-1046), 8 moved; findings: close-now holds 3 'close when #785 is decided' (785 open), 17 keeps with next 'none'. Next: spot-check replaced, write findings.
2026-12-27 01:55 UTC: claimed. Next: the brief.

## Result

Done 12-27: fix rows, not ready. Findings: `docs/queue/OPEN-PRS-AFTER-GATHER-13-REVIEW/findings.md`, the rerun `anc.py`, `anc.json` (this branch).
Rerun (measured, git and REST in this container): all 45 "close once 999" heads are ancestors of `f85ee6319` (43 into release-v0, 950 and 955 by hand); 54 "close now" heads are ancestors of release-v0, 106 close on a stated reason; the lists are disjoint and cover the 400; 694 and 949's replacements hold; the fifteen study pages exist at their heads and are cited by gather 13.
B1: 739, 744, 775 are in "close now" with the step "close when #785 is decided"; 785 is open (T1). 703, same condition, is kept. `table.py` drops any condition after "close".
B2: seventeen "keep" lines have no next step and no owner (405, 408, 409, 436, 526, 857, 879, 880, 882, 884, 897, 900, 907, 925, 934, 967, 982); twelve are reviewed studies the release does not cite.
m1: PRs 1043 to 1046 opened and eight heads moved after the 00:35 snapshot. m2: the 999 list holds only for a merge commit. m3: 886 and 936 sent to "the next gather", which does not name them.
Appended: OPEN-PRS-AFTER-GATHER-13-FIX and its review. Line doc unchanged (a ledger review). Closed, deleted, merged nothing.
For the owner: the table is sound in method and nearly every verdict holds, but do not paste its "close now" list yet: three of its PRs were meant to wait for your controller choice, and seventeen kept PRs have no one named to act on them. A short fix row corrects both; the 45 closed by merging 999 are right as listed, if 999 is merged with a merge commit.
