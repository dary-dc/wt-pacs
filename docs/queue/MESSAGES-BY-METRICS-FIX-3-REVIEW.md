state: done
started: 2026-12-25 00:23 UTC
heartbeat: 2026-12-25 00:28 UTC
by: gwZ78Kob
outputs: claude/work-ledger cc83c59cf (findings); reviewed claude/messages-by-metrics d9b23a625, PR 826, not merged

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

Blind review of `docs/design/protocol-metrics.md` at `d9b23a625` (PR 826 into `claude/ideal-protocol`), not merged; nothing run but the repository's own `summary.py` on its committed rows; findings in `docs/queue/MESSAGES-BY-METRICS-FIX-3-REVIEW/findings.md`.
B1 closed (read; theory for I): every downloader path that makes a frame owed again (`replace`/`again`/`fromKeyframe`, `uncached`, `unqueue`, `fail`, `resume`) maps to a §6 line that now sends the want; the after-a-want rule then covers the skip, and still fires for a real skip.
n1-n4 taken; derived numbers recompute (34 and 39 wants; C 3 and 5 steps over 3 s; 113 873 ÷ 27 076 = 4.21).
Scratch merge onto `claude/ideal-protocol` 68db0d66a clean, line docs within 12 288 B, comment budget passes. No blocker, no fix row.
Minors for the gathering row: m1 the trigger still fires without a skip (in-network bytes after a reorder, up to 2-3 wants a gesture on the rig, derived; a slow first byte; a lost head packet), so "only a skip trips it" is too strong; m2 (also for I's build row) the event's want and the re-send must skip the "differs from the last sent" test that C's `sendWant` (downloader.js:526) applies, or a stop/timeout and every re-send are swallowed; m3 the animation-frame bound names a clock the worker side may not have; m4 the 26.9 s was A+'s r40 row, not A's.
Fixtures: the want-message rig (r40, r150, 20 Mbit/s, 100 ms queue, no loss), `dbts_b1`'s 2.15 MB frames, one cloud container. Line doc not touched (a review pushes nothing to the output branch; transport.md is at 12 287 B).
ready to merge: claude/messages-by-metrics, d9b23a625
For the owner: the design for the list of images now asks again every time the page throws away an image it still needs, so the still-reader stall the last review found is gone. The re-ask rule fires a little more often than the page says (one or two extra small messages after a reorder), which is harmless, and whoever builds it must make sure a repeated ask is really sent and not filtered out as "nothing changed".
