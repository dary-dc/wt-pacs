state: done
started: 2027-01-02 12:37 UTC
heartbeat: 2027-01-02 12:42 UTC
by: xMCu8oTJ
outputs: claude/store-frees-old-series, 2ab444294, PR 1121

## Resume

2027-01-02 12:40 UTC: 3214492af docs pushed; running scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/STORE-FREES-OLD-SERIES/gate.log; next: push the log, draft PR into claude/ordered-list-only, done
2027-01-02 12:39 UTC: ad67026b5 pushed: cache.js frees the oldest other series on a full write, test + 5 mutants caught; next: docs (cache-plan §11.20, design.md l.74), line doc, gate, draft PR into claude/ordered-list-only
2027-01-02 12:38 UTC: branch claude/store-frees-old-series at 8e382b232 (= claude/ordered-list-only); next: option (1) in client/transport/cache.js (a 'recent' list beside coded/, on a full write free the least recently opened other series and retry), test + mutants, gate
2027-01-02 12:37 UTC: claimed. Next: the brief.

## Result

Built option (1) on `claude/store-frees-old-series` (2ab444294), draft PR 1121 into `claude/ordered-list-only`: each open puts the series last in `recent` beside `coded/`; a write refused as full removes the other series earliest in it (one missing from it first) and retries, one series at a time; none left, or a removal refused, then memory as before; the series being read is never removed. Option (2) not built: (1) tells the order.
Lines: product `cache.js` +52 −13; test and stand-in +30 −8; docs `cache-plan.md` §11.20, `design.md` l. 74, N7 note, client line.
Tested (node, the OPFS stand-in only): two series, the first reopened, store full: the third kept on disk, the second gone, the first keeps its frames; test 6: the series being read alone fills the store, memory after, nothing of it deleted. Five mutants each fail (no removal, order of creation, `recent` not reordered, no `recursive`, own series freed).
Gate: stops at its prerequisites here (no wasm-pack, not installed); the node steps reaching the cache pass by hand, three built-output steps cannot run: `docs/queue/STORE-FREES-OLD-SERIES/gate.log`. CI's gate is not run on a PR into this base.
Limits (theory): a series open in another tab can be freed (no Web Lock, §11.7); two tabs opening at once can lose a place in `recent`.
For the owner, in plain words: until now, once the phone's browser storage filled with earlier series, every new series was kept only in a small memory buffer, so scrolling back through a big study re-downloaded most of it. Now the oldest other series is deleted to make room, so the study you are reading stays on the phone. The catch: a study open in a second tab could be the one deleted.
Owner decision: this reverses the recommended "no eviction" (cache-plan §11.11 question 5, N7); taking it is yours, after STORE-FREES-OLD-SERIES-REVIEW.
