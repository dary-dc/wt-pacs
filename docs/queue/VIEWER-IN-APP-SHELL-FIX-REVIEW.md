state: done
started: 2026-12-23 07:19 UTC
heartbeat: 2026-12-23 07:23 UTC
by: WqhZDPVs
outputs: docs/queue/VIEWER-IN-APP-SHELL-FIX-REVIEW/findings.md on claude/work-ledger; reviewed claude/viewer-in-app-shell 1572ef1c6, PR 716; no fix rows

## Plan

Decided by the brief: a blind fix review of `claude/viewer-in-app-shell` 1451d22d2..1572ef1c6 (PR 716), not merged.
1. B1: the page's §Results and the FIX Result state the stalled visit and the 48 s fill; the relay/server logs are stamped
   per visit (lab only); the iOS rerun is a dated section. Checked by reading the diff and the rerun's rows.
2. Named counted before it ran: the commit naming run 51267646542 precedes the run's start (git log vs the run's created_at).
3. Rows recomputed: verdict.py and an independent count on run-51267646542-8c013addc/, rows byte-equal to the artifact if fetchable.
4. M1, M2 scoped as asked; minors read.
5. Nothing else changed: diff paths outside lab/viewer-shell, the relay, the workflow, docs; relay tests and mutants on new code.
6. Scratch merge onto claude/release-v0, line-doc size; gate where it can run (no wasm-pack: named).
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 07:21 UTC: rerun artifact byte-equal to committed rows; verdict.py and an independent count agree but for '12 fill sessions' (9 carried frames); plain words keep M2's and M1's old claims. Next: cargo test/fmt on the relay in /tmp/wt-v, scratch merge onto release-v0, findings
2026-12-23 07:19 UTC: claimed. Next: the brief.

## Result

Reviewed `claude/viewer-in-app-shell` 1451d22d2..1572ef1c6 (PR 716), blind; not merged. Findings: `docs/queue/VIEWER-IN-APP-SHELL-FIX-REVIEW/findings.md`.
B1 closed: the stalled iOS 18.6 fill and the 48 s first fill are stated in place; the relay and server logs are stamped per session and kept; the cause not found, said as "1 of 24 fills on iOS 18.6".
The rerun was named counted before it ran: section added at 8c013addc 06:37:31, run 51267646542 on that commit created 06:37:36, the only run on it.
Rows recomputed: the committed rows, relay.log and server.out are byte-equal to the artifact. verdict.py and an independent count agree with the table, 24/23 fills and the 3 to 11 s range. The one stale copy is confirmed, and no other row is a copy.
M1 and M2 are closed on the page, the verdict and the line doc. Nothing outside the brief changed. Relay tests and fmt pass. The scratch merge onto release-v0 is clean, with line docs under size.
Not run: the gate (no wasm-pack here: "missing client/transport/wasm/pkg/transport_wasm_bg.wasm"), and the branch has no gate CI.
Minors, wording only, for the gathering row:
- n1: "12 fill sessions" should be 9.
- n2: the plain words still state M2's old cause and M1's "probably the emulator's graphics".
- n3: the relay's logging has no test.
No blocker. Ready to merge: claude/viewer-in-app-shell, 1572ef1c6. PR 716's title still says "do not merge as is" because of the relaxed start-up guard.
In plain words: the fixes do what the review asked, and the numbers check out against the raw rows. Two sentences in the owner's summary still carry the old explanations and should be reworded. The branch itself still waits on the owner's word about the start-up guard.
