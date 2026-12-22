state: done
started: 2026-12-22 18:24 UTC
heartbeat: 2026-12-22 18:31 UTC
by: zwibgTCE
outputs: claude/idle-decoders, b89f93e58, PR 646

## Resume

2026-12-22 18:26 UTC: B1, m1, m2 fixed and tested at b89f93e58 on claude/idle-decoders, each test failing on its reverted fix; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/IDLE-DECODERS-FIX-2/gate.log, then ledger.py done
2026-12-22 18:24 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 of docs/queue/IDLE-DECODERS-FIX-REVIEW/findings.md closed on claude/idle-decoders at b89f93e58 (PR 646 updated, draft).
B1: idle() counts a decoder owed its group's next frame (`&& !holdsAGroup(d)`); test aGroupsNextFrameLatePastTheCountdownIsDecoded (groupLength 4, frame 1 on the wire 60 ms past idleDecoderMs 20) fails on the reverted fix ("2 decoders, failed 1").
m1: test aFrameQueuedDuringTheCountdownKeepsThePool fails with both guards dropped; dispatch's clearTimeout then dropped, the timer's idle() recheck kept, and the test fails with the recheck removed.
m2: test idleDecodersStartAgainOnNeed (startOnNeed, decoders 2) fails with count = cfg.decoders ("2 new").
Page docs/client/evidence/idle-decoders.md §The settings corrected in place (the group case, dated), its scope names it; tests and mutants listed; no rerun (groupLength 1 rows unchanged). docs/lines/client.md one line.
Checked (container, measured as pass/fail only): client/transport/downloader.test.mjs and 20 other client node suites green; comment budget ok. Not run here: scripts/gate.sh stops at its prerequisite client/transport/wasm/pkg (wasm-pack absent, not installed by rule; log docs/queue/IDLE-DECODERS-FIX-2/gate.log); three suites needing a TS build (client/transport/ts/test, client/telemetry/test) not run; CI runs no gate on PRs into claude/release-v0.
For the owner: when the setting that ends idle decoders was on, a video-style series could lose a frame if the next frame of a group arrived slowly; that is fixed and tested, and nothing else changed. No decision is asked.
