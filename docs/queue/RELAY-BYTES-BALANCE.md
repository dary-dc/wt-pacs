state: started
started: 2026-12-27 04:17 UTC
heartbeat: 2026-12-27 04:31 UTC
by: K9JUH2UD
outputs: claude/relay-bytes-balance ab9c0bf0c

## Resume

2026-12-27 04:31 UTC: Code and rows pushed 1824e8b1a; gate --quick running (wasm-pack installed per README prerequisites); next: line doc, draft PR, page Results, done.
2026-12-27 04:28 UTC: Visits done (rows/relay-bytes-balance.jsonl; drop-log visit copied to the ledger); pages corrected dffbd8027; next: gate --brief, line doc, draft PR into claude/first-flight-pause-short-queue, page Results, done.
2026-12-27 04:23 UTC: Cause and recomputation pushed (docs/queue/RELAY-BYTES-BALANCE/page.md); lab fix ab9c0bf0c on claude/relay-bytes-balance (udp bytes line, sentPerNeeded = four counts, kernelDrops). Next: mutant of the new check, one visit (next arm) with the three counts, correct the three pages in place, draft PR into claude/first-flight-pause-short-queue.
2026-12-27 04:18 UTC: Cause read in source: toClientBytes and s2c sent both count after the queue's drop (link_impair.py Pipe.offer returns before Link.count), so run.mjs's sentPerNeeded is delivered per needed; rows recomputed (derived, 1 452 B a drop): cellular v0/g13 1.5-2.0, cubic-restart 1.06-1.13. Next: page.md, lab fix on claude/relay-bytes-balance (udp bytes line + run.mjs sent = all four counts), one visit.
2026-12-27 04:17 UTC: claimed. Next: the brief.

## Result
