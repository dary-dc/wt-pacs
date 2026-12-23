state: started
started: 2026-12-23 07:19 UTC
heartbeat: 2026-12-23 07:21 UTC
by: WqhZDPVs
outputs: (none yet)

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
