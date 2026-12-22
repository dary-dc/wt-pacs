state: done
started: 2026-12-22 20:51 UTC
heartbeat: 2026-12-22 20:55 UTC
by: hTkmbQBu
outputs: claude/keep-ahead-depth eb3780dff, PR 656 (reviewed, not merged); docs/queue/KEEP-AHEAD-ONE-WAY-RERUN-REVIEW/

## Plan

Blind review of KEEP-AHEAD-ONE-WAY-RERUN on `claude/keep-ahead-depth` at `eb3780dff` (PR 656), by §Reviews.
1. Page before rows: §9.2's commit time against the first counted row's stamp; the rig unchanged after it.
2. Rows are what §9.2 says: 128 visits, rounds 31-38, arms and cells, seeded order, voids.
3. Summary recomputed by a separate script from `one-way-rerun.jsonl`; medians against §9.2.1 and design.md's line.
4. The fix under every arm: each row's congestion field `cubic-restart`; the no-stop patch on K2C and K2O only.
5. K2O below its best: its patch against its §9 form, any setting the rerun changed unnoticed.
6. Docs: comment budget, links, scope of the claim (fixtures), the corrections §7.1, §9.1.
Ends "ready to merge: claude/keep-ahead-depth, <commit>" (not merged) or fix rows appended.

## Resume

2026-12-22 20:52 UTC: 2026-12-22 20:52 UTC: checks 1-4 pass (page pushed 20:12:10 before 20:16:18; 128 rows recomputed, all medians match; cubic-restart all rows, one shared server pair; patches apply on 55da266aa, no stopFrames in K2O). Next: docs diff (design.md, corrections m1 n1 n2), budget, links; then result.
2026-12-22 20:51 UTC: claimed. Next: the brief.

## Result

Done 12-22. Ready to merge: claude/keep-ahead-depth, eb3780dff (PR 656, draft, into claude/release-v0; not merged).
Blind review: §9.2 pushed 20:12:10 UTC before the first counted visit (20:16:18); rig, patches and summary.py unchanged after it.
Rows as §9.2 says: 128, rounds 31-38, 8 per arm-cell, four Williams orders each twice, none void, cubic-restart in every row.
Recomputed by a separate script (recompute.py) from the steps and arrivals: every median, difference and floor in §9.2.1 agrees; K2O passes (SCROLL −800, JUMP −0, JUMPMOVE −2 against a 30 ms floor), K2C fails (+78, +80); no jump at 900 ms or more.
The fix under every arm: one server pair from BASE serves all four arms; the four patches apply on 55da266aa and leave no stop call. K2O is not below its best: it ties N on both jumps.
No blocker. n1 (3.7 → 3.8 MB on the jump mid-move), n2 (overflow median 365.5-367.5, not 366 in every arm), replacement text in docs/queue/KEEP-AHEAD-ONE-WAY-RERUN-REVIEW/findings.md; no fix row (roundings). docs/lines/client.md's "blind review is next" is stale; the next row on the branch updates it.
Checks: comment budget, personal paths, lab absence ok; links the base's 3; gate --quick stops at the WASM prerequisite (gate.log); no product code changed, nothing to mutate.
Fixtures: one series dbts_b1-q8-g8, one lossless relay link (20 Mbit/s, 40 ms, 170-packet queue), one 4-vCPU container, headless Chromium; no phone.
In plain words: the re-run was set up before it ran, and its numbers check out. With the server's earlier sending pace, downloading ahead only while the reader scrolls one way saves 0.8 s on a scroll and makes no jump slower.
Owner: T1 (switch the server to cubic-restart) and, with it, whether the one-way 2 s keep becomes the default.
