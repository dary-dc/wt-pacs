state: done
started: 2026-12-25 13:17 UTC
heartbeat: 2026-12-25 13:26 UTC
by: oCCYoxER
outputs: claude/work-ledger 54eba0cec, docs/queue/OPEN-PRS-NOTHING-LOST-3/table.md; no PR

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

Done 12-25. `docs/queue/OPEN-PRS-NOTHING-LOST-3/table.md` (this branch): the 73 open PRs numbered below 400, one line each.
Method: the release's history holds none of these commits (no head an ancestor, no subject matched), so content only: each PR's own diff against `claude/release-v0` 2b7610d05 and PR 854's head 7a6c9b467, file by file and each added line looked up anywhere in the tree (`anywhere.txt`); low shares read by hand. Limits: a text match, so lines reworded since count as missing; docs/queue and docs/lines left out; review state from status files and the release's line docs.
Counts: 43 in the release (15 rewritten since), 8 not adopted, 3 notes "not to merge", 6 wait, 5 replaced, 4 studies kept on their branches, 3 studies whose pages belong in the release's docs/, 1 line doc only, 0 forgotten.
In the release, rewritten: every reviewed product fix here (337, 345 signed samples; 349 one decode; 376 stopped-page deadline; 378 lost exact ask asked again).
Studies cited by the release but not in it: 397 (13 phone decode pages, design.md cites the branch 11 times), 388 (the reports' second run and verdict, 11-21/22), 389 (§10, the 8-bit rounding, no review on record).
Waiting on the owner: 368 (each optimal-quality frame checked as coded; no blocker); the viewer (255, 193, 297, 300) paused since 10-30.
No row appended (nothing forgotten has a reader gain). Closed, deleted, merged nothing.
For the owner: nothing finished below 400 is lost. Almost all of it reached the release through the unified branch, rewritten, and the fixes a reader feels are there. What is not there is three studies' pages: the phone decode options, the reports' second run and the 8-bit rounding. The release's own design points at them on old branches. Copying them into the release's docs is a small docs change you may want, most of all the phone pages now that phones come first. The 40-odd PRs marked "close" can be closed when you choose.
