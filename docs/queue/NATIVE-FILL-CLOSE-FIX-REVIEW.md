state: started
started: 2026-12-23 17:15 UTC
heartbeat: 2026-12-23 17:18 UTC
by: Jp5tLfPb
outputs: (none yet)

## Plan

Blind review of `claude/native-fill-close` (PR 765) against NATIVE-FILL-CLOSE-FIX's brief and §Reviews; this session wrote none of it.
(1) Read the diff against `claude/release-v0`: nothing outside the brief (close on every exit, bounded `wait_idle`, one test, gate, line doc).
(2) Rerun the claim: `client/native/tests/exit.rs` passes on the fix, repeated; fails on `claude/release-v0`'s `client/native` code.
(3) Redo the mutants: no `wait_idle`, the error path not closing; each must fail the test.
(4) Look for the simpler form (e.g. close+wait_idle inline in `main` vs a new async `close`) and for side effects in `view.rs`/`window.rs`.
(5) Read CI's gate on the branch; run what the container can (`gate.sh --quick --no-browser`).
Ends "ready to merge: branch, commit" or blockers with their fix row and its review appended to the queue file.

## Resume

2026-12-23 17:18 UTC: findings.md and fix rows pushed (8e24eacf5). Running: gate --quick --no-browser --parts native,lab (log beside findings). Next: commit gate log, ledger done --state done.
2026-12-23 17:18 UTC: Reruns: fix 0/20 fail; release-v0 src 10/10 fail; no-wait 10/10 fail; 0 ms bound 0/10 fail (test can't tell the bound). B1 found: lab/window-harness/src/bin/cold_fill.rs:96 'session.close();' now an unawaited future, close never runs (rustc warns). Next: gate --quick --no-browser --parts native,lab, CI read, findings + fix rows.
2026-12-23 17:15 UTC: diff read (bdaa7f1a0 vs release-v0): 6 files, inside the brief. Next: rerun exit.rs on the fix (repeated), on release-v0's client/native, and on mutants (no wait_idle; error path not closing) in /tmp/claude-0/rv; then gate --quick --no-browser --parts native,lab; CI run read.
2026-12-23 17:15 UTC: claimed. Next: the brief.

## Result
