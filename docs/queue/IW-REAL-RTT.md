state: started
started: 2026-12-06 11:26 UTC
heartbeat: 2026-12-06 11:28 UTC
by: 3S4d14Qy
outputs: claude/cell-profiles 17b41f26e (harness cell `forms`, protocol pre-registered in docs/transport/evidence/initial-window-real-rtt.md); rows to come
## Resume
2026-12-06 11:28 UTC: harness and protocol pushed (claude/cell-profiles 17b41f26e). Running now: `OUT=$PWD/lab/links/rows/first-ask-forms-2026-12-06.jsonl bash lab/scripts/first_ask_cells.sh forms 7` (Verizon-LTE-short.down fetched into lab/.traces as profile_cells.sh does; build `cargo build -p series-server -p pack-series; (cd lab && cargo build -p window-harness)`). Next: push the rows, summarise (median per arm, paired against fresh iw 12000 / push iw 12000), write the result into the evidence file, design.md's Open line, V0-INVENTORY T2, the codecs/transport line doc.
