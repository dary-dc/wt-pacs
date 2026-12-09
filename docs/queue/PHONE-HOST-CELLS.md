state: started
started: 2026-12-09 00:30 UTC
heartbeat: 2026-12-09 00:43 UTC
by: yiw5Rzu4
outputs: claude/phone-host-cells 7443966cc (claude/release-v0 4c07d34da with claude/device-round-mobile merged: the kit on V0's client)
## Resume
Read: the card (ledger), round-3-mobile.md and survival-device.md (claude/device-round-mobile d4a2bc21d), connection-migration.md §5
(claude/migration-official 265ba3a7b), the host's rows (HOST-FIRST-RUN, -FIX, HOST-T7-PUBLISH, HOST-EXACT-4434, VM-SETUP).
Found so far: (1) both drivers' mirrored() fetch dbts_b1-level from the host, which serves only dbts_b1-q8-g8, dbts_b1, usb_cine:
they refuse at start unless the host gets dbts_b1-level; (2) the drivers serve claude/device-round-mobile's own client (12-03 base
5ef5da302), not claude/release-v0's; (3) the migration cell needs a telemetry series-server on the host (UDP 4434 free in host mode).
Done: claude/phone-host-cells 7443966cc pushed (the merge, docs/lines/client.md kept the release's). The fixture us_cine_smoke is a stub
(19-byte frames), so its dry run failed on both trees (rig); a synthetic g1024 (50 frames, 82 MB) made in the scratchpad.
Also found: release-v0 removed #lostOnce (c4737b49c), so survival O's predicted withholding is the 12-06 client's, not V0's.
Next (was: try the drivers on a release-v0 tree (merge device-round-mobile into claude/phone-host-cells from release-v0) with their dry
runs; then write the card section on the ledger.
## Result
