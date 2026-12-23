state: done
started: 2026-12-23 19:36 UTC
heartbeat: 2026-12-23 19:57 UTC
by: LJqxoW3R
outputs: claude/opening-run-sent-twice, 51664e7c3, PR 774

## Resume

2026-12-23 19:53 UTC: Count done and written at 41566d6a0: FIX 0/12 twice vs REL 10/12, refill -152 ms [-178,-129], 1.002x vs 1.050x. Next: CI on PR 774, line doc, scratch-merge line-doc size check, ledger done
2026-12-23 19:49 UTC: Smoke done (not counted, lab/next-run/rows/smoke-1223.jsonl). Count running: 12 rounds REL,FIX LTE X into /tmp/claude-0/rig/count.jsonl, copied to lab/next-run/rows/count-1223.jsonl as it lands; if stalled, rerun with FIRST=<next round>
2026-12-23 19:45 UTC: Draft PR 774 into claude/release-v0 (fix 19cec357c, protocol faba648f8). demo-series dbts_b1 ingesting in /tmp/claude-0/rig/rel; next: smoke, then 12 rounds per lab/next-run/README.md
2026-12-23 19:43 UTC: Protocol pre-registered at faba648f8 (docs/client/evidence/next-run-after-its-frames.md, lab/next-run). Rig in /tmp/claude-0/rig (rel, fix trees; server built); ingest/tools.sh + demo-series dbts_b1 running (data.sh); next: smoke 1 round (not counted), then lab/next-run/README.md's run, 12 rounds, rows into lab/next-run/rows/
2026-12-23 19:40 UTC: Fix+test at 19cec357c (gate cannot run here: no wasm-pack for client/transport/wasm/build.sh; CI read after the PR). Rig setup in /tmp/claude-0/rig: rel=trial tip 2f051f131 + log.patch, fix=same + 19cec357c's downloader.js; cargo lab-levers build, venv, ingest/tools.sh, scripts/demo-series.sh demo-series dbts_b1; next: run.mjs with a FIX arm (client from TREE_FIX on :8767), FORMS=LTE CELLS=nearby:X ARMS=REL,FIX RUNS=12
2026-12-23 19:39 UTC: Fix (a)+test pushed 19cec357c (test fails on the old trigger); next: gate --brief, then rig REL vs fix interleaved LTE X 12 rounds from claude/one-downloader-trial lab/one-bundle
2026-12-23 19:37 UTC: Branch claude/opening-run-sent-twice from release-v0 f893d7743 pushed; next: fix (a) in client/transport/downloader.js fillHandlers onFrame + test in downloader.test.mjs; then rig run from claude/one-downloader-trial lab/one-bundle
2026-12-23 19:36 UTC: claimed. Next: the brief.

## Result

Done. Fix (a) as the brief planned: `fillHandlers` issues the next run when the run's last owed frame lands, not its frame `to` (`client/transport/downloader.js`, one condition and a helper `owes`); nothing else changes. `claude/opening-run-sent-twice` at `51664e7c3`, draft PR 774 into `claude/release-v0`.
Test (`downloader.test.mjs`, *the next run after its run's last owed frame*): frame 9 of a 0-9 run before 8 issues no run, 8 then issues 10-19; mutated by putting the old trigger back, it fails (`[[0,9],[8,8],[10,19]]`).
Measured (pre-registered at `faba648f8` before the first counted visit; `docs/client/evidence/next-run-after-its-frames.md`): REL against FIX interleaved (Williams order), LTE stand-in X, 12 rounds, none void: a frame written twice in 0 of 12 FIX visits against 10 of 12 REL (frame 14, 461 454 B each); bytes 1.002× sent for each byte needed against 1.050×; the refill end FIX − REL −152 ms [−178, −129] (margin +40 ms): both tests pass, (b) not needed.
Fixtures and limits: the trial's `lab/exact-pauses/run.mjs` at `2f051f131` plus a FIX arm (`lab/next-run/`), `dbts_b1-q8-g8`, one link form, cell X, a 4-core cloud container, headless Chromium, product client and server over a relay stand-in; times only between the two arms; servers' CPU at most 0.06 s a visit; LOSS, CLEAN, DEEP18 and phones not run.
Gate: stops at its prerequisites here (no wasm-pack); CI's gate does not run on this branch or a PR into `claude/release-v0`. Every client test passes on release-v0 merged with the branch; comment budget and line-doc size hold (`docs/queue/OPENING-RUN-SENT-TWICE-FIX/gate.log`). The review, OPENING-RUN-SENT-TWICE-FIX-REVIEW, is next.
For the owner, in plain words: the viewer asked the server for the next batch of images as soon as the last image of the current batch arrived, but images travel separately and can arrive out of order, so it sometimes asked again for one still on its way and the server sent that image twice, about 0.46 MB wasted in most LTE visits. Now it asks only once every image of the batch has arrived. On the test link, nothing was sent twice and the batch finished about 0.15 s sooner.
