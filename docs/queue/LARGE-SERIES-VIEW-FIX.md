state: done
started: 2027-01-02 12:17 UTC
heartbeat: 2027-01-02 12:50 UTC
by: QpERGzzN
outputs: claude/large-series-view-fix, 52d8dc48e9, PR 1116

## Resume

2027-01-02 12:32 UTC: CI's gate failed only on client.md over 12 288 bytes; trimmed at 52d8dc48e9, CI rerunning; next: read CI, then ledger.py done
2027-01-02 12:26 UTC: Page and gate log on the ledger; PR 1116 CI gate running; next: read CI's result, then ledger.py done
2027-01-02 12:24 UTC: Fixes, tests, line doc pushed; draft PR 1116 into claude/release-v0; gate blocked locally by missing wasm-pack (CI's gate on PR is the check); next: page.md and gate.log on the ledger, then ledger.py done
2027-01-02 12:19 UTC: Both fixes and three tests pushed on claude/large-series-view-fix (mutated); next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LARGE-SERIES-VIEW-FIX/gate.log, line doc, draft PR into claude/release-v0, page.md
2027-01-02 12:17 UTC: claimed. Next: the brief.

## Result

Done: two large-series breaks in client/view/controller.js fixed on claude/large-series-view-fix 52d8dc48e9, draft PR 1116 into claude/release-v0, not merged.
(1) wantOrder with a direction reads its sides by index, not shift(): the order equals the old code's frame for frame (n 61, every frame, g 1/3/8, both directions, held or not); 200k frames best of three under 100 ms (measured 70-99 ms; shift() restored: 7.1 s, fails).
(2) memoryWindow is at least 1: a 12000² 16-bit frame's opening want is [0] under every preset (was empty); mutated.
Fixtures: functions in Node 22, 4-core cloud container; no series opened, no browser, no phone. The 100 ms bound is wall time, about 1.3x margin.
Gate: not runnable here (wasm-pack missing; nothing installed); client node tests and comment budget pass locally; CI green at 52d8dc48e9 after one red on the client line doc's byte limit, trimmed.
Page: docs/queue/LARGE-SERIES-VIEW-FIX/page.md. Next: LARGE-SERIES-VIEW-FIX-REVIEW.
