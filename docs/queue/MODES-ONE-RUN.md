state: started
started: 2026-12-06 02:46 UTC
heartbeat: 2026-12-06 06:41 UTC
by: 1insMNc3
outputs: claude/modes-one 1b3ca7383 (lab/modes/run.mjs, summary.mjs; rows lab/modes/rows-1206.jsonl as they land)
## Resume

Claimed 2026-12-06 02:46 UTC. Next: read docs/design/modes.md §6 at f9d5f9be6 (and MODES-ONE-FIX-REVIEW's n1-n4), set up the rig (server, lab/order.mjs,
jump.mjs, link_impair.py), port H by hand, run cells in the pre-registered order, pushing rows per cell to claude/modes-one.

2026-12-06 02:59 UTC: harness lab/modes/run.mjs pushed on claude/modes-one (bd91858b8). Rig: P tree = worktree of claude/release-2026-12-07
972b5fe3b; meson pip-installed for ingest/tools.sh; server/scripts/gen_dev_cert.sh run; fixtures building with
scripts/demo-series.sh /home/user/demo-series dbts_b1 usb_cine_long uscine_crc1. If resumed: redo that setup, then run cells in
§6.6's short-time order (C, RT g1, B, X, RT g8), rows to lab/modes/rows-1206.jsonl on claude/modes-one, pushed per cell.

2026-12-06 03:06 UTC: fixtures built (15 min), smoke run of RT, B, X, C on CLEAN passed (one visit each). The full run started 03:05 UTC with
/tmp driver: blocks in §6.6's order (C on both clips, RT g1, B, X, RT g8), LTE+LOSS 15 runs, CLEAN 9, each block committed
and pushed as lab/modes/rows-1206.jsonl. C arms P,AA,F (V added on CLEAN as the check); DBT arms P,AA,F,V. If resumed: the
blocks already in the rows file are done (git log of claude/modes-one names each); rerun the rest with lab/modes/run.mjs
(its header's command), then node lab/modes/summary.mjs lab/modes/rows-1206.jsonl. Estimated 3-4 h.

03:48 UTC: block 1 (uscine_crc1 C, LTE+LOSS) done, 90 rows pushed; ~22 s a visit, so the whole run ends near 08:30 UTC.

04:23 UTC: blocks 1-3 done (uscine_crc1 C all forms, usb_cine_long C LTE+LOSS), 216 rows pushed; block 4 running.

05:04 UTC: C done on both clips; RT g1 LTE+LOSS done (F better on LOSS R and T: §6.5.1's H re-check owed after the main blocks, H tree = 972b5fe3b + lab/modes/headfirst.patch). 373 rows.

06:22 UTC: main run done 06:19 (876 rows, every block of §6.6 run, pushed). Phase 2 running: §6.5's re-runs of
unresolved cells into the same rows file (FIRST continues the rounds), and §6.5.1's H-against-F re-checks (9 runs) into
lab/modes/rows-1206-h.jsonl, on every cell and form where F came out better (g1 RT LOSS and CLEAN, g1 B LOSS and CLEAN, g8 RT LTE and
CLEAN, usb_cine_long C CLEAN). If resumed: compare git log of claude/modes-one with that list, run what is missing, then summarise.
