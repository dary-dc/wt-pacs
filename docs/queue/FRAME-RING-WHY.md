state: started
started: 2026-12-03 17:46 UTC
heartbeat: 2026-12-03 17:50 UTC
by: wz3L7TVV
outputs: claude/frame-ring (docs/client/evidence/frame-slots.md)
## Resume
Read: frame-slots.md, frame-memory-ownership.md M5, FRAME-RING and its review. Building in this container: lab/av1/fetch_data.sh dbts_b1 dbts_a1
(done), ingest/tools.sh, cargo build --release -p series-server; then scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1.
Pushed: the rig and the patch (0417530d2), §7 predictions. Plan: a rig lab/viewer/frame-slots-why.mjs (frame-slots.mjs's loads, plus Chromium memory-infra dumps by allocator over CDP at the fill's end,
through the cine and after the collection), arms on claude/frame-ring: transfer and slots, each with candidates switched off in turn:
cache off (opts cache:null), WebCodecs off (refuseWebCodecs: dav1d, no per-frame copyTo buffer), a lab patch reusing the copyTo buffer.
Candidate (theory): av1-webcodecs.js readFrame's new ArrayBuffer(allocationSize) per decode, ~24 MiB at 2560x3328 I420P10, in both arms.
## Result
