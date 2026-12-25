state: started
started: 2026-12-25 13:17 UTC
heartbeat: 2026-12-25 13:23 UTC
by: oCCYoxER
outputs: (none yet)

## Plan

Decides: for each open PR numbered below 400, whether anything finished is parked and forgotten (brief: as OPEN-PRS-NOTHING-LOST-1; most were absorbed by the unified branch, so content, not branch names).
1. List open PRs below 400 by `gh api` REST: number, title, head, base, updated.
2. Each PR's own diff compared file by file with `claude/release-v0`'s tip and PR 854's head (same blob, or the share of
   its added lines found), with OPEN-PRS-NOTHING-LOST-1's `cmp.py`/`sum2.py`; ancestry a hint only.
3. Where a PR's content is missing from both, grep the release for its distinctive lines or its doc under another path.
4. Review and gate: status files whose `outputs:` name the PR or its branch; the head's check runs.
5. Verdict: in release / in 854 / replaced by #N / waits on a named decision / forgotten / study for `docs/`.
6. Write `docs/queue/OPEN-PRS-NOTHING-LOST-3/table.md`, forgotten and reader-gain first, one line each.
7. Append at most five rows, only for a forgotten change with a clear gain. Close, delete, merge nothing.
Checked by: every "in release" verdict backed by the file-level comparison the table names.

## Resume

2026-12-25 13:23 UTC: content, check runs, release line docs read; release history re-rooted (no PR head an ancestor), so content only; findings so far: #397 (13 mobile-decode pages) and #388's REPORT-RUN-2 sections and #389 §10 cited by the release but only on their branches; product fixes 337/345/349/376/378 in release. Next: write table.md
2026-12-25 13:20 UTC: 73 open PRs below 400 compared with release-v0 2b7610d05 and PR 854 7a6c9b467 (docs/queue/OPEN-PRS-NOTHING-LOST-3/sum.txt, anywhere.txt: added lines found anywhere in the tree); next: verdicts for the low-share PRs, then table.md
2026-12-25 13:17 UTC: claimed. Next: the brief.

## Result
