state: done
started: 2026-12-25 00:34 UTC
heartbeat: 2026-12-25 00:45 UTC
by: PSmSeezC
outputs: claude/phone-switch-frames-owed 670823ab1, PR 827

## Resume

2026-12-25 00:40 UTC: Code pushed 525f31b75 (B1 failed_after_loss/counted/keep_loss, M1 rule 5 stale view; 6 tests, 15 mutants killed; runs 4,5 re-read: read-failed-opens-counted.txt, counts unchanged). Next: page §2-4 amended 2026-12-25, §7 m2 script, line doc, gate, PR 827 body.
2026-12-25 00:37 UTC: Read brief and findings; branch claude/phone-switch-frames-owed at 0f89aa534. Next: B1 (run_open keeps the loss's join on failure, failedMs; owed_rule/owed_enough count failed-after-loss opens), M1 (rule 5 stale after view), tests+mutants, page §2-4,§7 amended, runs 4,5 re-read.
2026-12-25 00:34 UTC: claimed. Next: the brief.

## Result

B1 and M1 closed, m1 to m3 closed in the page, on `claude/phone-switch-frames-owed` `670823ab1` (draft PR 827, not merged).
* B1: `run_open` keeps the loss's polls, switches and loss in a failed row (`keep_loss`) and stamps `failedMs` when the failure is seen; `failed_after_loss` (failure at or after the disable's `issuedMs`) counts in its arm: *nearby* as not riding out, *on demand* as a step unpainted, listed by failure; one failed before is a miss, listed by reason; `owed_enough` stops at 10 counted. What it removes: the one exclusion that followed the outcome.
* M1: rule 5 voids a round whose after poll's `openMs − view.at` exceeds its span, or lacks `view.at`.
* Tests: six new (counting, misses, the stop, the stale view, a failure after the loss keeping its join, a failure while the pre-disable poll is in flight is a miss, the join's failure precedence); 15 mutants, all killed. The test poll's `view.at` now on the report's clock, as the client gives it.
* Page `docs/client/evidence/frames-owed-at-a-network-loss.md` §2 (m3 "wanted of the link"), §3 (failed opens, rule 5, m1's lean sized: 214–322 ms against 0.32 s theory), §4 (counted opens), §7 (m2's script; runs 4 and 5 read again, not rerun: same counts, no failed cell O open, rule 5 voids none, `read-failed-opens-counted.txt`), all amended 2026-12-25 00:45 before any counted run.
* Fixtures: the emulator's runs 4 and 5 rows only; nothing run on a phone or emulator; no time quoted. Gate `--quick --no-browser --parts lab` green (log beside this file; the fetch's rate test and the link profile's namespace test skipped; full gate not run, no built WASM client). Line doc within 12 288 bytes on the merged tree.
For the owner: a try in which the viewer broke after Wi-Fi went now counts against "rides it out" instead of being replaced; a try whose page reused an old count is thrown out. Neither changed the emulator's results. Its review, PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW, is next.
