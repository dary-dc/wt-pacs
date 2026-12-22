state: done
started: 2026-12-22 03:40 UTC
heartbeat: 2026-12-22 03:46 UTC
by: 2Ssh2acF
outputs: docs/queue/CLIENT-DEFECTS-FIX-2-REVIEW/findings.md; reviewed claude/client-defects-fix a2efac65e, PR 621

## Plan

Decides: whether `claude/client-defects-fix` `a2efac65e` closes B1 and m1 of `docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md`, nothing else changed.
Checked by, in order: the diff `29f66f1fc..a2efac65e` (only the fix line, the tests, the line doc); the new B1 test fails on
`29f66f1fc`'s controller and with the fix line reverted; m1's `i === current` -> `k === current` mutant now fails; other mutants of
the fix line (guard dropped, no ack, no count) redone; client suites green; comment budget; the gate where this container can run it.
Ends "ready to merge: branch, commit" or, being the second round, `blocked` for the owner with the findings.

## Resume

2026-12-22 03:45 UTC: findings pushed (no blocker, ready to merge a2efac65e); next ledger.py done
2026-12-22 03:40 UTC: claimed. Next: the brief.

## Result

No blocker: B1 and m1 of docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md closed on claude/client-defects-fix a2efac65e (PR 621, draft); nothing else changed (one guard line in take, one new test, the C3 test's own-repaint wait, the line doc).
Measured here (node 22.24.0, this container): controller 79/79; the new test fails on 29f66f1fc's controller and with the guard removed (painted: htj2k-level); m1's i->k mutant now fails C3's test; other client suites green; comment budget ok.
Survives: the guard without its ack or its count (n1, the same gap as the exactSlices line above it); has(i) for has(k) is equivalent while level pictures are never checked false (theory).
Not run: scripts/gate.sh --quick stops at prerequisites (no built WASM client, not installed per procedure step 6), log docs/queue/CLIENT-DEFECTS-FIX-2-REVIEW/gate.log; the merging session's merged-tree gate is the first full gate (n2).
Findings: docs/queue/CLIENT-DEFECTS-FIX-2-REVIEW/findings.md. Not merged (the row says not merged); docs/lines/client.md left as the fix row wrote it (its branch, not this row's).
ready to merge: claude/client-defects-fix, a2efac65e
For the owner: the fix stops a low-resolution preview from being painted over a slice whose full image failed its exactness check, when the preview happens to arrive after the failure; the slice now stays blank with its NOT EXACT mark in either order. Two small test gaps remain and do not affect what a reader sees.
