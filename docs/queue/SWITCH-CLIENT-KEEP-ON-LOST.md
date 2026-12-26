state: started
started: 2026-12-26 01:10 UTC
heartbeat: 2026-12-26 01:18 UTC
by: 2eASFUeg
outputs: claude/switch-client-keep-on-lost fb18b56c8

## Resume

2026-12-26 01:18 UTC: Done: c6ac37650 (path::routed, lose_old, fill re-asked from first owed; test a_loss_after_a_make_before_break..., mutants M1-M4 fail), fb18b56c8 (README, line doc). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-KEEP-ON-LOST/gate.log, line-doc size step on a scratch merge onto release-v0, draft PR into claude/release-v0, ledger done.
2026-12-26 01:13 UTC: Branch claude/switch-client-keep-on-lost at release-v0 f238db911, nothing yet. Rows on file: in 5 of 10 NQR switches the change fires at new_link before any del_route, del_addr follows in 0.1-2.5 ms, so option (1) read only at the change cannot tell; plan: path::routed (bind old source+network, connect) replaces still_assigned at the change, and each netlink while an old connection is kept retires it once its path no longer routes; test via a cfg(test) Lost signal. Next: implement in lab/switch-client/src/{path,run}.rs, cargo test -p switch-client.
2026-12-26 01:10 UTC: claimed. Next: the brief.

## Result
