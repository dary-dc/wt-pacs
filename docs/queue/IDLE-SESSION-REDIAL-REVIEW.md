state: done
started: 2026-12-24 07:25 UTC
heartbeat: 2026-12-24 07:36 UTC
by: Sae4WN9f
outputs: docs/queue/IDLE-SESSION-REDIAL-REVIEW/findings.md; ready to merge claude/idle-session-redial 04ade207c (PR 814)

## Plan

Blind review of IDLE-SESSION-REDIAL (branch `claude/idle-session-redial` at `04ade207c`, PR 814), §Reviews, against its brief and Result.
1. Code (3b87bcb95): the moved loop equals the three removed ones but for the want wait; nothing outside the brief changed; a simpler form looked for.
2. Test rerun here (`native-client` view tests, the new test several times), and the mutant redone: the old loop put back fails it.
3. Measurement: protocol `cb8205506` pushed before run 51528024948's start (commit and run times); rows match the page; medians, sessions and datagram ratio recomputed from the committed rows; claims kept inside one emulator, loopback, behaviour; arm b at its best (keep-alive under the idle timeout).
4. The hang named in the Result: rerun the suite repeatedly to look for it.
5. Gate: parts runnable here; CI on the branch read; line-doc size on a scratch merge onto `claude/release-v0`.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-24 07:33 UTC: Claims rerun: view tests 40/40 runs green (no hang), the new test 20/20, two mutants killed; rows recomputed (match, attribution by server order). Found outside the brief: the desktop window's one session ends the process after an idle timeout (download returns Err; on_thread exits). Running gate --parts native,lab (log to docs/queue/IDLE-SESSION-REDIAL-REVIEW/gate.log). Next: findings.md, append a fix row for the window and its review, result.
2026-12-24 07:30 UTC: 08:05 UTC: view tests 13/13 green (decode:: view::), the new test 20/20; mutants: old loop fails it, never-redial fails it. Measurement recomputed: medians and datagram medians match the page once connections are attributed in server order (sessions.jsonl's per-visit grouping is shifted). Next: gate parts, line-doc size, findings, result.
2026-12-24 07:27 UTC: 07:40 UTC: code read (loops identical but for the want wait). Building ingest/tools.sh's decoders into /tmp/claude-0/ingest (meson 1.6.0 from a scratch wheel, PATH only) to rerun the view test and mutant. Next: measurement recompute from docs/native/evidence/idle-session-redial/.
2026-12-24 07:25 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: `claude/idle-session-redial`, `04ade207c` (PR 814). Findings: `docs/queue/IDLE-SESSION-REDIAL-REVIEW/findings.md`.
* Code: the three cores' loops were identical; `view::sessions` is that loop plus the wait on a non-empty want. Nothing else outside the brief changed; no simpler form found.
* Rerun in a cloud container (decoders built with ingest/tools.sh in a scratch dir): view and decode tests 40 runs of 40 green, no hang; the new test 20 of 20; two mutants (the old loop, never dialling again) both fail it.
* Measurement: protocol `cb8205506` was the run commit's parent and was pushed before run 51528024948; seeded order, waits, medians (151.6 / 176.7 ms), dials and datagram medians (1 849 / 1 844) recomputed and match; plain visits pass; arm b at its best. Scope: one emulator, Compose, loopback, behaviour only.
* Gate: parts native and lab green on the tip (= release-v0 + the row), four checks skipped for absent tools; product part not run (no wasm-pack).
* Minors: m1 sessions.jsonl gives a connection to the wrong visit (a server session ends 30 s after its visit), so the page should say how connections were matched to visits; m2 the 50 ms poll should have been named in the protocol. Neither changes the verdict.
* Found outside the brief, already on release-v0: the desktop window keeps one session, and an idle timeout ends the whole process. Appended WINDOW-IDLE-SESSION and its review.
For the owner: the fix that stops the app reconnecting every 30 s while idle checks out and can be merged. Separately, the desktop window app probably quits about 30 s after its reader stops asking for images (found by reading the code, and confirmed in a small test of the piece underneath); a row to confirm it and fix it is queued.
