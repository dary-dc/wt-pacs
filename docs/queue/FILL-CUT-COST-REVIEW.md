state: done
started: 2026-12-22 01:06 UTC
heartbeat: 2026-12-22 01:19 UTC
by: 3fTqC4SZ
outputs: claude/fill-cut-cost, df3eadc59, PR 612 (reviewed, not merged); findings docs/queue/FILL-CUT-COST-REVIEW/findings.md

## Plan

Decides: whether PR 612 (`claude/fill-cut-cost`) is ready to merge, or which fix rows it needs.
Checks, simplest first, each by §Reviews: (1) the page commit `90cc3f746` precedes the first counted row (git log times vs
row timestamps; the void run included); (2) the rows hold the fields and cells the page names (count, arms, seeds,
interleaving, misses reported); (3) recompute every median in the result from the raw rows with my own script, not the
row's `summary.py`; (4) the claim stays inside the fixtures (relay not netem, one container, random bytes, rule's 100 ms on
served sizes); (5) is any arm below its best (relay pacing, the cut placement, warm-up, the counterfactual's derivation);
(6) code: nothing outside the brief changed (no product file in the diff), tool simple, tests/mutation where it claims them.
Blocker = a number that does not recompute, a page after the run, a product change, or a verdict past the fixtures.
Ends "ready to merge: branch, commit" or appends FILL-CUT-COST-FIX and -FIX-REVIEW.

## Resume

2026-12-22 01:09 UTC: 01:40 UTC: findings pushed (docs/queue/FILL-CUT-COST-REVIEW/findings.md), no blocker. Next: CI gate on df3eadc59 (polling check-runs), then the CI line in findings, ledger.py done.
2026-12-22 01:08 UTC: 01:35 UTC: page pushed 00:39:17 before the first try 00:39:34 (void run) and its note 00:43:50 before the counted 00:44:04 (GitHub activity API); plan.py reproduces all 180 rows; table recomputes; no blocker so far. Local gate stops at the WASM prerequisite (no wasm-pack, no install). Next: CI gate on df3eadc59, findings.md, done.
2026-12-22 01:08 UTC: 01:25 UTC: every table cell recomputed from rows-2026-12-22 by an independent script (identical); 15 rounds x 12 arms, 15 distinct orders. Next: pre-registration timing vs void rows, read granularity, design.md diff, code diff, gate, then findings.
2026-12-22 01:06 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/fill-cut-cost, df3eadc59 (PR 612, into claude/release-v0; not merged by this row).
Page pushed 00:39:17 UTC, before the first try (00:39:34); its void note and collection fix pushed 00:43:50, before the counted run (00:44:04).
plan.py reproduces all 180 rows (15 rounds x 12 arms, 15 distinct orders); 170 kept, 7 whole before the cut, 3 relay voids.
An independent script rebuilds savedMs from the raw read events: 0 mismatches, every table cell identical; the stopped run moves no verdict.
Claim stays inside its fixtures (one container, userspace relay with tail drop only, random-byte frames, one ask at a time, derived counterfactual).
Minor: m1 the cut trigger counts late warm-frame reads (5 tries, cut earlier than seeded; savedMs unaffected); m2 savedMs quantised by loss-recovery bursts, so the two arms at 100.5-106 ms could fall either side; m3 the row's Result says 6 whole-before-cut voids, the rows say 7; m4 local gate needs wasm-pack.
CI gate on df3eadc59 green; local gate stops at the WASM prerequisite. Findings: docs/queue/FILL-CUT-COST-REVIEW/findings.md.
In plain words: the measurement was registered before it ran, its numbers recompute from its raw rows, and its verdict (resuming a cut frame by offset saves over 100 ms on 262 kB-1 MB frames on slow or far links, so it goes to Open for a design) holds within its fixtures.
Owner: merge PR 612 into claude/release-v0, and decide whether to design resume-by-offset.
