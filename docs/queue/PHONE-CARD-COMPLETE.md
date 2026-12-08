state: started
started: 2026-12-08 14:29 UTC
heartbeat: 2026-12-08 14:32 UTC
by: hLUpfn7c
outputs: docs/phone-rows/run-card-2026-12.md on claude/work-ledger (pending)
## Resume
Read: the card, PHONE-ROUND-SITTING-1 (running, at the day-before block: nothing to repeat yet), every folded row's status file.
Pins (each cell at its reviewed commit): claude/us-element fb73ee025 (P, F, M, cell C's software arm, WebGPU, C1-C3's decoder
attribution and its fix; the tip, docs only after b8a1693ea); claude/hardware-table bff4f67a0 (G 8; 10c6ac087's energy fix is under
review, left out); claude/window-size-trade 72819d6cd (cell 11 and the sliding arm). Left out: DECODED-STORE-ARMS (started, stalled),
the energy cell (HW-ENERGY-PROTOCOL-FIX-REVIEW started, not done).
Card drafted on claude/work-ledger (sittings table, sitting 2's order, new cells P, F, M, 2 at G 8, GPU, 12; C1-C3's commands
replaced; Before sitting 2). Colour cells' attribution re-run at fb73ee025: 89 of 89 loads (5, 56, 28) as expected.json, planted
lines none, range_cost_summary identical with the decoders file present.
Units at bff4f67a0 (make_dbt_units --slices 12): byte for byte §23.4's sizes (5 636 600, 2 656 487, 5 518 965, 2 600 633).
Running (14:33 UTC, about 25 min): /tmp/claude-0/pc/dry.sh, its logs in /tmp/claude-0/pc/dry/. If lost: the worktrees at the pins,
BUILD and DATA from main's ingest/tools.sh and scripts/demo-series.sh, then the commands listed next.
Next: dry runs at the pins: phone.sh dry, hwclip.sh dry (us-element fb73ee025); make_dbt_units --slices 12 + hwdbt.test.mjs
--rounds 2 (hardware-table bff4f67a0); gpu_depth.sh dry; window-size sliding ARMS=S-transfer,S-transfer,S-shared (72819d6cd);
rows to docs/phone-rows/raw/card-complete-2026-12-08/; then the card's Checked-here section and the owner's paragraph.
