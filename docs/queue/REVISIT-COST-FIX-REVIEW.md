state: done
started: 2026-12-06 00:26 UTC
heartbeat: 2026-12-06 00:29 UTC
by: DuBT6chC
outputs: findings in this file, from claude/revisit-cost 363543985; REVISIT-COST-FIX-2 and -FIX-2-REVIEW appended (blocker B1); not merged
## Resume

Done 2026-12-06 00:29 UTC. Nothing to resume. One blocker, on the ledger's record only: REVISIT-COST-FIX-2 and REVISIT-COST-FIX-2-REVIEW appended to docs/queue-2026-11-30.md. Claimed at 00:26:54, about a minute before the 20-minute wait after REVISIT-COST-FIX's last push (00:08) had passed; nothing moved on the branch since.

## Findings

Read from claude/revisit-cost 363543985 (git diff 91bb2fc80..363543985: summary.mjs, the review's 9 rows copied, two summaries regenerated, revisit-cost.md, docs/design/client.md §4, docs/lines/client.md).

**Blind re-derivation first** (*derived*, a Python reading of the rows written before summary.mjs was read; counted = not void and arm held, as §1): cell S, a stall = a step whose `decodedBefore` is false.

| G | arm | n | stalls per pass, median [range] | stall wait p50 / p90 ms | stalled per pass, median [range] |
| --- | --- | --- | --- | --- | --- |
| 1 | cache | 15 | 0 [0 0] | — | 0 s |
| 1 | wire | 21 | 26 [24 29] | 320 / 447 | 8.4 [6.1 9.9] s |
| 8 | cache | 20 | 3 [2 4] | 85 / 141 | 0.3 [0.2 0.4] s |
| 8 | AA | 21 | 4 [2 4] | 94 / 132 | 0.3 [0.2 0.4] s |
| 8 | wire | 21 | 4 [4 4] | 2686 / 3179 | 10.3 [8.0 11.5] s |
| 8, re-run | cache / AA / wire | 3 each | 2 / 1 / 4 | 56, 178 / 79, 103 / 2378, 2986 | 0.1-0.3 / 0.1-0.2 / 8.4-10.1 s |

Percentiles as summary.mjs takes them (index floor(p n), the upper median on an even count); nearest-rank or interpolated medians move a p50 by 1 to 30 ms (wire G = 8: 2656 or 2671 against 2686), no reading. Every figure of §2's new table, the re-run paragraph, T5, the premise and docs/design/client.md's line matches.

* **The text's other numbers hold** (re-derived): wire's G = 8 stalls 1.2 to 3.4 s (1210-3358 ms); cache's 29 to 229 ms; 50 ms steps on frames already decoded 166 of 227 (cache, G = 8), 74 of 158 (wire), 86 of 86 (cache, G = 1); decoded steps' p50 31-34 ms on the run's host, 48-52 on the re-run's; 50 ms counts 20 to 32 on the re-run's; 852 MB / 268.4 MB = 3.17; the single step's saving 61 to 100 ms (K and M medians). `node lab/revisit-cost/summary.mjs` regenerates both committed summaries byte for byte; the copied rows equal the ledger's (`diff -q`).
* **The measure is the rows' own** (run.mjs line 94: decodedBefore is true when the frame's decode ended before the step's t0; line 173 stores it as a boolean on every row, so no row lacks it). Mutated: `!s.decodedBefore` to `s.decodedBefore` turns G = 1 cache into 49 stalls a pass; the summary reads the field.
* **The verdict holds against the rows.** T5 predicted that a fast scroll back waits where the decode per step passes the dwell; from the cache it does not (0 at G = 1, with a 227 ms decode against a 100 ms dwell: the refill ran ahead), from the wire it does. "Refuted for a fast scroll back" is the right label and scope; "a faster store is not the lever, keeping the frames is" is what the rows show, on this host.
* **B1 (blocker, the record only): `docs/queue/REVISIT-COST.md` still states the retracted reading.** Its Result item 5 ("G = 8 on about 10 either way"), item 6 ("the store is not the lever. The group length ... are") and its owner's paragraph ("it does not help at all in the middle of a group of eight") are unchanged on claude/work-ledger (last touched cef55cfa3, 12-05 23:00). The fix's brief and REVISIT-COST-REVIEW's B1 name "Result item 5, the owner's paragraph"; the fix corrected the evidence and wrote a new paragraph in its own status file but left the row's own record, which the owner reads, saying the opposite. CLAUDE.md: a retracted claim is corrected in place. REVISIT-COST-FIX-2 appended.
* M1: §2's Scope paragraph still reads "One cloud host"; cell S now has a second (the re-run). One clause. Carried in REVISIT-COST-FIX-2's brief.
* M2 (not a fix): "time stalled a pass" sums each stall step's whole time, paint included (about 30 ms a step on this host). From the wire that is about 0.1 of 10.3 s; from the cache at G = 8 it is about a third of its 0.3 s. The comparison does not move; a reader of the cache's 0.3 s should know it is an upper bound on the wait beyond paint.
* M3 (not a fix): T5's reading-pace half (few or no waits at a reading pace) has no cell; the label "refuted for a fast scroll back" already keeps to what was run.
* Comment budget ok; gate not run (lab summary script and docs, no product file; the fix's note on the container's missing WASM build stands).

## Result

1. REVISIT-COST-FIX closes REVISIT-COST-REVIEW's blocker in the evidence: every S figure re-derived blind from the rows matches §2, the re-run's three passes too, and both summaries regenerate byte for byte.
2. The rewritten verdict follows the rows: T5 refuted for a fast scroll back; the read is not the lever, keeping the frames is (8.4 s against 0 a pass at G = 1, 10.3 against 0.3 s at G = 8, on `LTE`); docs/design/client.md §4's moved line says the same.
3. One blocker, on the ledger only: REVISIT-COST.md's Result items 5-6 and owner's paragraph still carry the old reading. REVISIT-COST-FIX-2 (a few lines, in place) and its review appended.
4. Fixtures and limits, unchanged: two 4-vCPU cloud hosts, headless Chromium, software AV1 decode and GPU, CPU-bound during a refill; `dbts_b1` at Q 8, G = 1 and 8, 50 frames; one relay form (`LTE`), no radio; 20-21 passes an arm, 3 on the second host. Nothing for a phone.
5. No owner decision.

**For the owner, in plain words.** I checked the corrected scroll test from the raw rows, without looking at the script first, and got the same numbers: scrolling fast back over frames kept on the device, the viewer waits nearly never (no waits with single frames, three short ones of under a tenth of a second with groups of eight); fetching them again over a mobile-like link, it stalls about eight to ten seconds a pass. So the new conclusion stands: the device's storage speed does not matter, keeping the frames does. One thing is left: the first run's own summary in the queue still says the old, wrong conclusion ("does not help at all in the middle of a group of eight"), and that is the text you would read. A short follow-up row corrects it in place. These are cloud numbers; no phone has been measured.
