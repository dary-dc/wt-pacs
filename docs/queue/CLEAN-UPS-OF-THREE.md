state: blocked
started: 2026-12-26 11:36 UTC
heartbeat: 2026-12-26 11:57 UTC
by: hnNactmb
outputs: claude/clean-ups-of-three ecab3babe (cb08329de GL start, 0513e20f3 end_stream); draft PR refused, owed; ledger docs/queue/CLEAN-UPS-OF-THREE/ (range-pass.md, run-51942971326/, gate.log)

## Plan

Decided: three removals the owner said yes to, each its own commit on `claude/clean-ups-of-three` (from `claude/release-v0` `2c2fc1849`), one draft PR into it.
(1) JS range pass. Read first: who loads `htj2k.js` on a decoder without `getRange`. Found in use (stops the item, written down): the gate's contract rig runs the product's decoder worker on npm's package in four checks (`dispatch-rig.ts` `realDecoders`, `vendorDecoder`), and two lab benches load `decoder.js` on the package (`lab/av1/bytes/frame-groups/page.js`, `lab/av1/decode/memory/page.js`). Not removed; the owner's options in the Result.
(2) GL start: `setTimeout(() => startPainter(...))` becomes a direct call; the stale comment goes. Checked: viewer/contract tests green; first picture and fill timed parent vs change interleaved (seeded order) on a GitHub runner (a new workflow on this branch, push-triggered, contents: read), as KEPT-PASS-ON-NEED's `time.mjs` times them; a slowdown by the 10 % rule blocks it.
(3) `end_stream`: `FodMsg::EndStream`, `Command::EndStream`, both transports' `endStream`, the three contract clauses' uses, the parser branch, fakes, `fetch-session.ts`, `WIRE.md`/`CLIENTS.md`/`server/README.md` rows; `r3_arm.sh`+test retired, `wake-before-lossless.md` dated line. An old page's `end_stream` then fails to decode: that session ends as any malformed message does, the server and other sessions go on. A server test sends it raw and checks both, mutated.
Then gate (`--quick` as the container allows), line doc, PR, result.

## Resume

2026-12-26 11:52 UTC: line doc 7f85f1c24; item 1 record docs/queue/CLEAN-UPS-OF-THREE/range-pass.md; draft PR create refused by the session's auto mode (row to end blocked on it); waiting on timing run 51942971326, then evidence Results + result
2026-12-26 11:50 UTC: item 3 pushed 0513e20f3 (server 192 tests green, new test mutated); gate --quick stops at its prerequisite (no WASM pkg: wasm-pack not here), steps run by hand green; timing run 51942971326 in progress; next: draft PR, item 1 record, line doc, read run
2026-12-26 11:45 UTC: run 51942566833 failed at the series (numpy), fixed 15c589ce7, run 51942971326 going; item 3 code edited locally (fod, planner, server test, both transports, clauses, fakes), server tests building; next: TS dist rebuild, docs, commit item 3
2026-12-26 11:41 UTC: protocol 22efae1f7 pushed before the run; painter-start.yml 002d4258f pushed (run on runner: gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/clean-ups-of-three); next: item 3 end_stream while it runs
2026-12-26 11:39 UTC: item 2 code cb08329de pushed; item 1 stopped (in use: contract rig's package arm, two lab benches); next: timing workflow (parent 2c2fc1849 vs change) on a runner, then item 3
2026-12-26 11:36 UTC: claimed. Next: the brief.

## Result

Blocked: the draft PR into `claude/release-v0` was refused. This session's auto mode denied the PR create call (`gh api repos/.../pulls -X POST`, draft). The work itself is pushed on `claude/clean-ups-of-three` at `ecab3babe`, and the body is ready in the session. Next: someone opens the draft PR, and CI runs the gate.
(1) JS range pass: not moved, because it is in use (`docs/queue/CLEAN-UPS-OF-THREE/range-pass.md`). The gate's contract runs the product's decoder worker on npm's package, which has no `getRange`, in four checks, and two lab benches load it. Options (a) to (c) are in that file.
(2) GL start: `cb08329de` calls `startPainter` directly. Protocol `22efae1f7` was pushed before the run. GitHub run 51942971326 timed parent and change interleaved, 15 rounds: a tie (*measured*). First picture cold 191→189 ms, reopen 183→193 ms (9 of 15 slower, under the 10 %/12-of-15 rule); fill 1 728→1 729 and 1 135→1 137 ms. Limits: one 600-frame 512² series, loopback, one runner (4 vCPU), headless Chromium, default preset. Rows in `run-51942971326/`.
(3) `end_stream`: removed (`0513e20f3`) from the fod enum, the planner, both transports (`dist/session.js` rebuilt and re-pinned), three contract clauses, the parser, the fakes and `fetch-session.ts`. `r3.sh`, `r3_arm.sh` and its test are retired with a dated line, and WIRE, CLIENTS, ARCHITECTURE, the designs, the census and the app decision are updated. An old page's `end_stream` is refused by name as malformed and ends only that session; the server serves the next. The new server test fails on an ignore-it mutant.
Gate: `--quick` stops at its prerequisite (no WASM client; wasm-pack is not here). Run by hand, green: series-server 192 and fod 7 tests, the TS build and pin, the node unit tests touched, type-check, comment budget. The contract and browser steps were not run, so CI is owed.
For the owner: two of the three clean-ups are done. The viewer now starts its drawing surface as soon as it connects instead of one step later. On a test machine that made no difference to the first picture or to loading the whole series, as expected. The old "stop the fill" message is gone from both ends. Nothing in the product sent it, and if an old page sends it, only that page's connection drops. The third, moving the range pass to the lab, I stopped: our own test suite still runs the stock decoder through it. You choose between keeping it, dropping that test arm, or wrapping it.
