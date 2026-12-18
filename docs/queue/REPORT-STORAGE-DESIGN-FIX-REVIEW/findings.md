# REPORT-STORAGE-DESIGN-FIX-REVIEW: findings on PR 570's fix (`claude/report-storage-design` f6e57a4e1, ADR §9)

Blind review, 2026-12-18 15:23–15:45 UTC, by a session that wrote none of PR 570 nor its fix. Read against
`docs/queue/REPORT-STORAGE-DESIGN-REVIEW/findings.md` (B1, M1, M2, m1–m4) and the brief's plan
(`docs/queue-release-fixes-2026-12-18.md` §REPORT-STORAGE-DESIGN-FIX). Not merged: the owner reads the design first.

## Verdict: no blocker. B1, M1, M2 and m1–m4 closed; nothing else changed.

* **Scope of the change:** `git show --stat f6e57a4e1`: `docs/adr/telemetry-in-production.md` §9 (+47/−24 with the line doc) and
  `docs/lines/release.md`; no other section, no code.
* **B1 closed.** Today's `visits.log` goes with `--append-verify` to a far file named by today's UTC date; the closed day file is
  copied once whole, without append mode, to the far file of its own name. Traced: the far `visits-<D>.log` only ever receives
  day D's local file (15-minute copies under date D, then the closing whole copy), so it is never longer than its sender and the
  skip rule cannot fire (derived; rsync not run here). The rule quoted is verbatim in rsync(1) (below).
* **M1 closed.** 9.1 (b)'s cost is now the two processes (a receiver, Litestream), with "no migration" argued from 9.4's
  `line(at, report)`; 9.2 (b)'s cell follows ("allowed, not proposed"); the recommendation is re-argued on the trade (no added
  process vs 15 minutes, at most 120 lines, against about a second) and left to the owner via the Open table's copy row.
* **M2 closed.** The order is stated (rename, USR1, a few seconds, the closed file copied once, then today's), under the 15-minute
  script's lock; the buffered-log quote is gone and the reopen is sourced from nginx's control page.
* **m1** 120 = 6 × 15 + 30: right, both `limit_req` lines are `nodelay` (`deploy/nginx/visit-report.conf:8-9`, R).
  **m2** 26 GB at 8.2 kB, about 3 GB at 1 KB (6 × 1440 × 1 KB × 365 = 3.15 GB): right. **m3** see below. **m4** (iii) says two
  years once; the Open cell now reads "(iii)".

## Re-checked

* **Quotes re-fetched 2026-12-18 15:24 UTC, tags stripped, searched verbatim, 5 of 5 found:** nginx.org/en/docs/control.html
  ("In order to rotate log files…", "Worker processes also open new files…"); rsync(1) at download.samba.org ("Rsync skips any
  files…", "This special copy mode is only applicable…", "can be dangerous if you aren't 100% sure…"). rsync(1) carries
  "4 Nov 2026"; control.html's 2026-12-15 is its HTTP `Last-Modified` (Tue, 15 Dec 2026 13:14:04 GMT), not printed on the page (n2).
* **m3 measured** (SQLite 3.53.1, Python's module; four synthetic reports of three visits in the log's own line format, each
  `report` a JSON string as `log_format visit_report escape=json` writes it, `deploy/nginx/wt-pacs.conf.template:13`):
  unwrapped (`l->>'$.report'`), `[('blink', 0, 2, 400.0), ('gecko', 1, 1, 50.0)]`, visit a's `sent` 10 kept over 9; loaded whole,
  `[(None, None, 1, None)]`. The ADR's claim stands. Synthetic only; no real report read.
* `scripts/check_links.py` on f6e57a4e1: 3 unresolved, the same 3 as before the fix; `scripts/comment_budget.sh` ok. Docs only:
  the full gate not run here.
* No queue-row name, private name or host in the diff.

## Minor (none blocks)

* **n1.** Step (3)'s "a few seconds" stands on "almost immediately", which the ADR rightly says is no bound; and "never copied
  again" means a line written late to the renamed file stays on the host only. Theory (not measured): workers of a reload still
  draining do not take the reopen and keep the old descriptor. A clause closes it: the next run copies the closed file again if
  its size changed since (3).
* **n2.** Say control.html's date is its `Last-Modified` header.
* **n3.** "far file" is a new name beside the diagram's "off-host copy" for the same place (CLAUDE.md §Names): one of them.
* **n4.** 9.1's "At 6 lines a minute, 15 minutes is at most 120 reports": the 120 is at the limit plus its burst of 30; say
  "at the host's limit and burst", as 9.2's cell does.

## Fixtures and limits

Nothing built, nothing run on a host; rsync and nginx not run (their behaviour from their pages); the SQL on four synthetic
reports only. Plain prose for the owner: the fix does what the review asked — each day's reports now go to their own copy, the
midnight swap has a safe, sourced order, and the choice between a simple file copy and a database is put to you on its real
cost (one fewer program to run against losing up to 15 minutes of reports). Four small wording points remain, none urgent.
