state: done
started: 2026-12-22 00:53 UTC
heartbeat: 2026-12-22 00:56 UTC
by: eiPmJmyR
outputs: findings docs/queue/IN-FLIGHT-ON-RELEASE-REVIEW/findings.md; ready to merge claude/in-flight-on-release 16d3d984f (PR 599, CI gate run 50932224153 green); nothing merged

## Plan
Decided: review PR 599 (`claude/in-flight-on-release` 16d3d984f) against its brief: §5 of `docs/transport/evidence/migration-mechanics.md` redone for the release's code.
1. Diff the branch against its base and against `claude/release-v0`'s tip: only §5, its dated note, the design line and the line doc change; the branch merges into the release cleanly.
2. Re-read every code claim of §5 by file and line at the release's tip (client, server, quinn-proto at the pinned version from Cargo.lock).
3. Check (a) to (d) against the brief: (c) covers out-of-order completion, keying by index, the `landed` set, the ranking after a move; (d) the reconnect case; theory and derived labelled; old text corrected in place with a dated note.
4. Read CI's gate run on the pushed commit; `scripts/check_links.py` on the branch.
Rules out: a measured claim, edits to the work under review (findings only; blockers append a fix loop).
Verdict: no blocker ends done "ready to merge: branch, commit" (§Merges 12-21 22:45: no row pushes to the release).

## Resume

2026-12-22 00:56 UTC: findings pushed (no blocker; M1, m2, n1, n2); next: ledger done
2026-12-22 00:54 UTC: plan pushed; reading PR 599 (16d3d984f) diff vs 45954012a; next: re-read §5's code claims at aa8e4958e and quinn-proto 0.11.19
2026-12-22 00:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22, no blocker: PR 599 (`claude/in-flight-on-release` `16d3d984f`) is ready to merge into `claude/release-v0` `aa8e4958e`, at the owner's word (§Merges). It carries PR 592's reviewed `45954012a`. Nothing was merged.
Every code line §5 cites was re-read at `aa8e4958e`: about 40 lines in quinn-proto 0.11.19 (fetched; sha256 `0e750cca55fe` matches the release's pin), and server, client and ADR lines. Each says what §5 says.
The brief's (a) to (d) are covered, the old shared-stream claim is corrected in place with a dated note, and the table's arithmetic was recomputed.
CI's gate is green on `16d3d984f` (run 50932224153). `check_links` shows the same 3 unresolved links as the release. No local gate was run (docs only).
M1 (*derived*): when several frames of a run owe lost tails as its last frame lands, each of them is sent twice, not just one. One past a landed frame has its first copy dropped and is asked again. The verdict holds; the cost is up to those frames' bytes.
m2: §3 still says 0.11.18 (lines 166, 213); OLD-BASE-AUDIT owns it. n1: a stale "shared mode" comment at `session.ts:70–71`. n2: (d) leaves its file unnamed.
Findings: `docs/queue/IN-FLIGHT-ON-RELEASE-REVIEW/findings.md`. Fixtures: none run. This is a reading of source and standards; the RTT band is borrowed from one phone's re-dials.
In plain words: the rewritten section on bytes caught mid-move is accurate against the code we ship. One detail is understated: if a move catches several pictures mid-way, each can be sent twice, not just one. That costs a little time and breaks nothing. It can merge when you say.
