state: done
started: 2026-12-25 02:43 UTC
heartbeat: 2026-12-25 04:47 UTC
by: h7xBEcXJ
outputs: claude/one-downloader 0b60460c02, draft PR 861

## Resume

2026-12-25 04:37 UTC: Gate running in /home/user/od on cf557c05a (unshallowed the clone for check_links' history lookups). Next: done with the result; PR 861 text.
2026-12-25 04:25 UTC: Result pushed cf557c05a: not fine (the step not shown a tie at 12 rounds; all else tie or better); defect found (a lost exact ask failed as refused) fixed 91e92f6f4 with test; DOWNLOADER-STEP-TIE + review appended (dee4222bc). Next: full gate in /home/user/od (log to /tmp/wt-ledger/docs/queue/DOWNLOADER-FINAL-CHECK/gate.log), line-doc scratch merge, PR text, done.
2026-12-25 04:03 UTC: Extra rounds 6-11 running (run2.log, at round 9). Next: rule.py, rows committed, pair-check.mjs, gate.
2026-12-25 03:49 UTC: 6 counted rounds done 03:48 (/home/user/runs/rows.jsonl): not decided on both forms (15 of 48 visits VOID, LTE step wide), so the protocol's 6 more rounds run (FIRST=6, run2.log), until ~04:15. Rig deviation found: this relay has no last_full, so every X visit waited the 45 s cap; bytes read with fillDone alone.
2026-12-25 03:32 UTC: Counted run in progress (/home/user/runs/rows.jsonl, 14 visits of 48). Next: rule.py, rows to lab/one-downloader-check/rows/, pair-check.mjs (QUIC, WS, reconnect, older server), gate.
2026-12-25 03:25 UTC: Smoke (1 round LTE, not counted) passed 03:25. Counted run started 03:25 after the protocol 299731914: REL=/home/user/rel OD=/home/user/odrun DIR=/home/user/demo RUNS=6 OUT=/home/user/runs/rows.jsonl node lab/one-downloader-check/run.mjs; then rule.py, raw rows to the branch, gate (wasm pkg built), page checks.
2026-12-25 03:14 UTC: Protocol pre-registered at 299731914 (03:14 UTC), before any counted visit. demo-pair to one --root server 851158b9d. Waiting on builds: ingest tools (/home/user/tools.log), wasm-pack (/home/user/prereq.log); then demo-series dbts_b1, both trees built with log.patch (/home/user/rel at 2b7610d05, /home/user/od), smoke visit, the run.
2026-12-25 03:09 UTC: Draft PR 861 (claude/one-downloader 4e83253ee into claude/release-v0). Installing gate prerequisites (wasm32, wasm-pack, cargo-audit) per README; next: gate, page checks, protocol page pushed before the counted run.
2026-12-25 03:08 UTC: Steps 1-2 pushed: claude/one-downloader 4e83253ee (code dff7b49a7, docs e4c1a7649, PR 852's patch+test, mutant killed). Next: full gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/DOWNLOADER-FINAL-CHECK/gate.log in /home/user/od), draft PR into claude/release-v0, page checks QUIC+WS, the pre-registered run.
2026-12-25 03:04 UTC: Step 1 code pushed: claude/one-downloader dff7b49a7 (fast-forward from the release 2b7610d05): one downloader, no pause, no lab keys, exact frames cached, dialling link names exact. Server tests 190 pass; client node tests pass; cache test mutants killed. Next: evidence pages + docs (ARCHITECTURE, client README/design, WIRE ?exact=), then PR 852's patch, gate, page checks, the pre-registered run (worktree /home/user/od).
2026-12-25 02:45 UTC: Started 02:45. Porting the design (PRs 833/842/846 product diff, minus the pause and the lab keys) onto claude/release-v0 2b7610d05 in a worktree; claude/one-downloader exists as an old ancestor of the release (PR 672), to be fast-forwarded. Next: push step (1).
2026-12-25 02:43 UTC: claimed. Next: the brief.

## Result

Done 12-25. Not fine: the step is not shown a tie. claude/one-downloader 0b60460c02, draft PR 861 into claude/release-v0, not merged.
Built from the release's tip 2b7610d05: one downloader as the only way (second downloader, its session, its exact transport fetch removed; +161 -71 code lines), exact frames kept in the view's cache, ?exact= coded as the view's path (/id/ hex, which the trial missed), a dialling link names the exact series, the demo's pair from one --root server; PR 852's quinn-proto patch with its test (patch removed: 38, 40 of 48 fill streams begun, red).
Measured (pre-registered 299731914 before the first visit; one 4-vCPU container, headless Chromium, software decode, the link relay, dbts_b1 nearby; 12 rounds, 96 visits, 25 void): against the release, first picture tie on LTE and LOSS; Lossless on a press faster (-68 ms LTE, -1446 ms LOSS); jump tie or better (-22, -681 ms); bytes sent a byte needed 1.0198 vs 1.0204 (LTE), 1.031 vs 1.578 (LOSS); the step +7 [-31, +49] ms LTE, -12 [-43, +33] LOSS, over its 19-20 ms margin: not shown a tie.
Rig deviation: the relay prints no last_full, so bytes are read with fillDone alone (bytes.py).
Defect found by the page check and fixed (91e92f6f4): a lossless frame lost with its session was failed as a refusal (2 of 3 reconnects); now asked again, test aLostExactAskIsAskedAgain, mutant red; page check 6 of 6. QUIC, WebSocket, an older server (refuses the press by name) and the demo's check pass.
Gate OK in 1028 s at cf557c05a (docker, nginx, netem, lavapipe, PyYAML skipped by name); CI did not run.
Appended DOWNLOADER-STEP-TIE and its review: the step alone, five a visit, before the merge.
For the owner: one downloader brings the lossless frame sooner (much sooner on a lossy link), jumps as fast or faster, opens as fast and sends fewer bytes; the code is simpler. The only reading not proven equal is the time to show the next slice, which differed by a few milliseconds either way with too much noise to call; a short measurement of that alone is queued, and the merge waits for it.
