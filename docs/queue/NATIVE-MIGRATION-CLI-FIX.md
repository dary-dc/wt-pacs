state: done
started: 2026-12-21 15:52 UTC
heartbeat: 2026-12-21 16:28 UTC
by: Sk77yqqs
outputs: claude/native-migration-cli 869064c20, PR 585 (draft, updated)

## Resume

2026-12-21 16:28 UTC: 17:35 869064c20: fixes, tests, emulated rerun (rows/2026-12-21-fix), README, line doc pushed; mutants all killed (m2, m3 in the emulator); gate running; next: PR 585 body, status files, done
2026-12-21 16:16 UTC: 17:00 4a15141b8 pushed (every send error reported); emulated cells running; next: rows into lab/switch-client/rows/2026-12-21-fix/, README, line doc, mutants.txt + gate log in docs/queue/NATIVE-MIGRATION-CLI-FIX/, PR 585 body
2026-12-21 16:12 UTC: 16:45 b15e6c450: fixes, 13 tests, mutants all killed but m2 (emulator only); next: emulate 7 cells + C0 + E-err + B_LATE m2 cell into lab/switch-client/rows/2026-12-21-fix/, then README, line doc, PR 585
2026-12-21 16:01 UTC: 16:20 fixes and 13 tests pushed at 19b4771f1 (claude/native-migration-cli); next: mutants (R1-R4, R7, R8, B1, M1, m1, C0, send error), then emulate.sh m4 and re-run 7 cells + C0 + E-err
2026-12-21 15:54 UTC: claimed 15:55; on claude/native-migration-cli d86ab0b3a; next: fix B1 M1 m1-m3 M2, tests M3, emulate m4
2026-12-21 15:54 UTC: claimed; reading the code and the findings; next: fetch crates, fix B1 M1 m1-m3 M2, tests M3, emulate m4
2026-12-21 15:52 UTC: claimed. Next: the brief.

## Result

Every finding of NATIVE-MIGRATION-CLI-REVIEW closed in `lab/switch-client/` on `claude/native-migration-cli` (869064c20, PR 585 updated, not merged); server and client unchanged.
B1 the silence counts from the oldest owed ask's write and restarts after each change; M1 asks stamped at their write; m1 a refusal ends its frame (a fill, its range); m2 the new source kept only once the move or dial succeeds; m3 `udp_rx` once per connection.
M2: `--mode none` (C0, unbound) and E-err's send error. Measured: quinn's own socket drops every send error but WouldBlock (quinn-udp 0.5.16), so the client sends through its own handle and writes each failure as `send_error`.
M3: 13 tests (5 before; a loopback relay that goes dark); 17 mutants all killed, 15 by tests, m2 and m3 by an emulated failed-dial cell: `docs/queue/NATIVE-MIGRATION-CLI-FIX/mutants.txt`.
m4: emulate.sh deletes link a's address and moves the route once an ask is owed; rerun 7 cells + C0 pace/fill + E-err at 937 ms + a failed dial, rows in `lab/switch-client/rows/2026-12-21-fix/` (one run each, unshaped veth, debug builds, 64 x 256 KiB synthetic frames; no time claimed).
Results there: ENETUNREACH at the first send after the address went (the protocol's I4, emulated); all cells done except C0 on a fill, which died at quinn's 30 s idle timeout.
Gate --quick --no-browser stops at its prerequisites (no WASM pkg here), as for the review; no gate step builds lab/switch-client. Comment budget ok.
For the owner: the tool now runs every arm the measuring plan names, including "do nothing" and "move when a send fails", and its timings are written when things happen.
The bug that made it move on every slow ask is gone, and each fix has a test that fails when the fix is removed.
One thing for the plan: leaving the connection alone survives a network switch only if the phone sends something next; during a download it sent nothing and the connection died after 30 s.
