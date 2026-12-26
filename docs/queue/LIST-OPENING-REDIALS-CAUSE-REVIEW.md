state: started
started: 2026-12-26 22:33 UTC
heartbeat: 2026-12-26 22:44 UTC
by: e7qUWbYQ
outputs: (none yet)

## Plan

Blind review (§Reviews of docs/queue-measure-2026-12-22.md) of claude/list-opening-redials aedff3378..e427eb683 (PR 1038), against LIST-OPENING-REDIALS-CAUSE's brief and plan.
1. Measurement: was list-opening-redials.md's protocol pushed (ee72bcbd3) before the first counted row (a62920c25 on)? Are the rows what §3 says (arms, rounds, order, counts)? Recompute §4's counts and first-picture numbers from the rows with a script of my own, not redials.py alone.
2. Cause: read wtransport 0.7.2 and quinn's send order to check the claim (the 200 at priority 0 behind media ranked above 0), and the trace rows that show it; does it explain r40 and r150 both (brief's rule)?
3. Code: the patch (simplest form? any other stream of the session left under media?), the server test rerun, the mutant redone (test without the patch fails), nothing outside the brief changed.
4. Shipped-server claim (no path) checked by reading.
5. Claims inside the fixtures; any arm below its best.
Ends "ready to merge: branch, commit" or fix rows (+ their reviews) appended to the queue file.

## Resume

2026-12-26 22:44 UTC: 23:15 UTC: the test passes 5 of 5 on e427eb683 and fails at dial 0 without the patch (redone); a walk variant (L's tie at i32::MAX) also passes with, fails without. Found so far: no blocker; m1 §4 'same flags' wrong for R (bbr there, bbr-bound here); old L r150 0/76 vs W-before 3/19 unexplained. Next: full series-server tests with lab-levers, then findings.md + result, done.
2026-12-26 22:38 UTC: 22:58 UTC: read the page, rows recomputed (all §4 counts and medians match), pre-registration ee72bcbd3 committed 19:01:09 before the first counted visit 19:01:19; quinn strict priority confirmed; shipped-path claim read and holds; the test passes on e427eb683. Next: test 5x, mutant (patch_crate.sh WHAT without response-first) in /tmp/claude-0/rev, then findings.
2026-12-26 22:33 UTC: claimed. Next: the brief.

## Result
