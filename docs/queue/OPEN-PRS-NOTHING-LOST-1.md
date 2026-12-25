state: started
started: 2026-12-25 06:54 UTC
heartbeat: 2026-12-25 07:07 UTC
by: E1JdVL5p
outputs: (none yet)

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
