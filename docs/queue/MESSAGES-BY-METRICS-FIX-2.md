state: done
started: 2026-12-24 23:43 UTC
heartbeat: 2026-12-24 23:48 UTC
by: EzaZ1G5f
outputs: claude/messages-by-metrics, 60132efbf, PR 826

## Resume

2026-12-24 23:47 UTC: page edited at 51fd31782 (B1, B2, n1-n3); next: line doc docs/lines/transport.md, merged-tree size check onto claude/ideal-protocol, PR
2026-12-24 23:44 UTC: claimed; reading downloader.js watch/lost and quinn stopped() doc; next: edit protocol-metrics.md §3.1, §6, top, owner decision
2026-12-24 23:43 UTC: claimed. Next: the brief.

## Result

Done at `60132efbf` on `claude/messages-by-metrics` (PR 826, draft, into `claude/ideal-protocol`; not merged), `docs/design/protocol-metrics.md` only, corrected in place; nothing run, no product code.
B1: §3.1 now states the skip's cost from the code (read): `watch()` calls `lost(true)` after 3 000 ms of silence, and `lost`, network unmoved and `fallback` set (the product's `ts` client), moves the session to the WebSocket: at least 3 s and a carrier change no network caused. The "re-dial does" rescue is retracted. quinn's next paragraph on late acknowledgements quoted (source, 0.11.11). The rule (theory): the page re-sends its want when a frame it names again has not begun to land a round trip + 25 ms later, once a round trip; it leaves a short wait, a message up a retry, and a round-trip estimate K and D_min also need. Weighed and rejected: a fixed wait (a lost ack still stalls), the server rewriting on `stopped()` (the duplicates again, metric 4), a mark in the want. §6's page loop and refutation take it (any stall or carrier change a skip causes refutes I).
B2: recommendation rescored by the slowest step: A held (A+) is best measured on r150 (2.3, 2.5 × A unheld) and r40 RETURN, worse on r40 SCROLL; not recommended to run (sum +14 % on r150 SCROLL; its window tuned per link on the one rig, the derived one 4.2 ×). Neither chosen; A unheld keeps running by default. The claim for I is cut to the unheld x.
n1–n3 taken. Merged onto `claude/ideal-protocol` in a scratch tree: no conflict, every line doc within 12 288 B, comment budget passes.
Plain words: the page had said a skipped frame only costs a wait; the code shows that after 3 s of silence the page assumes the connection is stuck and moves the rest of the session to the slower WebSocket. A small rule on the page (ask again a round trip later) removes that. And by the measure chosen first, the longest step, today's messages held back win on the slow link, but their hold is a number tuned on one rig, so nothing is changed until the trial.
Owner decision: keep today's messages unheld until §6's trial (recommended), or run them held now once the hold has a rule for any link; and whether to build the trial.
