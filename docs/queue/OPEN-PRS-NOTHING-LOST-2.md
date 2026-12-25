state: started
started: 2026-12-25 13:16 UTC
heartbeat: 2026-12-25 13:21 UTC
by: UgXzVrwo
outputs: (none yet)

## Plan

Decides: for each open PR numbered 400 to 599, whether anything finished is parked and forgotten (brief: as OPEN-PRS-NOTHING-LOST-1).
1. List open PRs 400-599 by `gh api` REST: number, title, head, base, draft, updated.
2. Each PR's own diff compared file by file with `claude/release-v0`'s tip and PR 854's head (same blob, or the share of
   its added lines found), with OPEN-PRS-NOTHING-LOST-1's `cmp.py`/`sum2.py`; ancestry a hint only.
3. Review and gate: status files whose `outputs:` name the PR or its branch; the head's check runs.
4. Verdict: in release / in 854 / replaced by #N / waits on a named decision / forgotten / study for `docs/`.
5. Write `docs/queue/OPEN-PRS-NOTHING-LOST-2/table.md`, forgotten and reader-gain first, one line each.
6. Append at most five rows, only for a forgotten change with a clear gain. Close, delete, merge nothing.
Checked by: every "in release" verdict backed by the file-level comparison the table names.

## Resume

2026-12-25 13:21 UTC: 13:21 UTC: verdicts drafted for all 49 (scratch); next: check runs per head, then table.md and Result
2026-12-25 13:17 UTC: 13:30 UTC: 49 open PRs 400-599 compared with release-v0 2b7610d05 and PR 854 7a6c9b467 (docs/queue/OPEN-PRS-NOTHING-LOST-2/content-by-*); next: verdicts from status files, then table.md
2026-12-25 13:16 UTC: claimed. Next: the brief.

## Result
