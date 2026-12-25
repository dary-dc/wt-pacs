state: done
started: 2026-12-25 06:56 UTC
heartbeat: 2026-12-25 07:09 UTC
by: AGVqRAJq
outputs: docs/queue/CHANNELS-PORT-TO-WORKER-REVIEW/findings.md, claude/channels-port-to-worker-review 995e2c9d3 (mutant, not for merging), fix rows appended

## Plan

Blind review of PR 870 (`claude/channels-port-to-worker` at 24426d1ea), §Reviews and the brief's two checks.
* Order: the protocol commit 2e6d5cb9e before every run on the branch (the runs' created times); the committed rows equal to the runs' artifacts.
* Numbers: `read.py` rerun on the committed rows against the page's tables; an independent script recomputes offsets, latencies and means.
* The hold held: every held block of a main-thread arm has a message delayed 30 ms or more, and every held cell holds one such block.
* The handing-over broken on purpose: a mutant `page.js` keeping the worker's port on the main thread and passing its messages on, run on the
  Android emulator by a new workflow on `claude/channels-port-to-worker-review` only; the verdict test (held p50 more than 10 ms above idle) must fire.
* `read_test.py` rerun and its mutants redone; nothing outside the brief changed; the simpler form looked for; any arm below its best.
* Findings in `docs/queue/CHANNELS-PORT-TO-WORKER-REVIEW/findings.md`; blockers append their fix row and its review; ends with the verdict.

## Resume

2026-12-25 07:02 UTC: 07:20 UTC: read_test mutants all killed (8); merged tree line docs within size, links unchanged; one unreported complete iOS 18.6 run found in run 51739045098's artifact. Waiting on mutant run 51743640087; gate --quick --parts lab running on the merged tree. Next: read the mutant's android.json with read.py, findings, fix rows for the iOS socket arm.
2026-12-25 06:59 UTC: 07:05 UTC: rows equal the artifacts, read.py reproduces the page, the hold held in every held block; mutant fd00306ba pushed on claude/channels-port-to-worker-review (workflow port-to-worker-mutant). Next: wait for its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/channels-port-to-worker-review), read its android.json with read.py, write findings.
2026-12-25 06:56 UTC: claimed. Next: the brief.

## Result

Done, with one blocker: `docs/queue/CHANNELS-PORT-TO-WORKER-REVIEW/findings.md`. Blind review of PR 870 (`claude/channels-port-to-worker` at 24426d1ea); not merged.
Holds: protocol 2e6d5cb9e before every run; committed rows byte-equal to runs 51739045098 and 51738658861; read.py and an independent script reproduce every figure on the page.
The hold held: every held block of a main-thread arm has a message delayed 30 ms or more (Android 80/80, each iOS runtime 40/40).
The handing-over broken on purpose (mutant fd00306ba on `claude/channels-port-to-worker-review`, run 51743640087, Android emulator, WebView 133): `port-worker` held − idle p50 +25.0 ms (11 B) and +26.3 ms (1 210 937 B), so the 10 ms refutation fires. read_test's 8 mutants killed.
Merged tree: line docs in size, links as the base, `gate.sh --quick --parts lab` green; the full gate and CI's did not run.
B1: the iOS half tried only the scheme response; the loopback WebSocket from our worker, named as owed, is what the brief's "whatever iOS offers" asks for. m1: a complete, unreported iOS 18.6 run (51739045098's artifact; agrees with I2). m2: the iOS stream reader copies each frame once per chunk. m3: iOS's why is unsourced.
Appended CHANNELS-PORT-TO-WORKER-FIX and CHANNELS-PORT-TO-WORKER-FIX-REVIEW.
Behaviour only: an emulator and simulators order the arms and give no phone figure.
For the owner: the Android result is sound and the test catches a broken handover. The iPhone half still needs the local-socket way, which the fix row runs.
