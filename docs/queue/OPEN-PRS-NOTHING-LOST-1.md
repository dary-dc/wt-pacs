state: done
started: 2026-12-25 06:54 UTC
heartbeat: 2026-12-25 07:10 UTC
by: E1JdVL5p
outputs: claude/work-ledger, docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md; RELEASE-GATHER-8 appended

## Plan

Decides: for each open PR numbered 600 and up, whether anything finished is parked and forgotten.
1. List open PRs >= 600 by `gh api` REST (unauthenticated where it works): number, title, head, base, draft, updated.
2. For each: its diff's files; compare each changed file's content at the head against `claude/release-v0` and PR 854's head
   (same blob, or the added lines present); ancestry only as a hint.
3. Find its review: a `*-REVIEW` status file naming the PR or branch on `claude/work-ledger`; the gate: its check runs.
4. Verdict, one of: in release / in 854 / replaced by #N / waits on a named decision / forgotten / study for `docs/`.
5. Write `docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md`: forgotten and reader-gain first; one line each.
6. Append at most five fix rows, only for a forgotten change with a clear gain. Close, delete, merge nothing.
Checked by: every "in release" verdict backed by a file-level comparison the table names.

## Resume

2026-12-25 07:07 UTC: 08:05 UTC: verdicts for 602-726 and 817-870 written (scratch); 729-812 in progress; next: table.md, then append the gather row for the forgotten ones
2026-12-25 07:00 UTC: 07:35 UTC: comparison pushed (docs/queue/OPEN-PRS-NOTHING-LOST-1/content-by-*.{txt,json}, release 2b7610d05, PR 854 7a6c9b467); verdicts per PR being read from status files; next: table.md
2026-12-25 06:59 UTC: 07:20 UTC: 150 open PRs >=600 listed; content compared file by file against claude/release-v0 (2b7610d05) and PR 854 head (7a6c9b467) in a scratch tool; next: per-PR verdicts from the status files, then table.md
2026-12-25 06:54 UTC: claimed. Next: the brief.

## Result

Done 12-25. `docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md` (this branch): the 150 open PRs numbered 600 to 870, one line each.
Method: each PR's own diff compared file by file with `claude/release-v0` 2b7610d05 and PR 854's head 7a6c9b467 (same blob, or the share of its added lines found; `content-by-file.json`), then read against the status files and briefs. Limits: a text match (a moved or reworded line counts as missing); docs/queue and docs/lines left out.
Counts: 35 in the release, 16 in 854, 14 replaced by a later PR (9 by #861), 8 not adopted, 39 wait on a named decision or row, 34 studies (24 with a page not in the release's docs, 10 kept on their branches), 4 forgotten.
Forgotten (reviewed ready, on the release's tip, in no batch, CI not run): 861 one downloader, 862 the controls on an early picture, 869 the re-dial woken by a network's arrival, 858 the coverage census.
Appended: RELEASE-GATHER-8 and its review, for 861, 862, 869. 858 has no reader gain: named, no row.
Reader gain waiting on a decision: 658, 724, 785 (controller T1), 700, 704 (HTTP/3 for the page), 796 (the hand-off's form), 758 (D10), 646, 669, 839 (ASK-DEPTH-BELOW-FOUR running).
Closed, deleted, merged nothing.
For the owner: nothing finished is lost. Most open PRs are in the release, in 854, replaced, or wait on a choice already put to you. Four finished pieces from today were in no batch; the three a reader feels (one downloader, early controls, faster re-dial after Wi-Fi loss) are now queued as a second gather for one yes.
