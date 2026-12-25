state: done
started: 2026-12-25 00:21 UTC
heartbeat: 2026-12-25 00:33 UTC
by: jCW2XLWw
outputs: claude/work-ledger 727441d1a: docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW/findings.md; reviewed claude/phone-switch-frames-owed 0f89aa534, PR 827, not merged

## Resume

2026-12-25 00:30 UTC: 00:32 UTC: findings and FIX-3 rows pushed (52510a0c6); lab gate running; next: gate log to ledger, line doc on claude/phone-switch-frames-owed? (review: no output branch), done
2026-12-25 00:27 UTC: 00:50 UTC: reviewed 0f89aa534: tests rerun (68 ok), 21 mutants killed, reads 4 and 5 reproduce; B1 failed opens leave the verdict, M1 stale after-view; next: lab gate, findings.md, fix rows FIX-3 and review into the queue file, done
2026-12-25 00:21 UTC: claimed. Next: the brief.

## Result

Done. Blind review of `claude/phone-switch-frames-owed` 0f89aa534 (draft PR 827): not ready to merge, B1 and M1; findings in `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW/findings.md`.
Attack 1: from fresh reads, the count bound cannot call valid a round whose owed frames were all on the phone, under the page's residue assumption (derived from the client: `arrivals.frames` only grows; `wire` records hold no bytes on the phone; `keepMs: 0` in both arms; the wire ring never stalls the read).
M1: a stale `after` view (`view.telemetry()` rejected, the last answer reused) inflates the bound; not seen (run 5's 776 polls lag at most 8 ms, measured).
Attack 2, B1: an open that fails after the loss (an `error:` status, a step not painted, the loss's poll unanswered) leaves `owed_rule` and `owed_enough`, and its polls are dropped: the worst outcome never counts against "rides out". Not seen on the emulator. Rule 6's lean is small and named (m1).
Rerun: 68 tests ok; 21 mutants of the new code, all killed; runs 4 and 5 read again reproduce the committed reads; lab gate green (full gate not run: no WASM client here).
PHONE-SWITCH-FRAMES-OWED-FIX-3 and its review appended. No line doc changed: a review has no branch of its own.
For the owner, in plain words: the new count is sound when the page reads its counters at the moment. Two holes remain: a try where the viewer broke after Wi-Fi went is thrown out and replaced, so the worst outcome never counts; and a reused old reading could call a try valid when its pictures had arrived. Neither happened on the emulator; a third fix round is queued.
