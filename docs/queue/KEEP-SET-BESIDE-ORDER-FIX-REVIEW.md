state: done
started: 2026-12-22 21:50 UTC
heartbeat: 2026-12-22 21:55 UTC
by: t5EbAj9Z
outputs: review of PR 670 at 3a2d7d7e5: ready to merge; findings.md, recompute.py/.txt, gate.log in docs/queue/KEEP-SET-BESIDE-ORDER-FIX-REVIEW/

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

Done. Blind review of PR 670 (`claude/keep-set-beside-order-fix` at `3a2d7d7e5`, parent `d7fcae08b`): no blocker. ready to merge: claude/keep-set-beside-order-fix, 3a2d7d7e5 (not merged here; the row says not merged).
Measurement: the bound `c2b5899b1` 21:27, protocol `808802da3` 21:28, counted rows `af474e9c6` 21:43; rows as the page says (5 count, 7 time rounds an arm, seeded order, all shown and filled).
Recomputed with my own top-down reader (`recompute.py`): reopen own part 9.1 → 5.8 %, reads 7.9 → 7.5 %, whole 17.0 → 13.2 %, `owed` 128 415 → 20 504; the locate split 223 = 120 own + 103 reads. All as `read.txt`, `finding.md` and cache-plan.md §11.19. 5.8 > 4.55: "not adopted" is the protocol's verdict; no slowdown cell (cold fill 1.0997, 5 of 7).
Code: downloader (S1–S16), consumer, cache tests green; the parent's `downloader.js` passes them (m3 changes no tested behaviour); the tried bound reverted, not left behind; mutants A (the `keptForWant` order term), B, C, D (left set not filled, ask queue not scanned, left frame not put back) each killed.
Minor, no verdict moves: n1 §11.19 does not name its two refuted predictions (owed ≤ 20 000, own ≤ 3.9 %); n2 cold profiles n = 4 an arm and two cleanup crashes after the rows, unsaid. Nothing to be done beyond one optional sentence at merge; no fix row (`findings.md`).
Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget green; links the parent's same 3; the transport tests by hand (`gate.log`). No line doc edit: a review does not push to the reviewed branch.
Limits: the row's fixture only (one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, 4-core container, headless Chromium); shares and counts between arms on one machine, no phone time.
For the owner: I rechecked every number of the last step on the second-visit bookkeeping from its raw recordings with my own code, and they hold. The tighter version was rightly dropped by the rule set before the run; what stays in the branch is two small, tested tidy-ups. It can be merged; this line of work is finished.
