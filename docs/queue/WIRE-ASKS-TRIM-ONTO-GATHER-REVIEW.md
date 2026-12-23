state: done
started: 2026-12-23 15:53 UTC
heartbeat: 2026-12-23 16:17 UTC
by: 7sqCWfKz
outputs: claude/release-wire-asks-trim c359e3427 ready to merge (PR 750); findings docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW/findings.md; RELAY-OPENING-ASK-FILL-ONLY appended

## Plan

Decided: whether merge `d567d6a38` (parents `9b067f95b` gather, `e78d86b0d` PR 687) on `claude/release-wire-asks-trim` is ready; no code written here.
1. Recompute the three-way merge (`git merge-tree`) and list every conflicted and auto-merged hunk; read each resolution against both parents.
2. Diff the merge against each parent: everything outside the trim's own diff (vs gather) and outside the gather's diff (vs 687) must be accounted for; the commits after the merge (`b5587f694`, `c359e3427`) docs only.
3. Rerun: server tests default and `lab-levers`; redo the trim's and goodbye's mutants myself (not the author's list alone).
4. Read CI's gate runs on the tip; look for a simpler resolution.
Ends "ready to merge: branch, commit" or fix rows appended with their review.

## Resume

2026-12-23 15:59 UTC: 16:02 UTC: findings pushed 097498318 (ready to merge c359e3427; M1 relay fix row appended); tests and 7 mutants redone. Next: CI run 51373861597 on c359e3427, then ledger.py done
2026-12-23 15:54 UTC: 16:10 UTC: read: non-conflicted files equal git's auto-merge; planner/server/README resolutions match both parents; found lab/loopback-relay (gathered) still maps ?ask=frame:N to request_frame. Next: server tests default+lab-levers on d567d6a38 tip c359e3427, mutants, CI runs
2026-12-23 15:53 UTC: claimed. Next: the brief.

## Result

Done, no blocker. **Ready to merge: `claude/release-wire-asks-trim`, `c359e3427`** (merge `d567d6a38` of PR 687 `e78d86b0d` onto the gather `9b067f95b`; PR 750). Findings: `docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW/findings.md`.
Nothing else changed: the merge equals git's own auto-merge outside the four conflicted files; the two commits after it touch the line doc only (12 287 bytes).
Each resolution read against both parents: `EndSession`/`Step::End` kept as the goodbye the gather's #641 makes from a FIN or a WebSocket Close; the wire's `end_session` refused, `?ask=frame:N` ignored, both fill bounds required, in every gathered test too. No simpler resolution keeps both (the trim's form loses the goodbye mid-fill, mutant M1).
Measured, this container (fixtures: the server's synthetic 2-200-frame test series, loopback; behaviour only): server tests default 162 and `lab-levers` 181 pass; 7 own mutants, 6 caught, 1 equivalent (a WebSocket Close skipped, in a file the merge does not touch). CI's gate green on `b5587f694` (run 51370107437) and `c359e3427` (run 51373861597); the once-red strip check on `d567d6a38` is STRIP-ON-DEMAND-COUNTS's.
M1 (not a blocker): the lab relay gathered from PR 735 still turns `?ask=frame:N` into a served frame the server now ignores; fix row RELAY-OPENING-ASK-FILL-ONLY and its review appended (with m1, a stale sentence in `switch-designs.md`). m2: `Command::EndSession` now names only the goodbye; a rename is left to the line.
The transport line doc is 1 byte under its cap and on a branch this review does not own: this review's entry is this status file.
For the owner: the merge that puts the wire trim on top of the gathered release is right as pushed: the trim holds, and the fix that ends a session promptly when a reader leaves still works. One lab tool still accepts the retired one-frame URL ask; a small row now removes it.
