state: done
started: 2026-12-27 00:44 UTC
heartbeat: 2026-12-27 00:51 UTC
by: CiE6sSWb
outputs: claude/work-ledger b6e5c6d67 (findings); reviewed claude/list-under-cubic 25ae007c3, PR 1041

## Resume

2026-12-27 00:49 UTC: lab-levers lib 246 pass at 25ae007c3; ratios T 1.075 B 1.068 L 1.000 recomputed; relay medians match. Next: lever mutants (server.rs planner, planner.rs listed), default lib tests, findings.
2026-12-27 00:44 UTC: claimed; read: server diff vs target is lab flag only (listed() read at one site, server.rs:594). Next: cargo test lab-levers in /tmp/wt-rev at 25ae007c3, lever mutant, ratios from rows, page diff ad46ded20..25ae007c3.
2026-12-27 00:44 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: `claude/list-under-cubic`, `25ae007c3` (PR 1041, draft, into `claude/list-in-the-product`); not merged.
The branch holds its target's tip `13df05f20` (a fast-forward). Lib tests: 220 default and 246 with `lab-levers`.
The lever's test passes 3 of 3, and two mutants fail it, 40 of 40 begun: the lever not read, and `listed()` not reading the flag.
The server diff against the target is the lab-only flag alone, read at one site, so arm B is the bound alone.
Bytes arrived per byte needed, recomputed from set 1's rows (derived): T 1.075, B 1.068, L 1.000. The relay figures match.
The page's other set-1 numbers and its verdict are unchanged.
m1 (minor): `under_cubic_test.py` does not pin the denominator to the fixture.
Not run: the gate stops at its prerequisites (no WASM pkg). CI does not run on this base. Findings: `docs/queue/LIST-UNDER-CUBIC-FIX-REVIEW/findings.md`.
Fixtures: one cloud container; set 1's rows only (r150, 600 × 50 000 B, 20 Mbit/s relay, 170-packet queue).
For the owner: the fix is right. The measuring branch builds on the list's fixed code, and the new measure of bytes sent twice is computed correctly. The owed rerun on the fixed code (LIST-UNDER-CUBIC-ON-FIXED-TIP) can now start. The verdict is unchanged: the list stays off.
