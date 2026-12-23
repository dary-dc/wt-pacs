state: done
started: 2026-12-23 17:15 UTC
heartbeat: 2026-12-23 17:23 UTC
by: Jp5tLfPb
outputs: findings: docs/queue/NATIVE-FILL-CLOSE-FIX-REVIEW/findings.md; B1, fix rows NATIVE-FILL-CLOSE-FIX-2 and -REVIEW appended; PR 765 not merged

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

Done: one blocker, not ready to merge. Blind review of `claude/native-fill-close` `bdaa7f1a0` (PR 765): `docs/queue/NATIVE-FILL-CLOSE-FIX-REVIEW/findings.md`.
*Measured* (cloud container, loopback, `us_cine_smoke`, debug build, the branch's `exit.rs`): the fix 0/20 failed; `claude/release-v0`'s code 10/10; no-wait mutant 10/10; a 0 ms bound 0/10 (m1: the test shows the wait, not its length). Nothing over a lossy or long path.
B1: `lab/window-harness/src/bin/cold_fill.rs:96` calls `session.close();`, now an async fn: the future is dropped unpolled and the close never runs (rustc warns; the gate passes with the warning). Fix row NATIVE-FILL-CLOSE-FIX-2 (one `.await`) and its review appended.
Minors: m2 the error path's close untested; m3 `view.rs`/`window.rs` `?` exits do not close (outside the brief); m4 no CI ran on the branch, the gate's product part not run here. Gate native and lab parts green (`--quick --no-browser`).
NATIVE-LOAD-RUN is not held by B1: its driver uses `native-fill`, which the fix closes correctly; it should take FIX-2's commit too when there.
For the owner: the fix makes the native test client say goodbye to the server properly, and the rerun confirms it. But the change also silently broke the goodbye in one lab tool that calls the same function, so that tool now never says goodbye at all; a one-word fix is queued, with its own review.
