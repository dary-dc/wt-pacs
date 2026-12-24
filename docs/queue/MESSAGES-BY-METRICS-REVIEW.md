state: done
started: 2026-12-24 20:48 UTC
heartbeat: 2026-12-24 20:52 UTC
by: PvoMfr3n
outputs: claude/work-ledger, 3b592ddf8, findings for PR 826

## Resume

2026-12-24 20:48 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/design/protocol-metrics.md` at `7efe36686` (PR 826), not merged; findings in `docs/queue/MESSAGES-BY-METRICS-REVIEW/findings.md` (3b592ddf8 on the ledger). Nothing measured.
Holds: every cell of §3.3 and §4 and every ratio recomputed (derived); the quinn quote verbatim and its 10 MB default (source); the weights were not moved after the winner (the first push had the same D/T and recommended the list; it flipped with no weight changed).
B1: the observable the recommendation says quinn lacks is `SendStream::stopped()` (resolves once all stream data is acknowledged), which `link.rs` `Media::send` already awaits for every frame; "open" = finished and unacknowledged needs no unsent count, so the hold-free list is buildable now (theory).
B2: metric 2 is scored as a sum; on r150 the slowest step is A 2 734 / 3 114 ms against C+ 1 157 / 1 796 (RETURN / SCROLL, measured rows), unseen in "A meets every deciding metric" and the "+20 %".
B3: §3.3 uses "cap" for both the server's bound (1 024 entries) and the refill threshold K; a still reader mid-series gives 1 998 ranges at 2 000 frames by the product's `wantOrder` (derived), over the cap; the threshold belongs in bytes.
Minors m1–m6 in the findings (m6 for ASK-DEPTH-BY-LINK's review: its clamp at 16 against D_min 40 at cellular p90).
Fix rows appended: MESSAGES-BY-METRICS-FIX and its review. ASK-DEPTH-BY-LINK is unaffected.
Plain words: the sums check out and the yardsticks were not bent to pick a winner. But the reason given for keeping today's messages, that the network library cannot tell us which images it has not yet sent, is answered by a signal our server already waits on; and on the slow link the longest single wait was shorter with your list. So the recommendation should be provisional until the trial it proposes runs.
