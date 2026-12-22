state: done
started: 2026-12-22 19:40 UTC
heartbeat: 2026-12-22 19:44 UTC
by: XoCJw7jR
outputs: claude/work-ledger 6234e748e: docs/queue/KEEP-AHEAD-DEPTH-FIX-REVIEW/; reviewed claude/keep-ahead-depth aff8798f5, PR 656

## Plan

Blind review of `claude/keep-ahead-depth` `155ce6e33..aff8798f5` (PR 656) against KEEP-AHEAD-DEPTH-REVIEW's page.
(1) B1, m1, m2, m3, n1: each read in the corrected page, closed or answered. (2) §9's order: its push before the first
counted visit, from GitHub's activity log against the rows' `t`. (3) The rows are what §9 says: own recompute of
`one-way.jsonl` (medians, slow-mode counts, voids, the §1 rule's floor), not `summary.py`. (4) The arm below its best:
`one-way-arm.patch` read against §9's definition (two steps the same way; dropped on a turn or a jump), JUMPMOVE as
written, voids by arm. (5) Nothing outside the brief changed; comment budget; no private names. Ends "ready to merge:
branch, commit" or fix rows appended to `queue-measure-2026-12-22.md`. Outputs in `docs/queue/KEEP-AHEAD-DEPTH-FIX-REVIEW/`.

## Resume

2026-12-22 19:43 UTC: checked: order (§9 pushed 18:51:36, first counted 19:02), rows recompute, patch matches its definition (3 mutants caught), B1/m1-m3/n1 closed; next: page + findings, verdict
2026-12-22 19:40 UTC: plan pushed; next: read the corrected page (B1, m1-m3, n1), §9 order, recompute one-way.jsonl
2026-12-22 19:40 UTC: claimed. Next: the brief.

## Result

Done 12-22: `claude/keep-ahead-depth` `aff8798f5` (PR 656, draft) reviewed blind; **ready to merge: claude/keep-ahead-depth, aff8798f5** (not merged). Page `docs/queue/KEEP-AHEAD-DEPTH-FIX-REVIEW/page.md`.
B1, m1, m2, m3, n1 of the first review each closed in place. §9 pushed 18:51:36 UTC (GitHub's activity log), first counted visit about 19:02:11; §9 unchanged after.
Every number in §9.1 recomputes from `one-way.jsonl` by an independent reading (`recompute.py`), and the overflow lead from all three runs (`prior.py`).
The arm is its definition: a model check over the trace paths, 52 wants match; three mutants (keep after one step, a jump or a turn keeping the count) each fail it.
Minor, no verdict moves: m1 §9.1 omits K2C passing all four cells by the letter (its JUMP pass rests on 3 voided visits, all slow; with voids kept both K arms fail, Z either way), and JUMPMOVE's 226 ms floor cannot show a 50 ms cost; m2 on JUMP K2O differs from N only by the capped stop, so its loss is the stop's; n1 "N's 584 to 601" mixes N2 (69 to 99 ms against N); n2 102 ms assumes 1 500-byte packets.
Action: one dated sentence on KEEP-AHEAD-ONE-WAY-RERUN's brief: K2O and K2C on the stop STOP-KEEP-REACH leaves, §7.1 and §9.1 corrected and `docs/lines/client.md` updated with §9.2.
Fixtures as the page's: `dbts_b1-q8-g8`, 20 Mbit/s, 40 ms, 170-packet relay queue, 4-vCPU container, headless Chromium, software decode; no phone. No gate run here (no product change; comment budget ok).
In plain words: the fixes are in and the extra setting was tried fairly; it lost by one slow far jump in seven, luck-sized, and on that jump it differs from today's only by the separately-examined "stop" change, so its second try waits on that. Nothing in the product changes.
