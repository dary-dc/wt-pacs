state: started
started: 2026-12-26 01:10 UTC
heartbeat: 2026-12-26 01:13 UTC
by: 2eASFUeg
outputs: claude/switch-client-keep-on-lost

## Resume

2026-12-26 01:13 UTC: Branch claude/switch-client-keep-on-lost at release-v0 f238db911, nothing yet. Rows on file: in 5 of 10 NQR switches the change fires at new_link before any del_route, del_addr follows in 0.1-2.5 ms, so option (1) read only at the change cannot tell; plan: path::routed (bind old source+network, connect) replaces still_assigned at the change, and each netlink while an old connection is kept retires it once its path no longer routes; test via a cfg(test) Lost signal. Next: implement in lab/switch-client/src/{path,run}.rs, cargo test -p switch-client.
2026-12-26 01:10 UTC: claimed. Next: the brief.

## Result
