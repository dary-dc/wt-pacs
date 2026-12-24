state: done
started: 2026-12-24 02:56 UTC
heartbeat: 2026-12-24 03:23 UTC
by: HXJSYPen
outputs: review of PR 793 at 43ffb8118: ready to merge; scratch runs on claude/release-main-by-pr-checks-review (bda765e12, f35efdad2, b1d647bfb); docs/queue/MAIN-BY-PR-CHECKS-FIX-REVIEW/findings.md

## Plan

Blind review of PR 793 (`claude/main-by-pr-checks` 43ffb8118) against its brief and §Reviews. Decided: the fix's form (one
`gate-passed` job) is the brief's simplest; the review checks it, it does not redesign it.
1. Claims rerun: the three runs' job conclusions and `gate-passed` log lines read from the API; 3c5473047 is the one-step
   mutant; 2c51990a5's tree equals 8b2e2e402's.
2. Mutants redone, closing the fix's own named limit, on a scratch `claude/release-main-by-pr-checks-review` from 2c51990a5:
   push A docs-only (new branch: all legs), push B docs-only (only `gate (product)` made: expect `gate-passed` success),
   push C `parts` fails on purpose (legs skipped: expect `gate-passed` failure). Never merged.
3. Nothing outside the brief: diff limited to `gate.yml`'s one job, evidence §4/§9, line doc; PR 784 item 4 read.
4. Simpler form looked for; doc wording; line-doc size on the merged tree.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-24 03:20 UTC: Run B 51496108113 (f35efdad2): only gate (product) made, gate-passed success. Run A 51496084265 product leg still running. Next: A's end, fill the table, ledger done.
2026-12-24 03:00 UTC: Findings drafted (docs/queue/MAIN-BY-PR-CHECKS-FIX-REVIEW/findings.md, RUNS_TABLE placeholder): no blocker, m1, n1, n2. Waiting runs A 51496084265, B 51496108113. Next: fill the table, ledger done.
2026-12-24 02:59 UTC: Run C 51496124252 (b1d647bfb, parts exit 1): gate skipped, gate-passed failure as expected. Runs A 51496084265, B 51496108113 (product leg only) in progress. Merged tree line doc 12286 bytes; links 3 unresolved same as parent. Next: read A and B, write findings in docs/queue/MAIN-BY-PR-CHECKS-FIX-REVIEW/findings.md, done.
2026-12-24 02:58 UTC: Claims 1 rerun: runs 51484885518, 51487864040, 51488012578 read as the fix states; trees equal. Pushed scratch claude/release-main-by-pr-checks-review: A bda765e12 (all legs), B f35efdad2 (docs only), C b1d647bfb (parts exit 1). Next: read their runs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/release-main-by-pr-checks-review), then findings, line-doc check, done.
2026-12-24 02:56 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: claude/main-by-pr-checks, 43ffb8118 (PR 793, into claude/main-by-pr).
Claims rerun: runs 51484885518, 51487864040, 51488012578 read from the API as the fix states; 3c5473047 is a one-step
mutant; 2c51990a5's tree equals 8b2e2e402's.
Mutants redone on scratch claude/release-main-by-pr-checks-review (never merged; GitHub ubuntu-24.04 runners, one run
each): A bda765e12 all legs, gate-passed success; B f35efdad2 docs only, only gate (product) made, gate-passed success
(the fix's unshown fewer-legs case); C b1d647bfb parts exit 1, gate skipped, gate-passed failure. All as predicted.
Nothing outside the brief; the simpler job-level if: is ruled out by GitHub's "A job that is skipped will report its
status as "Success"" (quoted). Line doc 12 286 bytes on the merged tree.
Minors to the gathering row: m1 §4 sentence wording, n1 gate.yml comment as a pointer, n2 §9 Limits may cite run B.
Findings: docs/queue/MAIN-BY-PR-CHECKS-FIX-REVIEW/findings.md.
In plain words: the gate's one final check passes only when every part that ran passed; shown on five runs both ways.
Owner: merge PR 793 into claude/main-by-pr, then require gate-passed on the ruleset (PR 784 item 4).
