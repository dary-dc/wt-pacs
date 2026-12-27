state: done
started: 2026-12-27 00:32 UTC
heartbeat: 2026-12-27 00:46 UTC
by: 1MFWdwwH
outputs: docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md on claude/work-ledger; STUDY-PAGES-GATHER appended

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

Done 12-27. `docs/queue/OPEN-PRS-AFTER-GATHER-13/table.md` (this branch): the 400 PRs open at 00:35 UTC, one line each, and three lists ready to paste.
Method (measured by git, this container): each head against gather 13 (`f85ee6319`, PR 999) and `claude/release-v0` `2c2fc1849`, ancestry first, else the share of its own added lines found in gather 13's file (`cmp.py`, `cmp.json`). The 272 verdicts of OPEN-PRS-NOTHING-LOST-1 to -3 carried unless the ancestry changed (the app stack, 707 to 870, reached the release via 877; 694's replacement 861 is merged); the 157 opened or updated since, judged from their status files (`verdicts.py`). Limits: a text match; `docs/queue/`, `docs/lines/` left out; reviews taken from Results, not re-read.
Close now: 160. Close once 999 is merged: 45 (950 and 955 by hand: they are into `claude/controllers-by-spec`; the rest GitHub marks merged). Keep: 138, each with its next step and owner. The app's PRs: 57, listed for the app routes session, not judged.
Waiting on queued rows: RELEASE-GATHER-14 (998, 1020, 1025, 1026, 1029, 1030, 1032, 1034 to 1037); the deploy (1021, 1028, 959); the list (1039, 1041 and seven studies); 1019 and 1042 on their fix or review.
Forgotten, no reader gain: 936 (ask-order tests, ready), 886 (a lab test, ready); named for the next gather, no row.
Appended: STUDY-PAGES-GATHER and its review, for fifteen reviewed study pages the release cites but holds only on branches, the phone decode pages (397) first.
Closed, deleted, merged nothing.
For the owner: once you merge 999, 45 more PRs are finished business, and 160 can be closed today because their work is already in the release or was replaced or dropped. What stays open is either queued for the next batch, waiting on a choice of yours already on record, or a study kept for reference. Two small reviewed pieces were in no batch; neither changes what a reader sees. Fifteen study pages the release's own documents point at still live only on branches; a docs-only row now copies them in.
