state: done
started: 2026-12-22 17:12 UTC
heartbeat: 2026-12-22 17:15 UTC
by: ARsy7SXS
outputs: claude/work-ledger c940f2aa4 findings; claude/waste-transport 811171d78 line doc; PR 631

## Resume

2026-12-22 17:14 UTC: findings pushed at c940f2aa4: ready to merge at 65855e8c4, m1-m2 as WASTE-TRANSPORT-ROUNDING; next the line doc on claude/waste-transport, then done
2026-12-22 17:13 UTC: claimed; reviewing ef6590a62..65855e8c4 on claude/waste-transport against findings n1-n4, recomputing from lab/transport-waste/rows
2026-12-22 17:12 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22, blind: PR 631's units correction (`ef6590a62..65855e8c4` on `claude/waste-transport`, docs only) read against WASTE-TRANSPORT-FIX-REVIEW's n1–n4; findings in `docs/queue/WASTE-TRANSPORT-UNITS-REVIEW/findings.md`.
n1–n4 closed: every changed number recomputed (*derived*) from `lab/transport-waste/rows` (KiB ÷ 1024 = MiB, × 1.024 ÷ 1000 = MB) and `sizes.json`: relay 16.9 (11.8) MB, loopback 16.0–17.1 (9.2–11.4), lever 12.5 (3.9); ratios 7× (20×) relay, 7–8× (16–24×) loopback; products 85/63/59/19 GB; ACKs 350–354; plain words say memory and a fresh server's session. Nothing else moved; comment budget green; gate not run (docs only).
Minor, appended as WASTE-TRANSPORT-ROUNDING and its review: m1 L-on's exact median is 16.9 MB (16 552 KiB), quoted 17.0 twice (a double rounding); m2 WT's exact relay range starts at 15.9 MiB, not 16.0 (pre-existing). No verdict moves.
Fixtures as the page: one session at a time, synthetic dbts_b1-sized series, loopback and one lossy 20 Mbit/s 40 ms relay; no run here.
ready to merge: claude/waste-transport, 65855e8c4 (not merged, as the row says).
For the owner, in plain words: the unit fix is right — every corrected figure comes out of the raw rows — and no conclusion changes. Two numbers are off by one in the last digit; a small row fixes them.
