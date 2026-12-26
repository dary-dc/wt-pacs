state: done
started: 2026-12-26 13:17 UTC
heartbeat: 2026-12-26 15:21 UTC
by: dp46jd8k
outputs: claude/keep-alive-idle-cell dc9d70a05, PR 917 (draft, updated)

## Resume

2026-12-26 15:02 UTC: dc9d70a05: emulator run 51960381316 green, rows committed, §5 and design line, PR 917 body updated. Waiting on gate 51965066673 (docs only), then ledger done with /tmp result.
2026-12-26 14:51 UTC: run 51960381316 in its idle visits. Next: fetch artifact, commit rows, §5 result line, PR 917 body, done.
2026-12-26 14:21 UTC: third run: installed, then idle.sh exited silently at the uid read; now pm list packages -U and an ERR trap naming the line. Waiting on run 51960381316.
2026-12-26 14:00 UTC: aeb70bfc3: second run built both arms (a 65ea6d2b, b a5454269) and passed the tests, but idle.sh ended at the uid read (grep -m1 + pipefail); fixed, test reproduces it. Waiting on run 51957905070.
2026-12-26 13:39 UTC: 2cd240213: first run failed at the arm64 decoders (script copied to /tmp lost its root); fixed. Waiting on run 51955648054. Next as before.
2026-12-26 13:27 UTC: 38a1556d4 docs §5 and line doc. Waiting on run 51953754248 (compose job). Local gate cannot run (no WASM build in container); CI gate on the branch. Next: fetch artifact, commit rows to docs/transport/evidence/keep-alive-on-a-phone/emulator-2026-12-26/, §5 one line, PR 917 body, done.
2026-12-26 13:22 UTC: d6cb52461 tools (idle.sh SERVER_URL/SERVER_CERT, radio.py, charger reset trap, Visit.kt waitMs from event + polledMs), tests mutated; cd7343af2 workflow keep-alive-idle-cell.yml (run 51953754248). Next: wait for the run, commit its rows under docs/transport/evidence/keep-alive-on-a-phone/, update §5 and the line doc, gate, PR 917 body, done.
2026-12-26 13:19 UTC: Claimed 13:20; reading done. Next: on claude/keep-alive-idle-cell: serve.sh visit_json split + idle.sh SERVER_URL/SERVER_CERT; radio.py (batterystats filter) + charger reset trap in idle.sh; Visit.kt waitMs from event take time; arm64 + INTERVAL build in a new workflow keep-alive-idle-cell.yml; tests idle_test.sh, radio_test.py.
2026-12-26 13:17 UTC: claimed. Next: the brief.

## Result

Done: the keep-alive phone cell's four tools built on `claude/keep-alive-idle-cell` (PR 917 updated, draft, not merged), checked on an emulator, behaviour only.
(1) `idle.sh` takes a running server's address (`SERVER_URL`, `SERVER_CERT`) and starts none. (2) `waitMs` ends at the core's event for frame n/2; the 50 ms poll's reading kept as `polledMs`. (3) Around each visit the charger taken away, `batterystats` reset and read through `radio.py` (device radio lines and the app's uid section only), the charger given back after each visit and on every exit. (4) `keep-alive-idle-cell.yml` builds both arms with arm64-v8a and x86_64, b's interval `KEEP_ALIVE_S` (15 s).
Tests: `idle_test.sh` (8 checks, stub adb), `radio_test.py` (2); each mutated and seen to fail. Two faults found only on the emulator (an arm64 script copied out of its tree; the uid read ending the run under pipefail) fixed, the second now reproduced by the test.
Measured (emulator run 51960381316 at 2b6331231; GitHub Ubuntu runner, Android 16 x86_64 image, server on the runner, dbts_a1, 8 visits a b b a b a a b, no warm-up): a redialled in 4/4, its session ended 30.4–31.2 s into the idle; b kept one session in 4/4; the event's wait was 1.2–27.1 ms under the poll's in 8/8; 63.2–64.9 s on battery each visit; charger back after. The image counts no radio time, so the radio lines are shown to be read, not what a phone's radio costs. Rows: docs/transport/evidence/keep-alive-on-a-phone/emulator-2026-12-26/.
Not run: scripts/gate.sh locally (no WASM client build in the container); CI's gate green at 2b6331231 and dc9d70a05. Nothing on a phone or the lab host.
In plain words: the kit for the phone test is ready. It can point the test app at the lab server, times the wait for the next picture to the millisecond instead of to the nearest 50 ms, and reads how long the phone's radios were on during each visit, always plugging the charger back in. On an emulator the app without keep-alive lost its connection after 30 s idle and had to dial again; the one with a 15 s keep-alive kept it.
Owner: which keep-alive intervals the phone runs (15 s as built; 1 s is proposed elsewhere); each is one more build.
