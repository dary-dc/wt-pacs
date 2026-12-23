state: done
started: 2026-12-23 17:41 UTC
heartbeat: 2026-12-23 17:46 UTC
by: Fz6iGk7D
outputs: findings 30c3297db on claude/work-ledger; mutants claude/host-by-hand-fix-2-review-mutants f61f32b7a, line doc 7da2aee42 (no PR); ready to merge claude/host-by-hand ad50e4361 (PR 758)

## Plan

Decides: whether `claude/host-by-hand` at `ad50e4361` (fix `59896d4e3`) closes B1, B2, n1, n2 and is ready to merge.
1. Read `de2b231cb..ad50e4361` against the fix's brief and the findings; nothing outside them changed (de2b231cb is BY-HAND-REPORTS', not this fix).
2. Audit every `&&` list left in `deploy/BY-HAND.md` myself: each ends in a check or a later check catches it.
3. Rerun the six mutants of `claude/host-by-hand-fix-review-mutants`, rebuilt on the fix's `by-hand.yml`, on a branch of this row's own
   (`claude/host-by-hand-fix-2-review-mutants`, trigger renamed): none green, viewer-missing and back-start-fails red at the right step.
4. Read the fix's own CI run of `by-hand.yml` at `59896d4e3`/`ad50e4361`; scratch merge onto `claude/deploy-from-zero`, line-doc size.
5. Simpler form looked for. End "ready to merge: claude/host-by-hand, ad50e4361" or the fix rows.

## Resume

2026-12-23 17:43 UTC: f61f32b7a on claude/host-by-hand-fix-2-review-mutants: 6 mutants + 2 own (keep-rm-fails, undo-reload-fails) on ad50e4361's by-hand.yml; page's && lists audited, agree with the fix's list. Next: read the mutants run and by-hand.yml's run at ad50e4361 (gh api repos/dary-dc/wt-pacs/actions/runs?head_sha=...), scratch merge onto claude/deploy-from-zero.
2026-12-23 17:41 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/host-by-hand`, `ad50e4361` (PR 758; fix `59896d4e3`).
B2 closed (`check` asserts `{{.State.Running}}` beside the image, one word), B1 closed (step 6 one check to a line), n1, n2 closed; the keep split too; nothing else changed.
The page's `&&` lists audited again here: each ends in a check or a later check catches it; agrees with the fix's list.
Measured: by-hand.yml run 51396700054 at ad50e4361, all four jobs green (x86-64 reports on/off, no-HTTP/2 nginx, ARM64).
Mutants run 51397643928 (`claude/host-by-hand-fix-2-review-mutants` f61f32b7a; x86-64 Ubuntu nginx, one runner each, no browser): the six of the last review plus two new (keep-rm-fails, undo-reload-fails): all eight red at the expected step, none green.
Scratch merge onto claude/deploy-from-zero clean; release.md 12 285 bytes; comment budget ok; full gate not run here (no WASM build).
Findings: docs/queue/HOST-BY-HAND-GUIDE-FIX-2-REVIEW/findings.md. Minors: none.
For the owner: the guide's final check now confirms the server really runs; the robot caught all eight ways of breaking the guide. Merging PR 758 into the deploy branch is yours to say.
