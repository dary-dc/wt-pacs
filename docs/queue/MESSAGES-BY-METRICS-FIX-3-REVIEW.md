state: started
started: 2026-12-25 00:23 UTC
heartbeat: 2026-12-25 00:28 UTC
by: gwZ78Kob
outputs: (none yet)

## Plan
Blind review of `docs/design/protocol-metrics.md` at `d9b23a625` (PR 826) against FIX-3's brief and FIX-2-REVIEW's B1, n1-n4.
(1) Every event that makes a frame owed again (fail, stop, timeout, decoder lost, cache let go; re-dial) traced in §6's loop and in `downloader.js`: does each now send a want, and is any path left with nothing in flight and no want.
(2) The re-send trigger: does it still fire for a frame merely queued behind others (the 8-frame decoder-lost case at r150), and does it still fire for a real skip.
(3) n2-n4 checked; numbers recomputed with `lab/want-message/summary.py`; only the page and line doc changed; scratch merge onto `claude/ideal-protocol`, line-doc size step, comment budget.
Ends with blockers as fix rows, or none; not merged (the row's rule).

## Resume

2026-12-25 00:28 UTC: read: page at d9b23a625 against B1/n1-n4, downloader.js events, summary.py and calibration recomputed, scratch merge clean; next: findings.md (no blocker so far), then done
2026-12-25 00:23 UTC: claimed. Next: the brief.

## Result
