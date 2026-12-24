state: done
started: 2026-12-24 21:54 UTC
heartbeat: 2026-12-24 22:07 UTC
by: 86Lg5ytt
outputs: findings docs/queue/EXACT-OWN-FILE-BUILD-REVIEW/findings.md (2649e3722); PR 833 not merged; fix rows EXACT-OWN-FILE-REDIAL-FIX + review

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

Reviewed blind PR 833 (`claude/exact-own-file` `5ada02cb4`, into `claude/one-downloader-trial`), not merged: one blocker, so not ready to merge.
B1: only the page's first WebTransport dial names the exact file. A re-dial takes the transport file's URL, which has no `?exact=` (`downloader.js:871`; shown in the downloader's test world: the second dial lost the query). The WebSocket and raw QUIC sessions open no exact store (`websocket.rs:172`, `server.rs:332-335`, read). So every lossless ask after a reconnect or on the fallback is refused, where E as built served it. The builder named the re-dial in its scope but queued nothing. Fix row EXACT-OWN-FILE-REDIAL-FIX and its review appended, starting after EXACT-OWN-FILE-DIAL-FIX.
m1: the new client test does not exercise `?exact=` nor how `exactOn` lays out the digests.
Checked, no finding: brief items (1) to (3) as built; `cargo test --release` green; 3 mutants redone, each failing its test, and the client test's mutant too. The pre-registration was pushed 20:40:44, before the first row at 20:40:59. Each rows push is a prefix of the last. `rule.py` reproduces all three rule outputs byte for byte. The gate's 3 broken links fail the same at `a7a7cad43`. Line docs and the comment budget are within limits.
Line doc not touched: the output branch is the builder's; the fix row updates it. Findings: `docs/queue/EXACT-OWN-FILE-BUILD-REVIEW/findings.md`.
Fixtures: as the build's (one 4-vCPU container, `dbts_b1`, the link relay, QUIC only); nothing re-timed here.
For the owner: the build works as designed and matches the one-file build on speed and bytes. But it only tells the server where the lossless file is on the very first connection. After a reconnect (a phone changing networks, say), or on the fallback connection, lossless frames would be refused. That is queued to fix. Release unchanged.
