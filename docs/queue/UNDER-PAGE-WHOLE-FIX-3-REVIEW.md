state: done
started: 2026-12-26 12:28 UTC
heartbeat: 2026-12-26 13:20 UTC
by: STP4jx9z
outputs: claude/under-page-whole-fix-3-review 37ffaa66d (rerun rows 9c49eda1e), CI 51947881387; ready to merge claude/under-page-whole-fix-3 797112c8f

## Plan

Blind review of `claude/under-page-whole-fix-3` 797112c8f (PR 981) against its fork point 313cd92b1 on `claude/under-page-whole-dial-aside`.
1. Read `serve`'s diff in `lab/app-painter/src/whole.rs`: each dial (view, exact) after its first asks fail goes back to the loop's head, and what it does there (wait, dial, or fail the frames); the spin case the brief rules out.
2. The protocol pushed before the counted run (9049a1025 vs CI 51931034432's creation); the numbers recomputed from the committed rows.
3. The mutants rerun: a copy of the row's workflow on `claude/under-page-whole-fix-3-review` (that copy its only change), 3 rounds, rows committed there.
4. A code-level test of a session closed before its first write: try it; if it cannot be staged, say why (checks FIX-3's claim).
5. Nothing outside the brief; the simpler form; a trial merge onto dial-aside's tip 4c51f7292 for conflicts and the line-doc size.
End "ready to merge: branch, commit" or append the fix rows.

## Resume

2026-12-26 13:02 UTC: 2026-12-26 13:02 UTC: F1's fix row UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX and its review appended. Still waiting on CI 51947881387 android. Next: artifact into docs/native/evidence/under-page-whole/android-review-rerun-51947881387-8155feee5/ on claude/under-page-whole-fix-3-review, recompute verdict, RERUN section, done.
2026-12-26 12:44 UTC: 2026-12-26 12:44 UTC: findings draft pushed (docs/queue/UNDER-PAGE-WHOLE-FIX-3-REVIEW/findings.md: F1 a pre-existing spin on a server that accepts then closes; m1, m2). Waiting on CI 51947881387 (8155feee5). Next: its rows onto claude/under-page-whole-fix-3-review, RERUN section, append the spin's fix row and review, done.
2026-12-26 12:32 UTC: 2026-12-26 12:32 UTC: read serve (both dials reach the loop's head after failed first asks; a pre-existing spin on a session accepted then ended, comment overstates); protocol before the run met; fix-3's verdict recomputed from its artifact, the same; trial merge onto dial-aside 4c51f7292: code clean, 3 docs conflict. CI 51947881387 running. Next: its rows, findings.
2026-12-26 12:30 UTC: 2026-12-26 12:30 UTC: rerun CI 51947881387 on claude/under-page-whole-fix-3-review 8155feee5 (the row's workflow copied, its only change), android, 3 rounds. Next: read serve (step 1), protocol timing (2), rows into docs/native/evidence/under-page-whole/android-review-rerun-51947881387-8155feee5/ on that branch, findings in docs/queue/UNDER-PAGE-WHOLE-FIX-3-REVIEW/findings.md.
2026-12-26 12:28 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/under-page-whole-fix-3`, `797112c8f` (PR 981, into `claude/under-page-whole-dial-aside`; three docs conflict with its tip `4c51f7292`, the code merges clean). Findings: `docs/queue/UNDER-PAGE-WHOLE-FIX-3-REVIEW/findings.md`.
Checked: protocol pushed before the counted run (9049a1025, CI created 11 s later); the row's verdict recomputed from its artifact, equal; by reading, both dials of `serve` return to the loop's head after their first asks fail (the view dials again after 1 s, the exact series fails the frames asked and dials at the next ask); nothing outside the brief; option (1) built. The code-level test is not stageable (a race on the first write), as the row said.
Mutants rerun (*measured*, behaviour only; one Android 36 emulator on a standard Linux runner, loopback servers, 56-frame series, 3 rounds): CI 51947881387 at `8155feee5`, rows at `claude/under-page-whole-fix-3-review` `9c49eda1e`. whole, on-demand, change, exact-down 3 of 3; opaque, drop, dial-awaited killed; ended and dead-ask not reaching their path as before; unwired survived with Wi-Fi off inside the fill (m3: the change visit kills it by chance). The moved 1 s wait seen (1 025 and 1 057 ms); a network change dials at once (2.6–3.7 ms).
F1 (*theory*, older than this change): a server that accepts and then closes (ours does at a series it cannot find) is redialled with no wait, view and exact series; the new comment claims otherwise. Appended: UNDER-PAGE-WHOLE-ACCEPT-CLOSE-FIX and its review. Minors m1–m3 for the gathering row.
Gate: not run here beyond the comment budget (ok) and the line-doc size (12 171 bytes); `cargo check` stops at a missing prerequisite (no libdecode.so); CI's gate did not run (PR not into claude/release-v0). One ledger commit (3464a14e0) has the container's default committer, not dary-dc; not rewritten (no force-push).
In plain words: the fix works as described; a related older gap (endless instant reconnects to a server that hangs up at once) is now queued for its own fix.
