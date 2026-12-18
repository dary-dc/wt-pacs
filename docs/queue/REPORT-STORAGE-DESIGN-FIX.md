state: done
started: 2026-12-18 15:19 UTC
heartbeat: 2026-12-18 15:21 UTC
by: wTtWJUYf
outputs: claude/report-storage-design, f6e57a4e1, PR 570

## Resume

2026-12-18 15:20 UTC: Claimed 15:20; sources re-fetched (nginx control.html, rsync(1)); next: edit ADR §9 on claude/report-storage-design for B1, M1, M2, m1-m4, push, line doc, done.
2026-12-18 15:19 UTC: claimed. Next: the brief.

## Result

Fixed on `claude/report-storage-design` f6e57a4e1 (PR 570, not merged), ADR §9, a design still, nothing built:
B1: every 15 min today's file goes with `--append-verify` to a far file named by today's UTC date, so the far file is the same day's and only grows; rsync(1)'s skip rule quoted (S, dated 4 Nov 2026, read 12-18).
M2: one script under one lock; on a new day's first run: rename, USR1 reopen, a few seconds, the closed file copied once whole with its digest checked, then today's copy; order and "old files are almost immediately available" quoted from nginx.org/en/docs/control.html (S, modified 2026-12-15); the few seconds is (I).
M1: 9.1 (b)'s cost restated as two processes (a receiver, Litestream), no migration; 9.2 (b)'s cell and both recommendations re-argued: (a) for no added process against a 15-minute (at most 120 lines) vs 1-second loss, the owner's choice.
m1 120 lines (derived); m2 26 GB at 8.2 kB, 3 GB at 1 KB; m3 `report` unwrapped (measured 12-18, SQLite 3.53.1, six synthetic lines: unwrapped right, whole all NULL); m4 feedback two years stated once in (iii).
Fixtures and limits: no host, no real report, rsync and nginx not run here; quotes re-fetched 12-18 15:20.
Checks: check_links 3 unresolved, the same 3 as before; comment budget green; full gate not run (docs only), CI read on the push.
Plain prose for the owner: the old copy plan would silently stop copying each new day's reports after midnight, so a dead host could lose a day; now each day's copy has its own name, the midnight swap has a fixed safe order, and the case for the simpler file-based record is argued on its true cost (one fewer program to run versus losing up to 15 minutes of reports).
Next: REPORT-STORAGE-DESIGN-FIX-REVIEW.
