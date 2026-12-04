state: started
started: 2026-12-04 15:07 UTC
heartbeat: 2026-12-04 15:13 UTC
by: Spyzeto2
outputs: claude/frame-copy (from claude/release-2026-12-04)
## Resume
2026-12-04 15:13 UTC: pushed c097a78bb (lab switches copyBuffer "kept" and pack "native", off by default, tests mutated six ways) and the paper count plus the pre-registered protocol (docs/client/evidence/copying-a-frame-out-of-the-decoder.md §1-§2) with the rig lab/viewer/frame-copy.mjs. Fixtures building: scripts/demo-series.sh /home/user/series dbts_b1 dbts_a1 usb_cine (rebuild in a fresh container). Next: pass T (8 rounds, CINE_S 0) and pass M (3 rounds, CINE_S 90), from the tree root: NODE_PATH=$(npm root -g) node lab/viewer/frame-copy.mjs /home/user/series 8 0 dbts_b1-q8-g1,dbts_a1-q8-g1-cut,usb_cine-q8-g8 A A2 'B@{"copyBuffer":"kept"}' 'C@{"copyBuffer":"kept","pack":"native"}' >> lab/viewer/rows/frame-copy-time.jsonl
