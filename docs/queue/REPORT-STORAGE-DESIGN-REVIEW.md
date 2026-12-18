state: done
started: 2026-12-18 14:52 UTC
heartbeat: 2026-12-18 14:56 UTC
by: FdfXUQ8C
outputs: docs/queue/REPORT-STORAGE-DESIGN-REVIEW/findings.md on claude/work-ledger 53cb889df; PR 570 reviewed, not merged

## Plan

*Decided:* a blind review of PR 570 (`claude/report-storage-design`, ADR §9), not merged: the owner reads the design first.
*Read against:* REPORT-STORAGE-DESIGN's brief (six questions, each with options simplest first, what rules each out,
what decides it, a recommendation), its row plan, CLAUDE.md (§Docs, §Names, public repo), and the ADR's earlier sections.
*Checks, simplest first:* (1) each of the six questions answered in that shape; (2) every quoted source re-fetched from its
official page where reachable and compared verbatim, dates present; (3) each number re-derived (loss per interval, line
sizes, rates) and each labelled theory, derived or measured; (4) each claim about today's code or deploy docs checked at
the branch (the README cron, the host-wide rate, 429 counting); (5) the SQLite view rerun on synthetic lines; (6) no
deployed host, private name or queue-row name in `docs/`; links and comment budget pass.
*Output:* findings (B blocker, M major, m minor) in this file's folder, a summary in the Result; a blocker appends a fix
row and its review per the fix loop.

## Resume

2026-12-18 14:55 UTC: 2026-12-18 15:05 UTC: read PR 570 (c483ff1f0); 15 quotes re-fetched verbatim OK; SQL view rerun; one blocker found (rsync --append skips today's file after the midnight rename). Next: findings.md in docs/queue/REPORT-STORAGE-DESIGN-REVIEW/, fix rows appended to docs/queue-release-fixes-2026-12-18.md, done.
2026-12-18 14:52 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 570 (`claude/report-storage-design` c483ff1f0, ADR §9), not merged (the owner reads it first); findings: `docs/queue/REPORT-STORAGE-DESIGN-REVIEW/findings.md`.
Checked: all 15 quotes re-fetched 2026-12-18 and found verbatim, dates as cited; the repository claims (cron, limits, `by` field order) true; the arithmetic right; the SQL view rerun on SQLite 3.53.1 with six synthetic lines (no real report read); links add nothing unresolved.
B1 (blocker): the 15-minute loss bound fails as specified. After midnight's rename the far side keeps yesterday's longer `visits.log`, and rsync's append mode "skips any files that exist on the receiving side that are not shorter" (its manual): today's reports are not copied until today's file outgrows yesterday's, so a dead host can lose up to a day. Not run (no rsync here); from the source.
M1: 9.1 rules out a SQLite record by "a migration", which a raw-JSON-text table does not need; the real cost is two processes, so the 15-min vs 1-s choice is put on a wrong trade-off.
M2: the rotation's order (rename, reopen, then copy) is unstated; copying before the reopen loses the last lines; the nginx quote used is about buffered logs.
m1-m4: the burst left out of 90 lines; 26 GB tied to 1 KB lines; the SQL's `report` column must be the unwrapped field (measured: NULLs otherwise); feedback retention stated two ways.
Appended: REPORT-STORAGE-DESIGN-FIX and its blind review, with plans.
Plainly: the design is sound in shape (keep the raw lines, copy them off the host, build a database only to read), and its sources check out, but its copy recipe has a hole: on the day after a busy day, the copy tool silently copies nothing, so "lose at most 15 minutes" is not yet true. Naming each day's copy by its date closes it.
