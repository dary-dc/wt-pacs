state: started
started: 2026-12-24 21:54 UTC
heartbeat: 2026-12-24 21:55 UTC
by: 86Lg5ytt
outputs: (none yet)

## Plan

Decides: whether PR 833 (`claude/exact-own-file` 5ada02cb4, into `claude/one-downloader-trial`) is ready to merge, or which fix rows it needs.
Checked against EXACT-OWN-FILE-BUILD's brief items (1)-(5) and `docs/client/evidence/one-downloader-design.md` §6 form (b), by §Reviews:
1. Code: read the diff a7a7cad43..5ada02cb4; each brief item present, nothing outside the brief changed, the simpler form looked for.
2. Tests: rerun the server tests on the tip; redo each new test's mutant (exact ask reads the exact file; another series' file shows no frame lossless; missing file serves the view and refuses asks >= N) and watch it fail.
3. Measurement: pre-registration d94d25f07 pushed before the first counted row; rows in `lab/one-bundle/rows/files-1224.jsonl` are what the page says; the medians and intervals recomputed by the page's rule; claims inside the fixtures; no arm below its best.
4. The gate's failure: confirm the three broken links exist at a7a7cad43 (not this change); the line-doc size step on the merged scratch tree.
Ends "ready to merge: branch, commit" (not merged) or blockers with fix rows appended.

## Resume

2026-12-24 21:55 UTC: 2026-12-24 21:55 UTC: plan pushed 9707d7028; diff read (server, client); finding drafted: a re-dial's followTransportFile drops ?exact= (downloader.js:871), and the WebSocket session never reads it (websocket.rs:172). Next: show it in a scratch downloader test, rerun server tests, redo the mutants, recompute the rows. Worktree /tmp/claude-0/rev at 5ada02cb4.
2026-12-24 21:54 UTC: claimed. Next: the brief.

## Result
