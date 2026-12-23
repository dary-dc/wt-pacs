state: done
started: 2026-12-23 17:22 UTC
heartbeat: 2026-12-23 17:30 UTC
by: T7kQj9oJ
outputs: claude/host-by-hand-fix-review-mutants b59acbf03 (mutants, no PR); findings in docs/queue/HOST-BY-HAND-GUIDE-FIX-REVIEW/

## Plan

Decides: whether PR 758 (`claude/host-by-hand` 9b10dfb64) is ready to merge. Blind: written by none of the fix.
1. Read the diff d60d39fc6..9b10dfb64 against the fix brief: B1 (the diff on its own line under `-e`), step 1's and step 4's checks one to a line, m1 to m6 as worded, nothing else changed.
2. Mutants redone by this row, not read from the fix's run: a branch `claude/host-by-hand-fix-review-mutants` from 9b10dfb64 carrying the review's `by-hand-mutants.yml` (from `claude/host-by-hand-review` 9be6e8517), trigger renamed to this branch only, the three mutants and `none`. Expect `step-2-undo-dropped` red at "The host as it was found", `listen-http2` and `link-not-flipped` red, `none` green. A mutant that no longer applies to the fixed page is re-pointed and said so.
3. `by-hand.yml`'s green run at 9b10dfb64 read from its jobs (run 51391786179), all three runners.
4. Scratch merge onto `claude/deploy-from-zero`: conflict, line-doc size, comment budget.
Ends "ready to merge: claude/host-by-hand, 9b10dfb64" or the fix rows.

## Resume

2026-12-23 17:26 UTC: run 51393594512 at bb628b2d0: none green; step-2-undo-dropped red at host-as-found (13 paths); listen-http2 red (step 8 diff, HTTP/2); link-not-flipped red (check NEW); viewer-missing GREEN (step 6's ls mid-&&: a hole of B1's class). by-hand 51391786179 at 9b10dfb64 green x3, one answer each (191/176/217). Scratch merge ok: line doc 12283, budget ok, 3 links as base. Now 4b2da2167 adds back-start-fails (predicted green). Next: read its run, write findings + fix rows.
2026-12-23 17:23 UTC: mutants pushed on claude/host-by-hand-fix-review-mutants bb628b2d0 (by-hand-mutants.yml: none, step-2-undo-dropped, listen-http2, link-not-flipped, viewer-missing = step 6's ls mid-&&, predicted green). Next: read its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/host-by-hand-fix-review-mutants), read by-hand run 51391786179, scratch merge onto claude/deploy-from-zero.
2026-12-23 17:22 UTC: claimed. Next: the brief.

## Result

Done, two blockers: PR 758 (`claude/host-by-hand` 9b10dfb64) is not ready to merge. Findings: `docs/queue/HOST-BY-HAND-GUIDE-FIX-REVIEW/findings.md`.
The fix did what its brief listed: the host-as-found diff now fails its step, steps 1 and 4 have one check to a line, and m1 to m6 are as worded. `by-hand.yml` at 9b10dfb64 (run 51391786179) is green on all three runners, with one answer throughout (191, 176 and 217 answers) and the cores as stated.
Mutants redone (*measured*) on `claude/host-by-hand-fix-review-mutants` (runs 51393594512, 51394155878). `step-2-undo-dropped` went red at "The host as it was found" with 13 paths left, `listen-http2` and `link-not-flipped` went red, and `none` stayed green. Two new mutants stayed green:
B1: step 6's `ls … && readlink … && grep …` has the same mid-list pattern; with the viewer's page removed, the job ended green.
B2: the way back's `docker start` failing skips `healthy`, and `check "$COMMIT"` still passes with no server running, because `dev-transport.json` is left by the removed server. The page's own check claims more than it tests.
Minors: n1, the `duplicate extension "js"` warning is on 1.28.0 and 1.31.11 too; n2, step 8's undo can skip its reload silently (theory).
HOST-BY-HAND-GUIDE-FIX-2 and its review are appended. Scratch merge onto `claude/deploy-from-zero`: no conflict, line doc 12 283 bytes (12 285 with this row's line), budget ok, 3 links unresolved as on the base. The full gate was not run (no WASM build here).
Fixtures: GitHub x86-64 runner only for the mutants, Ubuntu nginx 1.24.0, `--cpus 2`.
For the owner, in plain words: the fix works, but two more deliberate breakages slipped past the robot. One was a missing viewer page. The other left no server running after a "way back", and the guide's own final check still said all was well, which would mislead a person too. A small second fix is queued.
