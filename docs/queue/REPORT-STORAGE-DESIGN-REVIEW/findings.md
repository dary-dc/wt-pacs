# REPORT-STORAGE-DESIGN-REVIEW: findings on PR 570 (`claude/report-storage-design` c483ff1f0, ADR §9)

Blind review, 2026-12-18 14:52–15:15 UTC, by a session that wrote none of PR 570. Read against the row's brief
(`docs/queue-release-fixes-2026-12-18.md` §REPORT-STORAGE-DESIGN), CLAUDE.md §Docs and §Names, and the code and deploy
docs at c483ff1f0. Not merged: the owner reads the design first.

## What was checked, and how

* **Sources (S), all 15 quotes:** each page fetched 2026-12-18 ~14:55 UTC, tags stripped, the quote searched verbatim: 15 of 15
  found (sqlite.org whentouse, json1, howtocorrupt; litestream.io reference/config, how-it-works, reference/restore; rqlite.io
  clustering/general-guidelines; nginx.org ngx_http_log_module; rsync(1) at download.samba.org; OWASP File Upload Cheat Sheet).
  Page dates as cited: whentouse 2025-05-31, json1 2026-11-18, howtocorrupt 2026-04-13, rqlite "Last modified November 23, 2026".
* **Repository claims (R):** README's 04:00 cron keeps the newest 10 000 lines (deploy/README.md §Visit reports) — true;
  limits 4 KiB, 2/min an address (burst 5), 6/min in all (burst 30) — true (`deploy/nginx/visit-report.conf`); kept only if
  logged `if=$visit_kept`, no `buffer=` — true; `reportOf` writes `schema, visit, sent, by` first (`client/viewer/telemetry.js:65`)
  and `by` is `"user"` or `"address"` (`viewer.js:94,213`) — true, so a `"by":"user"` keep pattern is feasible.
* **Arithmetic (derived):** 6 x 15 = 90 lines; 6 x 1440 x 8.2 kB = 71 MB a day, x 365 = 26 GB; 8 640 x ~1 KB = ~8 MB — right,
  with m1 and m2 below.
* **The SQL (measured on synthetic data only):** SQLite 3.53.1 (Python's module), six lines of three visits in the log's own
  format, `sent` up to 10: the view keeps each visit's highest-`sent` line (numeric max, 10 over 9) and the grouping averages
  those, nulls skipped. With the whole log line loaded instead of its `report` field, every value is NULL (m3).
* **Links:** `scripts/check_links.py` on the branch: 3 unresolved, the same 3 as on `claude/release-v0` (none from this change).
  No queue-row name, private name or host in the diff.

## Blocker

**B1. The 15-minute loss bound does not hold as specified: after midnight's rename, rsync's append mode skips today's file.**
§9.2 copies "today's file's new bytes" with `rsync --append-verify` and renames `visits.log` to `visits-<date>.log` at midnight.
The destination keeps yesterday's `visits.log`, longer than today's new one, and the page §9.2 quotes says, in the same
paragraph: *"Rsync skips any files that exist on the receiving side that are not shorter than the associated file on the sending
side"* (S, rsync(1), download.samba.org, read 2026-12-18). So today's reports are not copied until today's file outgrows
yesterday's — on a quieter day, never — and a dead host can lose up to a day, not 15 minutes (derived from the sourced rule; not
run: no rsync in this container). The headline answer to the brief's question (2) is wrong as written. **Fix, simplest first:**
copy today's file to a destination named by its date (`visits.log` → `visits-<today UTC>.log` on the far side), so the far file is
always the same day's and only grows; or drop append mode and copy today's whole file each time (at most 71 MB, derived).

## Major

**M1. §9.1 rules out a SQLite record for a reason that does not hold, and §9.2 inherits it.** "A database as the record has a schema:
a report field added later either waits on a migration or is lost" — a receiver writing the raw JSON text into
`line(at, report)`, the very table §9.4 reads, has no per-field schema and needs no migration. The real costs of (b) are the ones
§9.2's table already lists: a receiver process behind nginx (§4 (b)) and Litestream as a second one. The recommendation (a) may well
stand on those, but the owner should choose between a 15-minute and a 1-second loss on the true trade-off. **Fix:** restate (b)'s
rule-out as the two processes, not the migration; 9.2 (b)'s "rules it out" cell follows.

**M2. The rotation's order is not stated, and the obvious order loses lines.** Between the rename and nginx's reopen, nginx keeps
writing to the renamed file (theory: an open descriptor follows the inode). A closed file "copied once and checked by its
digest" before the reopen completes misses its last lines for good. **Fix:** say the order — rename, reopen, then copy the closed
file once — and that the 15-minute copy does not run during it. The nginx quote used for "that moment" is about buffered logs
(*"When buffering is enabled, the data will be written to the file: … when a worker process is re-opening log files"*), which §9.2
itself says is not this case; the reopen wants its own source (nginx's control page: USR1, re-opening log files) or none.

## Minor

* **m1.** 90 lines in 15 minutes leaves out the burst of 30: up to 120 (derived).
* **m2.** §9.1: "at about 1 KB a line a year of the host's worst case is about 26 GB" — 26 GB is the 8.2 kB worst line; at 1 KB a
  line it is about 3 GB (§9.3 has both right).
* **m3.** §9.4's `line.report` is "raw": say it is the log line's `report` field unwrapped (`line->>'$.report'`), since that field is
  a JSON string; loaded whole, the view returns NULLs (measured above, synthetic).
* **m4.** §9.6 (iii) says feedback text is kept "a shorter period"; the Open table's default says two years, which 9.6 gives only as
  (ii)'s example. One number, stated once.

## Scope

Nothing here is built or measured on a host; no real report was read; rsync's behaviour is from its manual, not run. Brief's
six questions: each answered with options simplest first, rule-outs and a recommendation; (2) is wrong as written (B1), (1)'s
rule-out mis-stated (M1); the rest stand as reviewed.
