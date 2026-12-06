state: started
started: 2026-12-06 17:26 UTC
heartbeat: 2026-12-06 17:35 UTC
by: o6cHuH8Z
outputs: claude/fault-bench (from main ab2cc0fb0; lab/faultbench repaired and extended, rows, a dated section of docs/adr/exactness-in-production.md §8); not merged, no PR yet
## Resume
Protocol: integrity-model.md §8 (main), order and VOID: claude/page-runs:docs/reviews/page-runs.md §6.4. Found before any counted row: the bench on main delivers nothing (every decoder crashes: decoder.js now imports ./frame-buffer.js, which lab/faultbench/decode/ does not link; rows /tmp only, re-run kept), and fault.js reads (bytes, unit, preview, avoid) and r.sab while today's modules take (bytes, unit, avoid, out) and return pixels, so `sample` would flip nothing. Repaired on claude/fault-bench (symlink, fault.js), faults added: flip-coded, hang-damaged, throw; an arm `coded` (coded bytes hashed before each decode, a design not built). Chromium 158 only (no Firefox in the container).
Done: lab code pushed (claude/fault-bench b80a42fb7); base round 0 reproduces the 10-11 table on today's decoder (rows in /tmp until the write-up). Running: --viewer 2 rounds, then cells 1-2 (2 rounds, arms today,coded), then base round 1. Plan: base 5 faults x 3 paths; cells 1, 2 on the bench; cells 3, 6, 12 in the product viewer with the bench's decoder worker (?opts={"decoderWorker":...}); cells 4, 5, 7 have no lab seam (product code), 8 and 10 not built, 11 not the cloud's, 9 a SwiftShader microbench if time.
Commands: cargo build --release -p series-server -p pack-series; pip install xxhash; CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome python3 lab/faultbench/run.py --paths htj2k,dav1d,webcodecs --faults ... --arms today,coded --out rows.jsonl
## Result
