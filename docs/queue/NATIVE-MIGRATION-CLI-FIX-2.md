state: done
started: 2026-12-21 17:37 UTC
heartbeat: 2026-12-21 18:16 UTC
by: 2jXYYZJ2
outputs: claude/native-migration-cli, 3687932f5, PR 585

## Resume

2026-12-21 18:05 UTC: ba09ff0c1: 11 cells all as cells.sh expects (rows/2026-12-21-fix-2). Loopback mutants Y1-Y4, X1, X4, X5, X9 each killed by the named test. Running: cellmut.py (X3, X7, X5, X9, Z1 under cells.sh). Next: noswitch.sh (shaped, no switch), gate --brief, README rerun section, line doc, PR 585 body, done.
2026-12-21 17:46 UTC: b55334fea pushed: B2 fix (Net::Read), 3 new tests, bound from socket (X9), cells.sh, n1/n2. Loopback mutants first pass: Y1-Y4, X1, X4, X5, X9 killed; X3, X7 survive loopback (cells.sh's job). Next: named-kill rerun (scratchpad mut2.py), then cells.sh on 11 cells, emumut X3/X7 under cells.sh, noswitch.sh, comment budget, gate, README rerun section, line doc.
2026-12-21 17:39 UTC: Claimed 17:38; on claude/native-migration-cli at 869064c20. Next: B2 (Net::Read per media read moves the quiet), tests for B2/m1/m2, the dial row's bound read from the socket (X9), cells.sh asserting the 11 cells (X3, X7), n1/n2 in README; then mutants (review's mut.py/emumut.py + own), noswitch.sh, cells.
2026-12-21 17:37 UTC: claimed. Next: the brief.

## Result

All of the review's findings are closed on `claude/native-migration-cli` up to `3687932f5` (PR 585, updated, not merged). The server and the client are unchanged.
B2 is closed: the stall trigger's silence now ends at every media read, not only at a frame's first and last byte. Test `a_frame_slower_than_the_silence_is_no_change` covers it, using a relay that waits 1 ms after each datagram. A shaped run with no switch (link a at 4 Mbit/s, 937 ms pace and fill) wrote 0 `change` rows; the review measured 6. m1 and m2 are closed by new loopback tests (a dark path under a 50 ms pace; injected send errors on the old and the current socket).
m3: the dial row's `bound=` is now read from the socket, so X9 fails the existing C0 test. The new `cells.sh` runs the 11 emulated cells and checks the rows each must show. All 11 pass (rows/2026-12-21-fix-2/), and it kills X3, X5, X7, X9 and one mutant of my own (Z1).
Loopback mutants: the review's X1, X4, X5 and X9 and four of my own (Y1 to Y4) are each killed by the named test; list in docs/queue/NATIVE-MIGRATION-CLI-FIX-2/mutants.txt. 16 tests pass and the comment budget is ok.
n1 is noted in the README's §Rows. For n2, `--zero-rtt` is now refused outside `--mode reconnect`.
Not run here: `scripts/gate.sh` stops at its prerequisites because wasm-pack is not in this container, so the WASM pkg is missing; no gate step builds `lab/switch-client`.
Fixtures and limits: one cloud container, debug builds, synthetic 256 KiB random frames, unshaped veth (tbf only on the no-switch runs), one run per cell; no device, no time claimed.
For the owner: the tool no longer reports a network change on a slow link where none happened. Each earlier fix is now checked by something that fails on its own: a test, or the emulator script's expected rows. Nothing is needed from you before the next review.
