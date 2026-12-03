state: started
started: 2026-12-03 17:46 UTC
heartbeat: 2026-12-03 18:33 UTC
by: wz3L7TVV
outputs: claude/frame-ring (docs/client/evidence/frame-slots.md)
## Resume
Pushed on claude/frame-ring: the rig lab/viewer/frame-slots-why.mjs (09cfa69ae and on), the copy-buffer patch, frame-slots.md §7's candidates and
predictions (b59d6d639). Fixtures /tmp/series (scripts/demo-series.sh /tmp/series dbts_b1, after ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1,
cargo build --release -p series-server, pip install meson). Done: the 36 rows (4 rounds x 9 arms) pushed; python3 lab/viewer/frame-slots-why-summary.py lab/viewer/rows/frame-slots-why.jsonl. Done: (3) 48 fill rows (frame-slots-why-fill.jsonl): slots 1.28 x transfer, every round; decodes logged (frame-slots-why-log.patch, ../ring-log): zero slot waits, the place into the slot 520-660 ms on each decoder's 3rd and 5th decode, slots only; V8 traces show place recompiled more under slots. Next: §7 results, phone cell, plain words, line doc, Result.
## Result
