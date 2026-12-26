state: done
started: 2026-12-26 10:42 UTC
heartbeat: 2026-12-26 11:21 UTC
by: nTjvHR3U
outputs: claude/under-page-whole-dial-aside-fix-review 6eaf7f218, CI 51936652419, no PR

## Plan

Blind review of UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX (`claude/under-page-whole-dial-aside` 313cd92b1, PR 953) by §Reviews, plus the mutant rerun.
1. Protocol pushed before the first counted run: 0b1cbc68d precedes bacb00c37 and CI 51886361273's head; read the run's head commit.
2. Rows are what the page says; recompute 3 of 3, 1.0-1.2 s, 27.07 s from rows.jsonl / verdict.json.
3. Code: read `serve`'s dial_aside diff against the brief's option (1); look for a simpler form, a lost session, a race (abort on change, stale session landing after change).
4. Nothing outside the brief changed: the diff's file list.
5. Mutant rerun: apply dial-awaited.patch on 313cd92b1 locally, cargo check; and rerun it in CI by a review branch only if its workflow can be fired without editing an existing workflow; else re-read the CI run's mutant rows and say the rerun is CI's.
Ends "ready to merge: branch, commit" or fix rows appended.

## Resume

2026-12-26 11:20 UTC: 12:55 UTC: rerun CI 51936652419 done: dial-awaited SURVIVED (no step after the press needed an unheld frame), exact-down failed its pre-press step check (2 shows). Rows at ccff64551. Next: findings B1, fix rows appended to the queue file, done blocked-on-fix.
2026-12-26 11:11 UTC: 12:00 UTC: findings drafted in the ledger tree (not yet pushed: code, rows and protocol checked, no blocker so far). Waiting on CI 51936652419 (the mutant rerun); then its rows into findings, done.
2026-12-26 11:00 UTC: 11:40 UTC: cargo check fix+mutant ok (after ingest/tools.sh); gate stops at prerequisites (no WASM client), as the fix's. CI 51936652419 android in The visits. Next: its artifact, findings.md, done.
2026-12-26 10:46 UTC: 11:10 UTC: rerun branch claude/under-page-whole-dial-aside-fix-review 7dd782fd2 (a new workflow, ROUNDS 1, fix 313cd92b1 untouched); CI 51936652419 running (~75 min). Next: wait on it (gh api .../actions/runs/51936652419), read exact-down and dial-awaited rows from its artifact, findings, done.
2026-12-26 10:45 UTC: 11:05 UTC: read the diff, protocol order and rows (recomputed: steps, 27.07 s, failure times all match). Next: cargo check fix+mutant (ingest/tools.sh building), mutant rerun in CI on claude/under-page-whole-dial-aside-fix-review (a new workflow file, mutant only), findings, done.
2026-12-26 10:42 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; one blocker, fix rows appended. Review of `claude/under-page-whole-dial-aside` `313cd92b1` (PR 953). Findings: `docs/queue/UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-REVIEW/findings.md`.
Checked: the protocol `0b1cbc68d` was pushed with the fix, before CI 51886361273, and was not edited after. Every step time, failure time and verdict was recomputed from its rows and matches. The code is the brief's option (1); no lost session, spin or simpler form found. `cargo check` is clean on the fix and on the mutant. Nothing outside the brief changed.
Mutant rerun (*measured*, behaviour only): CI 51936652419 at `7dd782fd2` on `claude/under-page-whole-dial-aside-fix-review` (a new workflow, 1 round). Android 36 emulator on a standard runner, loopback servers, 56-frame demo series. Rows at `6eaf7f218`.
- `dial-awaited` SURVIVED: every step took about 1.0 s.
- `exact-down` failed only its check before the press: two shows were sent for one key (m3, not this change).
B1: the mutant does hold the loop (no view frame landed during its dial, in both runs). But the visit's steps after the press usually land on frames already held, so the mutant was killed in only one run of two. `exact-down` round 1 of the counted run passed without exercising the path.
Minors: m1, the evidence says "the prediction holds", but the step it predicted (`after-1`) was wrong. m2, the failure was 29.8 s after the press (*derived*), as predicted.
Appended: UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX-2 (the verdict needs a frame landed during the dial; the steps go where nothing is held) and its review.
Gate: `scripts/gate.sh --quick` stopped at its prerequisites (no WASM client in this container), so CI's gate did not run. No PR opened: the review branch holds only the rerun's workflow and rows.
In plain words: the fix looks right. The app now connects in the background and a dead server no longer freezes the picture. But the test meant to catch the old freeze only catches it when a step happens to need a picture the app has not downloaded yet, and in our rerun none did. So the test must be made to ask for such a picture before we can rely on it.
