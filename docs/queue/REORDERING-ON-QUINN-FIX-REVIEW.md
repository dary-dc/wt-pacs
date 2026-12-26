state: done
started: 2026-12-26 05:38 UTC
heartbeat: 2026-12-26 05:40 UTC
by: cRHACosS
outputs: claude/work-ledger 4ad26394e (findings); reviewed claude/reordering-on-quinn 7b68ddb2f, PR 960, not merged

## Resume

2026-12-26 05:39 UTC: 05:50 UTC: B1, B2, m1, m2 numbers recomputed independently from rows.tsv at 7b68ddb2f (all match; end_rtt.py reproduces end_rtt.txt). Next: line-doc size, gate --quick, CI read, findings, done.
2026-12-26 05:38 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26. Blind review of `claude/reordering-on-quinn` 7b68ddb2f, PR 960 (the fix 837b519c7, 691ffc2a8, 7b68ddb2f): no blocker, not merged. Findings: `docs/queue/REORDERING-ON-QUINN-FIX-REVIEW/findings.md`.
B1 closed: BBR ±2 ms 1.16 sent for each needed (1.15–1.19, 7/7), 1.01 under p12; ±10 ms 2.66 → 1.60, fill halved; all recomputed from rows.tsv by an independent script.
B2 closed: every cell of §7's end-RTT table recomputed (BBR p12 +47 / +58 ms, p12t5/4 +40 / +25, none on j0 or loss1; Cubic r2 rounds 4–5 only); `end_rtt.py` reproduces `end_rtt.txt`; the fix's correction of the review's "no overlap" holds.
m1 (within 3.5 %, −3.37 %) and m2 (Cubic named) handled. Nothing else changed: the page, its two new files, one design.md line, one line-doc row.
Checks: line docs within size (transport.md 12 283) on a branch already containing `claude/release-v0`; comment budget ok; CI green on 7b68ddb2f; local gate --quick stops at prerequisites (no WASM package here).
Minors n1 (loss1 cells lack min/max), n2 (the 1.16 is against Cubic's clean fill; 1.15 against BBR's) for the gathering row.
ready to merge: claude/reordering-on-quinn, 7b68ddb2f
For the owner: the corrected reordering page now says what the numbers say. Light reordering costs our default controller 16 % more data, not nothing; waiting for 12 later packets removes that waste but leaves sessions on those links ending with a 25 to 60 ms longer round trip. Every figure was checked again from the raw rows and holds. The advice is unchanged: leave the settings as they are for now.
