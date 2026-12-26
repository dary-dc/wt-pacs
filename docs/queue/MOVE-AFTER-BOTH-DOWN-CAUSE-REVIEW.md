state: done
started: 2026-12-26 15:36 UTC
heartbeat: 2026-12-26 15:43 UTC
by: HGo8mfaK
outputs: findings docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE-REVIEW/findings.md; fix rows MOVE-AFTER-BOTH-DOWN-CAUSE-FIX(-REVIEW); reviewed claude/reconnect-move-by-case ee26d475a, PR 968, not merged

## Plan
Scope: `claude/reconnect-move-by-case` 3a9a7d381..ee26d475a (PR 968), the row MOVE-AFTER-BOTH-DOWN-CAUSE.
1. Order: 3a9a7d381 (theory) dated before run 51965157404's first try; the page's §1-2 unchanged after it except as marked.
2. Every source quote in move-after-an-outage.md opened at its line in quinn-proto 0.11.19 (+ the repo's patches), both branches (`from_previous`, `new`); RFC quotes checked.
3. Raw rows: rerun trace_read.py / by_case.py on the committed rows; recompute the medians, 6/6, 8/8, the 5.0 s sample, smoothed RTT, kB in 0.5 s.
4. The cause named only as far as the trace shows; each candidate's refutation read in the rows.
5. Each §6/§9 result resting on one address marked in reconnect-after-a-loss.md; §9 corrected in place.
6. Code: trace_read.py tests rerun and one mutant; nothing outside the brief changed; workflow rules (permissions, pins, trigger).
Ends "ready to merge: branch, commit" or fix rows and their reviews.

## Resume

2026-12-26 15:41 UTC: 16:05 UTC: every §3 figure recomputed (trace_read.py on run artifact = committed trace-read.jsonl; waits; medians) - hold; 2 tests pass, no-cap mutant survives (M1); §6/§9 other kinds' move results not marked one-address (B1). Next: gate on the branch, findings, fix rows
2026-12-26 15:38 UTC: 15:50 UTC: order checked (3a9a7d381 15:00:35 before run 51965157404 at 15:02:35; §1-2 untouched since); all source quotes opened in patched quinn-proto 0.11.19 and RFC 9000/9002: correct. Next: recompute §3 from rows (trace_read.py, by_case.py read), tests + mutant, §9 marks
2026-12-26 15:36 UTC: claimed. Next: the brief.

## Result

Done, with a blocker: not ready to merge. Reviewed `claude/reconnect-move-by-case` 3a9a7d381..ee26d475a (PR 968), blind; findings in `docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE-REVIEW/findings.md`.
Holds: the theory (3a9a7d381, 15:00:35) was pushed before run 51965157404 (15:02:35) and §1-2 are unchanged since. Every quinn-proto 0.11.19 line and RFC 9000/9002 quote was opened at its line, both branches, and says what the page says. trace_read.py on the run artifact's full trace gives the committed trace-read.jsonl byte for byte. Every §3 figure was recomputed from the rows. The cause (C1, the stale 5 s RTT sample kept by from_previous) is named only as far as the trace shows it.
B1: the earlier results that rest on one address are not marked. Only `both` is; §6's move result and §9's lost/back/silent/port are not, and the corrected recommendation rests on back's 0.20 s, which is itself a one-address result.
M1: the ACK delay cap in trace_read.py survives a mutant that removes it, so it is untested. The results stand.
m1-m6: wording and counts (6-43 % not "a sixteenth to a third"; 19-76x; 15 migrations, not 12; a queue row's name in docs/; a spliced RFC 9002 quote; which median).
Fix row MOVE-AFTER-BOTH-DOWN-CAUSE-FIX and its review appended to queue-measure-2026-12-22.md.
Gate: not run (this container has no WASM build, so the prerequisites step stops; gate.log). CI ran no gate either, because PR 968's base is not a release branch. Python tests pass; comment budget ok. The scratch merge onto claude/reconnect-keeps-dead-wifi is clean, with the line doc at 12 288 bytes. No line doc was pushed: the branch is the work's, not this row's.
For the owner: the trace really explains the half second. But the page still presents the other kinds' results, including the 0.2 s that moving gains when Wi-Fi comes back, as if they held on a phone, and they were measured with the same one-address rig. A small doc fix is queued to mark them.
