state: started
started: 2026-12-06 02:46 UTC
heartbeat: 2026-12-06 02:59 UTC
by: 1insMNc3
outputs: claude/modes-one (rows and the verdict), nothing pushed yet
## Resume

Claimed 2026-12-06 02:46 UTC. Next: read docs/design/modes.md §6 at f9d5f9be6 (and MODES-ONE-FIX-REVIEW's n1-n4), set up the rig (server, lab/order.mjs,
jump.mjs, link_impair.py), port H by hand, run cells in the pre-registered order, pushing rows per cell to claude/modes-one.

2026-12-06 02:59 UTC: harness lab/modes/run.mjs pushed on claude/modes-one (bd91858b8). Rig: P tree = worktree of claude/release-2026-12-07
972b5fe3b; meson pip-installed for ingest/tools.sh; server/scripts/gen_dev_cert.sh run; fixtures building with
scripts/demo-series.sh /home/user/demo-series dbts_b1 usb_cine_long uscine_crc1. If resumed: redo that setup, then run cells in
§6.6's short-time order (C, RT g1, B, X, RT g8), rows to lab/modes/rows-1206.jsonl on claude/modes-one, pushed per cell.
