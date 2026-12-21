state: done
started: 2026-12-21 18:24 UTC
heartbeat: 2026-12-21 18:52 UTC
by: kVE6ok2Q
outputs: docs/queue/NATIVE-MIGRATION-CLI-FIX-2-REVIEW/findings.md on claude/work-ledger; reviewed claude/native-migration-cli 3687932f5, PR 585 (not merged)

## Plan

Decided by the brief: a blind review of `claude/native-migration-cli` from `869064c20` to the fix's tip (PR 585), against
`docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/findings.md` and the FIX-2 brief; nothing merged, the server and the client
untouched. Steps, simplest first: read the diff whole; `cargo test -p switch-client`; each finding (B2, m1-m3, n1-n2) walked
to its closure; the review's `mut.py`/`emumut.py` mutants and mutants of my own against the new tests (and `cells.sh`);
`noswitch.sh` (shaped 4 Mbit/s, no switch: no `change` row); the 11 emulated cells via `cells.sh`; the comment budget;
whether the modes still differ only in the move. Output: `docs/queue/NATIVE-MIGRATION-CLI-FIX-2-REVIEW/findings.md` with
rows and scripts beside it. Checked by: each claim labelled measured/read/theory, fixtures named.

## Resume

2026-12-21 18:45 UTC: Y1 (B2 undone) on the shaped no-switch run: 7 changes (killed); W2/W4/W5 named. Running cellmut.py (X3 X7 X5 X9 Z1) from a scratch copy beside mut.py. Next: findings.md, done.
2026-12-21 18:40 UTC: cells.sh: 11 cells as expected; shaped no-switch (4 Mbit/s x3, 1 Mbit/s x1): 0 change rows; rows in NATIVE-MIGRATION-CLI-FIX-2-REVIEW/rows. Next: emulated mutants (cellmut.py, Y1 on the shaped run), W2/W4/W5 named, findings.
2026-12-21 18:34 UTC: 18:55 UTC: loopback mutants in NATIVE-MIGRATION-CLI-FIX-2-REVIEW/mutants.txt (W1 W3 W6 W7 survive). Next: cargo build, cells.sh 11 cells into rows/, noswitch.sh shaped, cellmut.py X3/X7/X5/X9/Z1, findings.
2026-12-21 18:27 UTC: 18:40 UTC: on claude/native-migration-cli 3687932f5; diff read, cargo test 16 pass. Next: mutants (review's mut.py + own), noswitch.sh, cells.sh 11 cells, comment budget, findings.
2026-12-21 18:24 UTC: claimed. Next: the brief.

## Result

No blocker: B2 and every finding of the fix review are closed on `claude/native-migration-cli` at `3687932f5` (PR 585); not merged.
B2: four shaped runs with no switch (4 Mbit/s ×3, 1 Mbit/s ×1, migrate and reconnect, pace and fill) wrote 0 `change` rows; with B2 undone the same 4 Mbit/s run writes 7. The new test kills it.
16 tests pass. `cells.sh` passes all 11 cells, and X3, X5, X7, X9 and Z1 each turn it red. The fix's and first review's loopback mutants are each killed.
Seven mutants of my own: W2, W4, W5 killed. W3 survives: m1, an old socket other than socket 0 is untested. W1, W6, W7 survive: n3, n4.
Notes: README's "no netem or tbf" is half wrong (tbf works here). The fix's `cellmut.py` needs `mut.py` beside it. The `--zero-rtt` refusal is untested.
The comment budget is ok. The modes still differ only in the move.
Findings: `docs/queue/NATIVE-MIGRATION-CLI-FIX-2-REVIEW/findings.md`; rows and scripts beside it. Fixtures: the cloud container, debug builds, synthetic 64×256 KiB series, unshaped veth or tbf, one run each, no device.
For the owner: the tool now counts the network as silent only when no bytes arrive at all, so a slow link no longer looks like a switch. Nothing here blocks using it. It has not run on a phone and measures nothing yet.
