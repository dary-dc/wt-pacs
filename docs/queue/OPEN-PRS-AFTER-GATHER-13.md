state: started
started: 2026-12-27 00:32 UTC
heartbeat: 2026-12-27 00:42 UTC
by: 1MFWdwwH
outputs: (none yet)

## Plan

Decides which open PRs one word of the owner closes once PR 999 (gather 13, `claude/release-gather-13` f85ee6319) is merged.
1. List every open PR by the REST API (number, head, head sha, base, updated).
2. Carry OPEN-PRS-NOTHING-LOST-1 to -3's verdicts (12-25) for PRs not updated since; re-check only what changed: is the head an
   ancestor of f85ee6319 or of `claude/release-v0`'s tip, else is its own diff found whole in f85ee6319's tree (their `cmp.py` method).
3. Every PR opened or updated since 12-25 07:00: one line by the same test, read against its status file and brief.
4. Classes: inside gather 13; replaced (by which); study cited not held; waiting (whom); lab only, kept; not adopted. App PRs: one line.
5. Three lists by number: close now; close once 999 is merged; keep (next step, owner).
6. Reviewed study pages cited by the release but only on a branch: append one gather row (phone decode pages first) and its review.
Checked by: the ancestry and content tests re-runnable from scripts in `docs/queue/OPEN-PRS-AFTER-GATHER-13/`. Closes, deletes, merges nothing.

## Resume

2026-12-27 00:42 UTC: 01:15: cmp.py run (400 PRs vs f85ee6319); old verdicts carried; new PRs read against status files. Next: write table.md, the gather row, push.
2026-12-27 00:36 UTC: 00:50: plan pushed; open PRs listed (400); cmp.py (docs/queue/OPEN-PRS-AFTER-GATHER-13/) running over all against f85ee6319. Next: carry 1-3 verdicts, judge the 151 new and updated PRs, write table.md.
2026-12-27 00:32 UTC: claimed. Next: the brief.

## Result
