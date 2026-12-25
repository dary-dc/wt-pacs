state: done
started: 2026-12-24 23:55 UTC
heartbeat: 2026-12-25 00:00 UTC
by: CxbSsrUv
outputs: claude/work-ledger, a5bb394da, findings for PR 826

## Resume

2026-12-25 00:00 UTC: findings pushed (a5bb394da): one blocker B1 (§6 loop sends no want on owed-again), FIX-3 + review appended; next: ledger.py done
2026-12-24 23:55 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/design/protocol-metrics.md` at `60132efbf` (PR 826 into `claude/ideal-protocol`), not merged; findings in `docs/queue/MESSAGES-BY-METRICS-FIX-2-REVIEW/findings.md` (a5bb394da on the ledger). Nothing measured.
Holds: only the page and its line doc changed; scratch merge onto `claude/ideal-protocol` 68db0d66a clean, line docs within size, comment budget passes. The skip's cost is read right from `downloader.js` (`watch`/`lost`, survival on by default, `fallback` for `ts`). The rule closes the skip itself wherever acknowledgements are not lost for about 3 s (theory), as the page says. B2 closed: slowest steps, the 1.145 sum and the calibration's 4.21 × recomputed from the committed rows (derived); the recommendation now names A+ best by the score, declines it for a stated reason (a per-link window), and cuts I's claim to the unheld x.
B1 (attack first): §6's page loop sends no want when a frame becomes owed again (decoder lost, fail, stop, timeout, cache let go: "the next want names it"), so a still reader whose fill has ended reaches the 3 s stall and the WebSocket with no skip at all; today's `again` asks the wire at once (read), so the hole is in I's loop. One line fixes it.
Minors n1–n4: the rule's trigger also fires for frames merely queued (about 40 wants after a decoder holding 8 large frames is lost at r150, derived); "only arm over 3 s" forgets C; the calibration is one visit a window; §6 still calls the held step a theory prediction.
Fix rows appended: MESSAGES-BY-METRICS-FIX-3 and its review.
For the owner: the second correction holds and its arithmetic checks, and the recommendation now follows the yardstick chosen first. One gap is left in the proposed list design: when the page has to ask again for an image it threw away, and the reader is not moving, the design as written sends nothing, so after 3 s the page would take the connection for stuck and switch to the slower WebSocket. Today's code does not have this problem; the design needs one more line before it is built.
