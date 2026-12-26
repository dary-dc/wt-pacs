state: done
started: 2026-12-26 05:04 UTC
heartbeat: 2026-12-26 05:10 UTC
by: YFsc9rMb
outputs: claude/links-from-recordings 0c12a0c78, PR 962 (reviewed, not merged); findings on claude/work-ledger 69e88d371

## Resume

2026-12-26 05:09 UTC: B2 mutants redone on W3 (shift fails new rule, passes old; half rate fails; committed passes); C100 rescored 1 of 3. Next: merged-tree checks, CI read, findings
2026-12-26 05:05 UTC: B1 recomputed (falls_by_change and an independent float version agree: 14.1 %, 45/125, 43/122, 87/380). Next: B2 mutants on W3 (shift 50 ms, half rate, old rule under shift), then scope and gate checks on the merged tree
2026-12-26 05:04 UTC: claimed; fix 09bd9a1b3..0c12a0c78 under review. Next: recompute B1 from the logs, redo B2's mutants, diff scope
2026-12-26 05:04 UTC: claimed. Next: the brief.

## Result

Done, no blocker: claude/links-from-recordings at 0c12a0c78 (PR 962, draft), not merged. Ready to merge: claude/links-from-recordings, 0c12a0c78.
B1 recomputed from the 16 driving logs (M): a 2x fall at 14.1 % of 26 943 ordinary seconds, 36 % (45/125) after 5G -> LTE,
35 % (43/122) after LTE -> 5G, 23 % (87/380) after a cell change alone; an independent float count agrees to rounding.
B2's mutants redone on W3 (M): as committed passes; arrivals binned 50 ms late fail (worst bin 208) and pass the old total
rule; half the opportunities fail. C100 rescored from its rows: 1 of 3 (2 of 3 registered), nothing else moves.
m1 (runs' time) and m2 (lte-driving-2012) handled; nothing outside the findings changed.
Merged --no-ff onto claude/release-v0 2c2fc1849: links 3 unresolved (as the base), comment budget ok, line docs within
12 288 bytes; the local gate stops at its WASM prerequisite; CI on 0c12a0c78 all success.
Minors: n1 transport.md is at exactly 12 288 bytes; n2 falls_by_change.py repeats rate_log_steps.py's loop.
The line doc was not touched: it is at its size limit and the reviewed commit stays the one named.
Findings, redone mutant rows, gate log: docs/queue/LINKS-FROM-RECORDINGS-FIX-REVIEW/.
For the owner: the fix says what the data says — switching between 5G and LTE makes a sharp drop about two and a half
times as likely — and the replay check now really checks every tenth of a second. Both verified; the branch can merge.
