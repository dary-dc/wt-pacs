state: done
started: 2026-12-24 00:44 UTC
heartbeat: 2026-12-24 01:17 UTC
by: se3gGkcU
outputs: docs/queue/BBR-START-FOR-RELEASE-REVIEW/findings.md; claude/release-bbr-start-for-release 48b786e10 (CI gate run 51476328867, red: B1); BBR-START-FOR-RELEASE-FIX appended

## Plan

Blind review (§Reviews of docs/queue-measure-2026-12-22.md) of PR 785 (claude/bbr-start-for-release 3fb8b6850) and its run branch
(claude/bbr-start-for-release-run a7951c421). Checks, simplest first:
1. Diff against claude/release-v0: only the patch, its tests, the page, the upstream text, line doc; nothing outside the brief.
2. Page pushed before the first counted run: page commit 672cece23 precedes run 51472440463's commit bda926f58; §4 unchanged after.
3. Rows are what the page says; recompute medians, bytes ratios and interval tests from the raw rows with my own script.
4. Code: patch applies and the tests run here; unpatched fails Startup test, clock-only mutant fails window test (redo both).
5. Claim inside fixtures (one runner, two cells, headless Chrome); any arm below its best; simpler form looked for.
End: "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-24 01:08 UTC: B1 found (cc_trace test asserts ProbeRtt); fix row + review drafted in the ledger tree, unpushed until gate (product) of run 51476328867 ends so the fix row names every red step. Next: read product job, findings B1, push rows, done.
2026-12-24 01:04 UTC: CI gate 51476328867 on 48b786e10: gate (lab) red, B1: server/telemetry/src/cc_trace.rs:268 a_batch_writes_the_inner_window_and_mode asserts ProbeRtt at the first batch, the patch's Startup. Waiting on gate (product). Next: findings B1, append BBR-START-FOR-RELEASE-FIX + its review, done.
2026-12-24 00:54 UTC: Findings pushed (docs/queue/BBR-START-FOR-RELEASE-REVIEW/findings.md: no blocker; m1, m2). Waiting on CI gate run 51476328867 on claude/release-bbr-start-for-release 48b786e10. Next: read it; ledger.py done with ready to merge.
2026-12-24 00:47 UTC: Merge tree 48b786e10 (release-v0 f893d7743 + PR 785) pushed to claude/release-bbr-start-for-release for CI's gate; local gate --quick --no-browser running into docs/queue/BBR-START-FOR-RELEASE-REVIEW/gate.log. Next: read CI run (gh api actions/runs?branch=claude/release-bbr-start-for-release), findings.md, result, done.
2026-12-24 00:47 UTC: Checked: page 672cece23 precedes run bda926f58 and §1-4 unchanged after; rows recomputed (own script) match §5; both tests pass, unpatched fails the Startup test, clock-only mutant fails the window test (redone). Next: scope, arm at best, simpler form, docs/budget, findings, result.
2026-12-24 00:44 UTC: claimed. Next: the brief.

## Result

Done: one blocker, so not ready to merge. B1: CI's gate on the merge tree (`claude/release-bbr-start-for-release` 48b786e10 = `claude/release-v0` f893d7743 + PR 785 3fb8b6850, run 51476328867) is red in `gate (lab)` alone: `server/telemetry/src/cc_trace.rs` `a_batch_writes_the_inner_window_and_mode` still asserts ProbeRtt at the first batch, the pause the patch removes. BBR-START-FOR-RELEASE-FIX and its review appended (`docs/queue-measure-2026-12-22.md`).
Measurement (checked): page §1-4 at 672cece23 precedes the counted run's bda926f58; rows as the page says (40 visits a cell, arms interleaved by round, Chrome 158, none void, busiest core ≤ 0.48); FIX built at 672cece23, whose code equals the PR's.
Recomputed with the reviewer's own script over the rows and traces (derived): every §5 number reproduces; F0 −197 ms (−239 to +48) and −226 ms (−268 to −188); bytes as sent per byte needed 1.275→1.387× and 1.369→1.398×. The verdict "not recommended as is" follows the page's rule; scope (one GitHub runner, two 40 ms cells, first 2 s) kept everywhere.
Code (measured, this container): both tests pass; unpatched crate fails the Startup test, the patch without its zero clause fails the window test (mutants redone); server tests green both features; nothing outside the brief; the two-line patch is the simplest form found.
Minors m1 (design line's theory clause vs the measured bytes), m2 (line doc's links trimmed for size): `docs/queue/BBR-START-FOR-RELEASE-REVIEW/findings.md`. Local gate stops at its prerequisites (WASM client not built): `gate.log`.
In plain words: the work is sound and its numbers are right — the patch makes the first image about a fifth of a second sooner and costs a little more resending, exactly as written. One old test still expects the pause the patch takes away, so the automatic check fails; the next row changes that one test and checks again.
Owner decision: unchanged from BBR-START-FOR-RELEASE — the patch now for ~200 ms at 0.03–0.11× more bytes, or wait for BBR-START-UNDER-BOUND.
