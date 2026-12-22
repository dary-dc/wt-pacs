state: started
started: 2026-12-22 21:50 UTC
heartbeat: 2026-12-22 21:53 UTC
by: t5EbAj9Z
outputs: (none yet)

## Plan
Blind review (§Reviews of queue-measure-2026-12-22.md) of PR 670, `claude/keep-set-beside-order-fix` `3a2d7d7e5` against its parent `d7fcae08b`.
1. Measurement: protocol `808802da3` committed before the first counted row (git log of rows/); rows are what page.md says (arms, order, rounds);
   owed and the serveKept own/whole shares recomputed from the rows and profiles with my own reader; the locate split (223 = 120 + 103) recomputed
   from locate/reopen.cpuprofile.gz; claim kept inside the fixture; no arm below its best (same build, same harness).
2. Code: diff 3a2d7d7e5 vs d7fcae08b limited to m2-m4 and docs (the tried (a) reverted, not left behind); S1-S16 and the client tests rerun;
   S16's mutant (the keptForWant order term removed) redone plus one of mine; m3's Set equivalent; simpler form looked for.
3. Docs: cache-plan.md §11.18/§11.19, design.md line, line doc; labels, fixtures, the not-adopted verdict as the protocol decides.
4. Gate (--quick as far as the container allows) into docs/queue/KEEP-SET-BESIDE-ORDER-FIX-REVIEW/gate.log; findings.md; end "ready to merge" or fix rows.

## Resume

2026-12-22 21:53 UTC: 2026-12-22 21:53 UTC: code done: downloader/consumer/cache tests green at 3a2d7d7e5; mutants A (keptForWant order term), B (left not added), C (ask queue not scanned), D (left not put back) each killed; parent's downloader.js passes S16 (m3 equivalent on the tests). Next: measurement recompute (page 808802da3 vs rows af474e9c6), locate split, docs, gate, findings.md.
2026-12-22 21:50 UTC: claimed. Next: the brief.

## Result
