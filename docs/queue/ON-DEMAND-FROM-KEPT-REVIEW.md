state: started
started: 2026-12-23 04:31 UTC
heartbeat: 2026-12-23 04:34 UTC
by: 4hSkjAjG
outputs: (none yet)

## Plan
Decides: whether PR 702's page (claude/on-demand-from-kept, d37bb2803) holds, and which option, if any, it may recommend.
1. Advocates first, blind to §3: one fresh session per option (a) nearer, (b) let go, (c) from kept, reading only the page's
   design §§ and its patch, fixing its option's design or patch to its best on the release's code; findings in
   docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/advocate-<x>.md. Then read the verdict.
2. §Reviews on the measurement: protocol commit 0e3e8c958 before the first rows commit; rows match the page's protocol (arms,
   seeded order, speeds, fixtures); every number of §3 recomputed from rows/ by an independent script; claims inside the
   fixtures (headless Chromium, one host, synthetic HTJ2K, loopback); any arm below its best (from the advocates).
3. Code: hooks.js change product-safe; the patches apply to the release's tip; run.mjs measures what the page says.
4. Outputs: docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/review.md; "ready to merge: branch, commit" or fix rows appended to
   docs/queue-measure-2026-12-22.md. Nothing merged (the row says not merged).

## Resume

2026-12-23 04:34 UTC: 05:00: protocol 0e3e8c958 (01:52:41) before first counted row (01:53:19); harness/patches unchanged after it; order per round = mulberry32(20261223+r) all 8 rounds; every §3 number recomputed from rows by scratch recompute.py, all match. Advocates a,b,c still running. Next: their notes, then review.md.
2026-12-23 04:32 UTC: 04:45: plan pushed (3daba3862 ledger). Three blind advocates (a,b,c) reading the blind copy (page §1-2, patches) in scratch; verdict unread. Next: protocol-before-rows check, rows vs protocol, recompute §3 from rows, review.md in docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/.
2026-12-23 04:31 UTC: claimed. Next: the brief.

## Result
