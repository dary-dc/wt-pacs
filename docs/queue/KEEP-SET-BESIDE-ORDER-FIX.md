state: done
started: 2026-12-22 21:09 UTC
heartbeat: 2026-12-22 21:45 UTC
by: BAbS5S6X
outputs: claude/keep-set-beside-order-fix 3a2d7d7e5, PR 670; finding, protocol, rows, profiles, read.txt, gate.log in docs/queue/KEEP-SET-BESIDE-ORDER-FIX/

## Plan
The brief's own plan, kept. From `claude/keep-set-beside-order` `d7fcae08b` with its review's m1-m4.
1. Locate: one reopen of the waste count's harness (`locate.mjs`: count.mjs at `8a5abc31b` plus a dump of the downloader's raw
   profile) on the branch tip; `locate.py` splits `serveKept`'s inclusive samples into its own lines and its callees. Pushed first.
2. (a) scans dominate: bound each to the frames in hand the want names; a test failing on the parent; mutants. (b) the reads it
   starts dominate: say so in cache-plan.md, nothing to cut.
3. Under (a): a protocol page pushed before the counted run (KEEP-SET-BESIDE-ORDER's, its own decision), parent `d7fcae08b` vs change
   interleaved; evidence in cache-plan.md, design line, line doc, gate, draft PR into `claude/release-v0`.

## Resume

2026-12-22 21:44 UTC: run done (rows af474e9c6): owed 128 415 -> 20 504, own part 9.1 -> 5.8 % (not half): not adopted; branch 5b285e0a1 back to the parent's pass + m3 + S16 (m2). Next: cache-plan.md §11.19, design line, line doc, gate, draft PR into claude/release-v0, done.
2026-12-22 21:38 UTC: run under way (rows in docs/queue/KEEP-SET-BESIDE-ORDER-FIX/rows, uncommitted until it ends); same command as above if restarted.
2026-12-22 21:28 UTC: protocol pushed at 808802da3. Running: S=<scratch>/arms SERIES=<scratch>/series/ct.sbnd OUT=/tmp/wt-ledger/docs/queue/KEEP-SET-BESIDE-ORDER-FIX/rows CARGO_TARGET_DIR=/home/user/wt-pacs/target run.sh (parent d7fcae08b vs change c2b5899b1). Next: read.py, split.py, cache-plan.md §11.19, design line, line doc, gate, PR.
2026-12-22 21:27 UTC: c2b5899b1 pushed: merge bounded to queues + reads in flight, keptForWant likewise (again() keeps it exact), m3; S16 fails on parent (61 097 looks), S17/S18 guard the bounded terms; m2 closed (order term now fails S14 when removed); mutants each fail. Next: protocol page pushed, then run.sh parent d7fcae08b vs change c2b5899b1.
2026-12-22 21:16 UTC: 21:20 first finding pushed (docs/queue/KEEP-SET-BESIDE-ORDER-FIX/finding.md): scans 54 %, reads 46 % (6.7 % of busy, cannot be cut by the pass). Review fixes m1, m4 on the branch. Next: option (a), bound the records walk and keptForWant's scan to queues + reads in flight; m2, m3; test; protocol page; run.
2026-12-22 21:09 UTC: branch claude/keep-set-beside-order-fix pushed at d7fcae08b (from claude/keep-set-beside-order). Next: locate serveKept's cost with a line-level profile on one reopen, push as first finding; m1-m4 of the review.
2026-12-22 21:09 UTC: claimed. Next: the brief.

## Result

Done. PR 670 (draft, into `claude/release-v0`), `claude/keep-set-beside-order-fix` at `3a2d7d7e5`, from `claude/keep-set-beside-order` `d7fcae08b` (PR 666).
Located first (*measured*, one reopen, raw profile by line, `finding.md`): of `serveKept`'s 223 samples, 120 its own scans (the walk over every record the largest line), 103 the cache reads it starts (95 on `cache.read`'s first OPFS await), which no change to the pass removes: the brief's "below 5 %" is unreachable by the pass.
Tried (a) at `c2b5899b1`: the merge and `keptForWant` walk the queues and the reads in flight; a test failing on the parent (61 097 looks), two guarding the bound's terms, every mutant killed.
Measured (protocol `808802da3` pushed before the run; rows, profiles, `read.txt` here), interleaved, 5 count + 7 time rounds an arm: reopen `owed` 128 415 → 20 504 (its ≤ 20 000 prediction refuted, narrowly); own part 9.1 → 5.8 % of busy samples, not the half asked; whole share 17.0 → 13.2 %; reads 7.9 / 7.5 %; first picture and fill a tie (cold fill 1.0997×, 5 of 7, just under the 10 % rule).
Verdict: not adopted; PR 666's pass kept. Nothing further is to be done in the pass: what is left has no single home, and neither cut moved the reader's wait.
Review fixes in: m1 (§11.18 says its looks prediction was refuted, and why), m2 (test S16, killed by removing the order term), m3 (`left` a loop into a Set), m4 (PR 369's row restored). Evidence: cache-plan.md §11.19; design.md's cache line; client line doc.
Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget, personal paths, line-doc sizes, the three transport test files green by hand; links show the parent's same 3 unresolved (`gate.log`).
Limits: one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, a 4-core container, headless Chromium, default preset; counts and shares between arms on one machine, no phone time.
For the owner: the step that looks for stored frames on a second visit was split into its parts. About half is the time it takes to start reading each frame from the browser's storage, which any design pays. The other half is bookkeeping; a tighter version cut it by a third, not the half set beforehand, and pictures came no faster, so it was not kept. Two earlier small fixes the reviewer asked for are in, and this line of work can stop here.
