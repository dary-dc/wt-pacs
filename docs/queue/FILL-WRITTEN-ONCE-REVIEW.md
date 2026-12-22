state: done
started: 2026-12-22 21:28 UTC
heartbeat: 2026-12-22 21:41 UTC
by: fH4P7AP5
outputs: docs/queue/FILL-WRITTEN-ONCE-REVIEW/findings.md at 99bbbd6f3; fix rows appended; PR 667 not merged

## Plan

Decided: a blind review of `claude/fill-written-once` (PR 667) against its brief and §Reviews; nothing merged.
1. The proposal (docs/WIRE.md §Proposed) read against WIRE.md's other clauses: a refusal, a resumed session, a stopped
   stream, a late fill_ended; each a finding or cleared, with the line read.
2. The code diff read (server planner/link/pipeline, fod, TS/WASM/native sessions, downloader): nothing outside the brief,
   the simpler form looked for.
3. Tests rerun (server cargo tests, downloader, TS session, contract); mutants redone on planner and downloader.
4. The run: page pushed before the first counted run (commit dates vs run start); the summary recomputed from the jsonl rows.
5. Findings to docs/queue/FILL-WRITTEN-ONCE-REVIEW/findings.md; blockers append fix rows; else "ready to merge: branch, commit".

## Resume

2026-12-22 21:37 UTC: 2026-12-22 22:15 UTC: planner+downloader+TS session mutants killed; run_wire ts/ws/downloader pass (wasm pkg absent); counted rows recomputed: medians, ratios, aa inputs and verdicts match. Push of the head to claude/release-fill-written-once for CI's gate refused by auto mode. Next: summary.py diff, findings.md, Result
2026-12-22 21:34 UTC: 2026-12-22 21:55 UTC: read WIRE proposal, planner, downloader, sessions; planner tests pass, 3 mutants killed; downloader+window tests pass. Next: downloader mutants, late fill_ended reproduction, rows recomputed, findings.md
2026-12-22 21:28 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: blind review of `claude/fill-written-once` at `de4f1f7bc` (PR 667 into `claude/sent-bytes-fix`); not merged, not ready: fix rows FILL-WRITTEN-ONCE-FIX and its review appended. Findings: `docs/queue/FILL-WRITTEN-ONCE-REVIEW/findings.md`.
B1 (read, then reproduced in the downloader's fake): a `fill_ended` for an earlier run that lands after the next run was issued is taken as that run's; the client re-issues it, which ends it on the server and writes its frames in flight again. Probe `late-fill-ended.patch`: runs [[0,7],[10,17]] become [[0,7],[10,17],[12,17]]. Needs the control message late behind the ask's frame (theory); not seen in the 240 counted visits. Fix: the handler acts only on a message naming its run.
M1 (read, probed): WIRE.md's "a page loaded before the change ignores the message" holds for TS only; an old WASM page's control reader stops at the first `fill_ended` (decode error, break), so later refusals go unread.
m1 the native client's skip is untested (mutant survives); m2 the WASM change compiled nowhere and no CI gate ran on the branch (this review's push to `claude/release-fill-written-once` refused by auto mode); m3 the run measured the ask path only.
Cleared: page `92cdcfbb1` pushed 20:07 before the counted run (20:18, `48002a354`), no product change after; every median, ratio, aa input and verdict of §8 recomputed from the rows and equal; planner (3), downloader (5) and TS session (1) mutants fail tests; server, fod, native, TS, window tests and run_wire ts/ws/downloader pass; refusal, resumed session, stopped stream clauses hold.
Fixtures as the page's: GitHub ubuntu-24.04 runners, headless Chrome, dbts_b1 frames 0-15 and 40, relay 20 Mbit/s at 40/150 ms; tests on this container, no WASM build.
For the owner, plainly: the measurement is sound and the change does what it says on the runners; two small things need fixing first — a rare late message can still cause the resend it was meant to remove, and the wire text overstates how older WASM pages cope.
Owner decision: may a server that sends `fill_ended` meet clients built before it (a cached WASM page stops reading refusals; an old native client ends its session)? The default TS page is unaffected.
