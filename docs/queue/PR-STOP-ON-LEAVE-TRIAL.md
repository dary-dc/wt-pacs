state: done
started: 2026-12-23 19:35 UTC
heartbeat: 2026-12-23 21:20 UTC
by: GPVxar9L
outputs: claude/pr-stop-on-leave ca1304563, PR 780

## Resume

2026-12-23 21:15 UTC: count done, results pushed f45d197c1 (PRS proposed: J1 below PR on DEEP18, LTE; CLEAN no gain; LOSS not decided); next: wasm build for the gate, gate --quick, line-doc size check on the target, draft PR into claude/one-downloader-trial, done
2026-12-23 21:02 UTC: rounds 24-35 LOSS pushed, still wide; rounds 36-47 running (scratchpad/count.sh 36 12 LOSS); next: rule, summaries, results, line doc, gate, PR
2026-12-23 20:51 UTC: rounds 12-23 pushed: CLEAN decided (no gain); LOSS wide: rounds 24-35 running (scratchpad/count.sh 24 12 LOSS); next: rule, 36-47 if wide, results
2026-12-23 20:43 UTC: rounds 12-23 LOSS, CLEAN running (373 visits); next: rule, more rounds while wide, results
2026-12-23 20:33 UTC: rounds 0-11 pushed: DEEP18, LTE decided (J1 below PR's); LOSS, CLEAN wide: rounds 12-23 running (scratchpad/count.sh 12 12 LOSS,CLEAN); next: rule, more rounds to 48 while wide, results
2026-12-23 20:16 UTC: count running (rounds 0-11, 153 of 288 visits pushed); next: rule.py, rounds by form, results
2026-12-23 20:07 UTC: count running (rounds 0-11, 79 visits pushed); next: rule.py, rounds by form, results
2026-12-23 19:57 UTC: pilot pushed 9322a92ca; count running from 19:57: /tmp/claude-0/-home-user-wt-pacs/c2dbeb75-2e00-5549-89e5-69702b746b75/scratchpad/count.sh 0 12 LOSS,DEEP18,LTE,CLEAN (rows to lab/stop-on-leave/rows/count-1223.jsonl); next: rule.py, add rounds by form to 48, results
2026-12-23 19:43 UTC: page pre-registered 9894f4fbd; next: demo-series dbts_b1 (ingest/tools.sh with meson from a scratch venv), the pilot, then the count: TREE=/tmp/claude-0/tree (b16e8beb5 + lab/one-bundle/log.patch, built lab-levers) REFILL_XJ=1 ARMS=REL,PR,PRS CELLS=nearby:X,nearby:XJ RUNS=12 node lab/exact-pauses/run.mjs
2026-12-23 19:40 UTC: built b16e8beb5 (stopOnLeave: cancelFrame, downloader release, controller #left; tests mutated); next: the page pre-registered, then build servers + demo-series, pilot, count
2026-12-23 19:35 UTC: claimed; branch claude/pr-stop-on-leave from claude/one-downloader-trial 2f051f131 pushed; next: build the per-ask cancel under a lab key (frame-session.ts requestFrame, downloader.js release, #fetchExact third outcome)
2026-12-23 19:35 UTC: claimed. Next: the brief.

## Result

Done. `claude/pr-stop-on-leave` ca1304563, draft PR 780 into `claude/one-downloader-trial`; the page is `docs/client/evidence/exact-stream-stopped-on-leaving.md`.
Built under the lab key `stopOnLeave`: cancelFrame in frame-session.ts, the consumer's cancel, the downloader's release, and #fetchExact's third outcome. Each is tested and mutated. +30 −3 client lines, nothing in the server.
Measured (one container, headless Chromium, the link relay, dbts_b1; 576 visits, REL/PR/PRS interleaved; page pushed before the count at 9894f4fbd): J1 is below PR's on DEEP18 (−113 ms [−186, −62]) and LTE (−87 [−108, −21]). No gain on CLEAN. LOSS is not decided: wholly below 0, but wide at 48 rounds. The press ties PR on every form. The stop sends 0.25 to 1.05 MB of the exact frame for nothing (0.12× to 0.49× of it). Link bytes in XJ are under PR's on every form.
Verdict by the rule: PRS is proposed over PR. In the same commit, design.md's line and the transport line doc were updated, the line doc trimmed to 12 280 B.
E's verdict was corrected meanwhile (E passes at its fix, 914ea66f1, merged in here). This run does not rank PRS against E.
Nothing found needs a new fix row. PR's bytes sent twice are its pause's, already measured. The LTE frame 14 sent twice already has its fix queued. The double STOP_SENDING count is not traced and costs only a few bytes.
Gate: client, TS, server (lab-levers), comment-budget and line-doc steps were run here and pass. scripts/gate.sh stops at its prerequisites because the WASM client is missing and wasm-pack is not in this container (log in docs/queue/PR-STOP-ON-LEAVE-TRIAL/gate.log). PR 780's CI is the check.
For the owner: if two downloaders are kept, the cancel is worth adding to P with R. The choice between E and P with R plus the cancel is yours.
