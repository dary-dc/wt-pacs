state: done
started: 2026-12-26 22:33 UTC
heartbeat: 2026-12-26 22:47 UTC
by: e7qUWbYQ
outputs: claude/work-ledger dd7ae6344 (findings); reviewed claude/list-opening-redials e427eb683, PR 1038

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

Ready to merge: claude/list-opening-redials, e427eb683 (PR 1038 into claude/list-bounded, after or with PR 951, whose commits it carries). No blocker, no fix row; findings in docs/queue/LIST-OPENING-REDIALS-CAUSE-REVIEW/findings.md.
Checked: the page pre-registered at ee72bcbd3 (19:01:09) before the first counted visit (19:01:19); every count and median of §4 recomputed from the rows by the reviewer's own script (0 of 159 second dials with the repair, 19 of 79 without); the mutant differs from the repair by the patch alone; quinn's strict priority and the shipped server's fill-only opening (ranks at or under 0) read in the source.
Rerun: the server test passes 5 of 5 and fails at dial 0 without the patch; a walk variant (L's ranking, the tie at i32::MAX) passes with it and fails without; series-server tests with lab-levers 235 pass; comment budget, patch check, line-doc sizes on a clean scratch merge into claude/list-bounded c140423ad pass.
Gate: not whole here (wasm-pack absent: the prerequisites step stops); CI did not run on e427eb683.
Minors: m1 §4's "the arms there were the same flags" is wrong for R (bbr there, bbr-bound here), and the earlier L rows' 0 of 76 at r150 against 3-4 of 20 here means the old build set the race's odds differently: say it with the numbers; m2 L not rerun with the repair on the rig (the walk test covers it); m3 two unrelated line-doc lines trimmed; m4 set_priority's Result dropped (harmless); m5 the merge order with PR 951.
No line doc changed: this review pushes no branch.
Fixtures and limits as the page names: one 4-core container, userspace relay at 20 Mbit/s without loss, headless Chromium, dbts_b1's 2 MB frames, cell JUMP; no time is a phone's.
For the owner: the cause the row found is real and its three-line fix works. When a study opens, the browser waits for a short "connected" reply before anything else, and our experimental ordering sometimes sent images ahead of that reply. The fix makes the reply go first. Its numbers hold when recomputed. Its test fails when the fix is removed, and also catches the other experimental ordering. The server you ship today does not have the fault. One aside on the page is wrong and one old puzzle is still open; neither changes the verdict.
