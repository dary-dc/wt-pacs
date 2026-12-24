state: done
started: 2026-12-24 02:59 UTC
heartbeat: 2026-12-24 03:32 UTC
by: YWeDDUgz
outputs: review of claude/painter-start-lost 7145610c8 (PR 797); CI 51496610332 green on claude/release-painter-start-lost; findings docs/queue/PAINTER-START-LOST-REVIEW/findings.md

## Resume

2026-12-24 03:22 UTC: 03:22 UTC: CI 51496610332: deploy, parts, gate lab, gate native green; gate product running. Next: its end, then done.
2026-12-24 03:13 UTC: 03:13 UTC: waiting on CI run 51496610332 (gate) on 7145610c8; then ledger.py done with ready to merge.
2026-12-24 03:03 UTC: findings pushed (281e95cbc on work-ledger), fix row PAINTER-RESTORED-LIMITS + review appended; verdict ready to merge 7145610c8. Next: CI run 51496610332 on claude/release-painter-start-lost, then ledger.py done.
2026-12-24 03:01 UTC: 2026-12-24 03:10 UTC: test rerun on 7145610c8 (2 passed); 2 mutants killed (check removed; inverted); comment budget ok; line doc 12 281 bytes; found M1 (pre-existing): a context lost at start then restored paints with largest 0 ('over this GPU's largest texture, 0 pixels'), shown by a Node stub probe on the tip and on release-v0. 7145610c8 pushed to claude/release-painter-start-lost for CI's gate. Next: read that run, write findings, append fix row + review, done.
2026-12-24 02:59 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: claude/painter-start-lost, 7145610c8 (PR 797, into `claude/release-v0` at `8d8f81d40`, its parent, so the tip is the merged tree).
Checked (measured, Node 22.24.0, stub contexts, no browser or GPU): the change is the brief's plan (1) only: `start` checks `gl.isContextLost()` before `prepare()` and the limits, with the listener's words; nothing else in the product changed. `paint-worker.test.mjs` reruns "2 passed"; two mutants redone (check removed: Node's form of the seen TypeError; check inverted), both fail it. No simpler form. Comment budget ok; line doc 12 281 bytes.
CI: the whole gate green on 7145610c8 (run 51496610332: deploy, parts, gate lab, native, product), pushed for it to `claude/release-painter-start-lost`.
M1 (major, pre-existing, not caused here): a context lost at start and restored later paints every frame as "over this GPU's largest texture, 0 pixels a side": `largest` is read only in `start`, and the restore runs `prepare()` only. Shown by a stub probe on the tip and on `claude/release-v0` alike (behaviour only; whether Safari restores such a context is theory, unmeasured). Action: PAINTER-RESTORED-LIMITS (read the limits in `prepare()`) and its review appended.
m1: the line doc's shortened dates drop the year; no fix row.
Findings: `docs/queue/PAINTER-START-LOST-REVIEW/findings.md`, probe beside it.
For the owner, in plain words: the fix is right and small, and the full checks pass; it can be merged. While reading it I found an older, related flaw: if Safari loses the graphics context right at the start and later gives it back, the viewer still draws nothing and blames the picture's size. A small fix row for that is queued. Nothing for you to decide beyond the merge.
