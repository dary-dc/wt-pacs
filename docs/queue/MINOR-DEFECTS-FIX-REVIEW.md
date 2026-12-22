state: done
started: 2026-12-22 18:11 UTC
heartbeat: 2026-12-22 18:21 UTC
by: SFiyiabf
outputs: docs/queue/MINOR-DEFECTS-FIX-REVIEW/findings.md; reviewed claude/minor-defects-fix f9d6e6557, PR 636; not merged

## Plan

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of PR 636, `claude/minor-defects-fix` `f9d6e6557`, against
MINOR-DEFECTS-FIX's plan: the five minor defects of `docs/queue/DEFECT-HUNT/page.md` (S1, S2, S3, C1, C4).
1. Read each finding on the page and confirm it at `claude/release-v0` `55da266aa` (the parent).
2. Diff parent..f9d6e6557: nothing outside the five fixes, their tests, the ADR correction and the line doc.
3. Rerun: tests at `741f1abf8` (tests only) fail, at `f9d6e6557` pass; server and client tests.
4. Mutants redone: revert each fix alone on the fix tree, its test fails.
5. Simpler form looked for, per fix; comments within budget, names per `docs/glossary.md`.
Ends "ready to merge: claude/minor-defects-fix, <commit>" or appends -FIX and -FIX-REVIEW rows.

## Resume

2026-12-22 18:18 UTC: ring test for review M1's guard written (patch in docs/queue/MINOR-DEFECTS-FIX-REVIEW/, naive mutant fails it); no CI ran on the branch; next: gate on merged tree (git worktree /tmp/merged, merge origin/claude/minor-defects-fix into origin/claude/release-v0), findings
2026-12-22 18:15 UTC: five tests fail at 741f1abf8, pass at f9d6e6557; 8 mutants redone (2 survive: S2 guard, S3 ring guard); next: full server tests + gate on the merged tree, then findings
2026-12-22 18:12 UTC: diff read against DEFECT-HUNT page and review M1; next: tests at 741f1abf8 and f9d6e6557, then mutants
2026-12-22 18:12 UTC: diff read against DEFECT-HUNT page and review M1; next: tests at 741f1abf8 and f9d6e6557 (cargo test -p server read_path loss_bound; node client tests), then mutants
2026-12-22 18:11 UTC: claimed. Next: the brief.

## Result

No blocker in PR 636 (`claude/minor-defects-fix` `f9d6e6557`, into `claude/release-v0`); ready to merge: claude/minor-defects-fix, f9d6e6557.
The five tests fail at `741f1abf8` with the DEFECT-HUNT page's texts and pass on the fix; the merged tree `b8192b70e` (release-v0 `524e57ed0`, no conflict) passes series-server (173 with io_uring, 160 without), downloader, controller tests and the comment budget.
Eight mutants redone: six killed. M1 (no blocker): the tile fix's guard against reusing a slot under a live ring read (DEFECT-HUNT-REVIEW M1) has no test on the branch; a ring test that kills the unsafe mutant is shown here, `docs/queue/MINOR-DEFECTS-FIX-REVIEW/ring-recycle-test.patch`, ready to take. m1: S2's own-frame guard untested, either form right. n1 (theory): a resubmit error dropped with the slot's own failure is harmless.
Not run: gate `--quick` stops at the missing transport WASM (no wasm32 target, not installed); client type-check (no node_modules); no CI run on the branch.
Nothing outside the brief changed. Line doc not touched: a review has no output branch.
Fixtures: unit tests only (synthetic 2–5-frame bundles, fail-reads and FAILED_WAITS levers, a pipe as the ring's file, stand-ins); one cloud container; no browser, network, phone or lab host.
For the owner: the five small bugs are fixed correctly and can be merged. One safety check in the fix is right but no test guards it yet; a ready test is attached. No decision is asked.
Findings: `docs/queue/MINOR-DEFECTS-FIX-REVIEW/findings.md`.
