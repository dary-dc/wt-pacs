state: started
started: 2026-12-03 17:46 UTC
heartbeat: 2026-12-03 18:10 UTC
by: wz3L7TVV
outputs: claude/frame-ring (docs/client/evidence/frame-slots.md)
## Resume
Pushed on claude/frame-ring: the rig lab/viewer/frame-slots-why.mjs (09cfa69ae and on), the copy-buffer patch, frame-slots.md §7's candidates and
predictions (b59d6d639). Fixtures /tmp/series (scripts/demo-series.sh /tmp/series dbts_b1, after ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1,
cargo build --release -p series-server, pip install meson). Running (17:59): 4 rounds x 9 arms, 30 s cine, rows into
lab/viewer/rows/frame-slots-why.jsonl: transfer, slots, each with the copy buffer reused (worktree ../ring-staging = HEAD + the patch),
on dav1d (refuseWebCodecs), slots without the cache, and transfer/slots on dbts_b1's exact HTJ2K series. Next: summary script, then (3) the fill
alone, 10 rounds transfer/slots/slots', then §7's results and §8 plain words.
## Result
