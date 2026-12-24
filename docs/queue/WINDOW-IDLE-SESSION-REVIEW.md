state: done
started: 2026-12-24 07:59 UTC
heartbeat: 2026-12-24 08:07 UTC
by: cBLQgpRf
outputs: docs/queue/WINDOW-IDLE-SESSION-REVIEW/findings.md; ready to merge claude/window-idle-session 8ee5938d6 (PR 815)

## Plan
Blind review (§Reviews, code) of `claude/window-idle-session` 8ee5938d6 (PR 815) against WINDOW-IDLE-SESSION's brief and plan.
1. Diff against its base `claude/idle-session-redial` (PR 814): nothing outside the brief changed (window.rs, view.rs, a
   branch-only workflow, docs).
2. Rerun the claim here: `cargo test -p native-client view::tests::the_windows_downloader_answers_after_an_idle_timeout`
   (window feature off), on the fix and on f37ce6283 (expect fail).
3. Mutants redone: one session (no redial); no wait for a non-empty want (dial while idle); no `jobs.is_closed()` arm.
   Each one the test should or should not kill, said.
4. Simpler form: option (a) `sessions` reuse, as the worker argued; any smaller loop.
5. CI runs 51538063968 / 51539102795 read; docs read against the code.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 08:00 UTC: plan pushed; diff read (view.rs redialling, window.rs one line, branch-only workflow, docs). Next: cargo test -p native-client the_windows_downloader in worktree /tmp/rv (origin/claude/window-idle-session), then mutants.
2026-12-24 07:59 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: claude/window-idle-session, 8ee5938d6 (draft PR 815; it carries PR 814's 04ade207c).
Scope: view.rs (`redialling`, `download` borrows `done`), window.rs one call, a branch-only workflow, three docs; nothing outside the brief.
Rerun (behaviour only; this container, loopback, in-process server idle 300 ms, a 4-frame synthetic AV1 series): `-- decode:: view::` 14/14 pass. CI 51538063968 (one session) red, 51539102795 (fix) green, read.
Mutants on the new test: one session killed; no wait for a non-empty want survives (m1); `jobs.is_closed()` arm removed survives (m2).
Scratch merge onto claude/release-v0 (038bcce4f): no conflict, comment budget ok, line docs within size, no new clippy warning. Product part not run (no wasm-pack).
Minors, no fix row (none a defect): m1 "an idle viewer holds no session" untested for the window; m2 the decoders-gone arm untested; m3 no pause between redials (theory); n1 a failed redial still ends the window.
Findings: docs/queue/WINDOW-IDLE-SESSION-REVIEW/findings.md.
For the owner: the desktop viewer no longer closes itself after the reader pauses about 30 seconds; it reconnects on the next image asked, reproduced here. Ready to merge; two safety lines lack a test, and a network that is down when the reader returns still closes the window.
