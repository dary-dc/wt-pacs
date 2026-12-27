state: done
started: 2026-12-27 00:46 UTC
heartbeat: 2026-12-27 00:52 UTC
by: fZhnK7zk
outputs: docs/queue/CAPACITOR-SHELL-REVIEW/findings.md; ready to merge: claude/capacitor-shell, 4604f057e

## Plan

Decided by the brief: a blind review of CAPACITOR-SHELL (PR 1022, `claude/capacitor-shell` at 4604f057e), by §Reviews.
1. Theory before the run: the commit adding the theory (39270ce81) is an ancestor of the counted run's commit (db7667328) and older than the run (`gh api` run created_at).
2. Rows are what the page says: read `lab/shells/capacitor/rows/run-52001945640/`; recompute pass counts and every frame hash against the server's hashes with `summary.py` and by hand.
3. QUIC client in the app's process on both systems: the socket-owner row per system, and how `run.sh` gets it (not a stand-in).
4. The counted run read through `gh api`: conclusion, head sha, artifact; the mutants failed as named.
5. Each statement on Capacitor opened at its source (Capacitor's docs and source at the pinned 9.2.1).
6. Code: nothing outside the brief changed; workflow rules (push to own branch, contents: read, pinned actions); the simpler form looked for.
7. Scratch-merge onto `claude/app-docs-gather`, comment budget and line-doc size there.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-27 00:52 UTC: 2026-12-27 00:52 UTC: findings pushed (docs/queue/CAPACITOR-SHELL-REVIEW/findings.md): no blocker, six minors; ready to merge claude/capacitor-shell 4604f057e. Next: done.
2026-12-27 00:48 UTC: 2026-12-27 00:48 UTC: theory 39270ce81 before build and every run (first run 18:50, page 18:46); counted run 52001945640 at db7667328 success; committed rows byte-equal to its artifacts; summary.py recomputed equal; page table matches rows. Next: seeded order, QUIC owner method, Capacitor 9.2.1 sources, workflow rules, scratch merge.
2026-12-27 00:46 UTC: claimed. Next: the brief.

## Result

Done: blind review of CAPACITOR-SHELL (PR 1022, `claude/capacitor-shell` at 4604f057e); no blocker. Findings: `docs/queue/CAPACITOR-SHELL-REVIEW/findings.md`.
Theory 39270ce81 pushed before the build and every run (first run 51992581053, 18:50). Counted run 52001945640 at db7667328 (2 rounds), all jobs green; the committed rows are byte-equal to its artifacts; summary.py reruns equal; the seeded order recomputes; every fill 56/56 exact and on-demand 3/3 on every arm, readback hashes one set per arm as the page says.
QUIC in the app's process: Android, every UDP socket of the app's uid in its main process and no relay fallback note in the run's full logcat; iOS, the UDP socket held by the app and by no WebKit process, whole relay logs on return and on-demand showing QUIC. The key mutant fails as named on both.
Capacitor 9.2.1: the npm tarballs match the lock's integrity; every quoted statement found verbatim in its source.
Scratch merge onto `claude/app-docs-gather` clean: comment budget, line-doc size ok, no new unresolved link; the gate stops at its prerequisites here (no WASM build); CI's gate did not run.
Six minors (m1 unnamed first run; m2-m3 the QUIC proof's scope; m4 theory's Android start order and a Range nuance; m5 runner paths in the personal-path step, red on the base already; m6 iOS lab shell silent if the relay fails) for the gathering row. The line doc `docs/lines/app.md` is on the reviewed branch and is not this row's to push.
ready to merge: claude/capacitor-shell, 4604f057e4295f8bc597df96acbdc4c65b0bc9bd
For the owner: the Capacitor trial is sound. Its numbers come straight from the CI run's own files and recompute, the network part really ran inside the app on both systems, and what it says about Capacitor matches Capacitor's code. A few wording and method points are listed for the next tidy-up; none changes the verdict that our viewer works unchanged inside a Capacitor app on an emulator and a simulator.
