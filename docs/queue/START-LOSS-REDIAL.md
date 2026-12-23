state: started
started: 2026-12-23 10:03 UTC
heartbeat: 2026-12-23 10:06 UTC
by: ixRYs3Yi
outputs: (none yet)

## Resume

2026-12-23 10:06 UTC: 10:50 read: the trial's miss is not a loss after open. Its first picture came from the cache (cfg.cache, serveKept) before the app link dialled (native 'dial' at +2.2 s, picture at ~+1.1 s); the link closed 1006 before its 'open', so openSession rejected, firstDial rethrew a non-timeout error, command() sent failed -1, consumer rejected. In WS/WT no macrotask separates open from 'started'. Next: rig repro of a first dial lost outright on ts and ws (fake-session gets ?client=ws), fix firstDial under survival, branch claude/start-loss-redial from release-v0 d38be878b.
2026-12-23 10:03 UTC: claimed. Next: the brief.

## Result
