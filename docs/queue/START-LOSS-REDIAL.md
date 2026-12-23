state: started
started: 2026-12-23 10:03 UTC
heartbeat: 2026-12-23 10:11 UTC
by: ixRYs3Yi
outputs: claude/start-loss-redial, 3fbc435f5, PR 736

## Resume

2026-12-23 10:11 UTC: 11:55 draft PR 736 (claude/start-loss-redial 3fbc435f5 into claude/release-v0). Gate steps log pushed. Next: read CI's gate on 3fbc435f5, then ledger.py done.
2026-12-23 10:10 UTC: 11:35 fix pushed (firstDial re-dials any failure under survival; docs corrected in place; client line doc). Dispatch ts 740/740, downloader ts 52/52 locally. Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/START-LOSS-REDIAL/gate.log, draft PR into claude/release-v0, done.
2026-12-23 10:08 UTC: 11:15 repro pushed 5eebe9168 (fails on release-v0 over ts and ws: 'dial refused', 'WebSocket dial failed (code 1006)'). Fix in firstDial (any failure re-dialled under survival, up to tries) passes, two mutants killed. Next: full dispatch+downloader rigs, node tests, docs (ARCHITECTURE §A dial that never settles, client/README clause row), gate, draft PR.
2026-12-23 10:06 UTC: 10:50 read: the trial's miss is not a loss after open. Its first picture came from the cache (cfg.cache, serveKept) before the app link dialled (native 'dial' at +2.2 s, picture at ~+1.1 s); the link closed 1006 before its 'open', so openSession rejected, firstDial rethrew a non-timeout error, command() sent failed -1, consumer rejected. In WS/WT no macrotask separates open from 'started'. Next: rig repro of a first dial lost outright on ts and ws (fake-session gets ?client=ws), fix firstDial under survival, branch claude/start-loss-redial from release-v0 d38be878b.
2026-12-23 10:03 UTC: claimed. Next: the brief.

## Result
