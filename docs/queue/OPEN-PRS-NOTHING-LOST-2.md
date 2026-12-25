state: done
started: 2026-12-25 13:16 UTC
heartbeat: 2026-12-25 13:23 UTC
by: UgXzVrwo
outputs: claude/work-ledger, docs/queue/OPEN-PRS-NOTHING-LOST-2/table.md (ad88d0338); no row appended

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

Done 12-25. `docs/queue/OPEN-PRS-NOTHING-LOST-2/table.md` (this branch): the 49 open PRs numbered 400 to 599, one line each.
Method: as OPEN-PRS-NOTHING-LOST-1 (its `cmp.py`, `sum2.py`): each PR's own diff compared file by file with `claude/release-v0` 2b7610d05 and PR 854's head 7a6c9b467, ancestry checked, then read against the status files, the line docs' §PRs, coordination §PRs (12-16) and the two phone pages; gate from the heads' check runs. Limits: a text match (later edits count as missing); docs/queue and docs/lines left out.
Counts: 22 in the release (14 by ancestry, 8 by content), 1 in 854 (578), 2 overtaken (401, 482), 2 not adopted (502, 526), 8 wait on a named decision or phone sitting, 6 studies with a page not in the release's docs, 7 studies or lab rigs kept on their branches, 1 forgotten.
Forgotten: 480, the phone cell M17 (lossy against lossless HTJ2K), reviewed no blocker 12-05, never merged, named by neither phone page. Lab only, no reader gain until a phone runs it: no row appended.
Reader gain waiting: 522 (TCP idle setting for the WebSocket fallback), 506 and 508 (picture edge, a known limit by the owner's 12-15 word), 489 (phone sitting D).
Study pages only on branches: link ceiling (519), exact behind fill (524), one mode (497), WebTransport status (505), M-R2 (503), VL criterion (420), plus 522's and 490's evidence.
Closed, deleted, merged nothing.
For the owner: nothing a reader would feel is lost in PRs 400 to 599. Two decisions you were given before 12-17 have dropped off your decision page: whether to set the TCP idle setting that speeds up the WebSocket fallback after a pause (522, recommended adopt, cheap to undo), and the naming page's last blocker (513: accept with a line, or one more fix round). One reviewed phone cell (480) should go into a sitting or be dropped.
