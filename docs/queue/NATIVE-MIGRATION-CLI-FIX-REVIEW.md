state: done
started: 2026-12-21 16:30 UTC
heartbeat: 2026-12-21 16:55 UTC
by: hWCnawLr
outputs: findings docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/ on claude/work-ledger; PR 585 reviewed at 869064c20, not merged; FIX-2 rows appended

## Plan

Decided by the brief: blind review of `claude/native-migration-cli` at 869064c20 (PR 585) against
`docs/queue/NATIVE-MIGRATION-CLI-REVIEW/findings.md`; nothing merged, no branch of mine, the fix row's notes not read first.
1. Each finding (B1, M1-M3, m1-m4): read the diff d86ab0b3a..869064c20 at that finding's code; closed, partly, or open.
2. Tests: run them; mutants of my own on each fix (B1 silence base, M1 ask stamp, m1 refusal end, m2 retry, m3 udp_rx,
   C0, send error); each must turn a test red, a survivor is a finding.
3. Emulated check re-run (`emulate.sh`, network namespaces); if refused, the exact error.
4. Comment budget; the modes differ only in the move (diff the reconnect and migrate paths after the change).
5. Findings in `docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/findings.md`; result, done.

## Resume

2026-12-21 16:48 UTC: 17:15 emulated rerun: 11 cells as the README says (none-os-fill dies as documented); emulator mutants X3 X5 X7 X9 running; next: findings file, done
2026-12-21 16:40 UTC: 17:00 mutants X1-X9: 7 survive loopback (scratchpad); emulated rerun of 11 cells running into scratchpad emu/; next: emulator mutants X3 X5 X7, findings file
2026-12-21 16:32 UTC: 16:45 reading 869064c20 done (13 tests pass); my mutants X1-X9 running (scratchpad mut.py); next: emulate.sh rerun, budget, findings file
2026-12-21 16:30 UTC: claimed. Next: the brief.

## Result

Blind review of PR 585 at 869064c20: blocker B2 open, so not merged (nothing here merges).
Closed: M1 (asks stamped at the write), M2 (C0 `--mode none`, E-err's send error), M3 (a test per surviving mutant), m1, m4;
m2 and m3 closed but held only by the emulator's rows. B1 closed for the case it named (pace > silence, tested).
B2 (measured): the silence moves only at a frame's first and last byte, so a frame slower than `--silence-ms` is a false
change: 4 Mbit/s shaped link, no switch, E-err's 937 ms pace, 6 frames of 256 KiB gave 6 `change silence` and 6 moves.
m1-m3: 7 of my 9 mutants pass every test (X1, X2, X4 seen nowhere; X3, X5, X7, X9 only in emulated rows). n1-n3 notes.
Re-run: 13 tests pass; 11 emulated cells as the README says (C0 on a fill dies, as documented); comment budget ok;
the modes still differ only in the move. Fixtures: cloud container, debug builds, veth namespaces, unshaped but one tbf run.
Findings, rows, mutants: docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/ on claude/work-ledger. Appended NATIVE-MIGRATION-CLI-FIX-2
and its review. Line doc not touched (the output branch is not this row's; FIX-2 updates it).
For the owner: the fixes landed, but the stall trigger still mistakes a slow frame for a dead path; until FIX-2, E-err
results on links slower than about 7 Mbit/s (256 KiB frames, 300 ms silence) would count false changes.
