state: done
started: 2026-12-26 01:10 UTC
heartbeat: 2026-12-26 01:24 UTC
by: 2eASFUeg
outputs: claude/switch-client-keep-on-lost, 1c955b835, PR 949

## Resume

2026-12-26 01:18 UTC: Done: c6ac37650 (path::routed, lose_old, fill re-asked from first owed; test a_loss_after_a_make_before_break..., mutants M1-M4 fail), fb18b56c8 (README, line doc). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SWITCH-CLIENT-KEEP-ON-LOST/gate.log, line-doc size step on a scratch merge onto release-v0, draft PR into claude/release-v0, ledger done.
2026-12-26 01:13 UTC: Branch claude/switch-client-keep-on-lost at release-v0 f238db911, nothing yet. Rows on file: in 5 of 10 NQR switches the change fires at new_link before any del_route, del_addr follows in 0.1-2.5 ms, so option (1) read only at the change cannot tell; plan: path::routed (bind old source+network, connect) replaces still_assigned at the change, and each netlink while an old connection is kept retires it once its path no longer routes; test via a cfg(test) Lost signal. Next: implement in lab/switch-client/src/{path,run}.rs, cargo test -p switch-client.
2026-12-26 01:10 UTC: claimed. Next: the brief.

## Result

Done. Draft PR 949 into claude/release-v0, at 1c955b835 on claude/switch-client-keep-on-lost. Not merged.
Rows on file (derived): in 5 of 10 NQR switches the change fires at a new_link, before any del_route, and del_addr follows 0.1 to 2.5 ms later. A check made only at the change cannot read the loss.
Change: path::routed (address plus Android network, connected) replaces still_assigned at the change. Each rtnetlink message while an old connection is kept closes it once its path stops routing (a `lost` row) and asks what it kept on the new connection.
Also fixed: a fill's kept frames were asked one by one, which ends the server's fill (WIRE.md §An ask during a fill). They are now asked as a fill from the first owed frame. No flag added.
Checked on loopback (debug build, 8 frames of 8 MiB): the new test passes and the run ends in about 3 s. It cannot compile at the parent. Three mutants fail it, one with a 20 s timeout. The routed test fails with the network mark dropped. The arrival test passes. 26 of 26 tests passed, three runs.
Not checked: the one rtnetlink line that calls routed on the kept path (loopback cannot lose a route). Android's refusal of a network with no route is theory. native-transport-change.yml is not on the branch, so the emulator was not rerun.
Gate: --quick --no-browser --parts lab passed. The full gate stops at its prerequisites here (no built WASM client). CI did not run. The line doc was trimmed to 12 272 bytes on a scratch merge.
For the owner: when Wi-Fi went on the phone emulator, our test client sometimes thought Wi-Fi had only been joined by mobile data. It kept waiting on the dead Wi-Fi connection for one frame, for 30 s. Now it notices the Wi-Fi path is gone within milliseconds of the phone saying so and asks for that frame over mobile data. This was shown on a simulated loss and not yet on the emulator.

**Superseded 2026-12-26** by RECONNECT-KEEPS-DEAD-WIFI's fix (PR 945, `099f0482b`), kept by RECONNECT-KEEPS-DEAD-WIFI-REVIEW (`docs/queue/RECONNECT-KEEPS-DEAD-WIFI-REVIEW/findings.md`): simpler, and it covers an old path dark with no loss word after the change, which this fix leaves to the 30 s idle timeout. PR 949 and its branch are kept, not merged.
