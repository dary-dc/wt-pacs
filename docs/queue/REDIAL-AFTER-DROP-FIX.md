state: done
started: 2026-12-23 07:46 UTC
heartbeat: 2026-12-23 08:20 UTC
by: GjVtqLDc
outputs: claude/redial-after-drop-fix cae9bbf35, draft PR 725

## Resume

2026-12-23 08:08 UTC: 08:08: counted run 51282772359 at cb9df960c in progress. gate.sh cannot run here (no wasm-pack: client/transport/wasm/pkg missing); the four client node tests pass. Next: fetch the artifact into lab/redial-after-drop/rows/counted-fix/, summary.py + netlog.py, §4 results/verdict.
2026-12-23 08:06 UTC: 09:00: fix + test (mutated 3 ways) + §4 pre-registration pushed at 92a670547; rig arms at cb9df960c; counted run 51282772359 queued behind setup run 51282136975 (ec39a0f00, not counted). Next: gate --quick on the branch; on the run's end fetch its artifact into lab/redial-after-drop/rows/counted-fix/, netlog.py + summary.py, §4 results/verdict, line doc, design.md line, PR into claude/viewer-across-drops.
2026-12-23 08:02 UTC: 08:40: setup trace committed (rows/setup-trace/dials.txt): Chrome holds a dial made while the path is gone for its own 4 s handshake timeout, sending nothing after the restore, then the downloader sleeps redialMs. Next: §4 of redial-after-a-drop.md (trace, chosen fix, counted protocol) pushed before the counted run; fix in resume() with test+mutation; rig arms.
2026-12-23 07:49 UTC: 08:05: a20adafe1 pushed (net-log rig, workflow redial-after-drop-fix.yml); setup run 51279694064 (Chrome, 2 rounds a cell, seed 1224) running. Next: read each dial with lab/redial-after-drop/netlog.py RUN ORDER over its artifact (gh api .../actions/runs/51279694064/artifacts), commit rows as rows/setup-trace/, choose the option.
2026-12-23 07:48 UTC: 07:58: branch claude/redial-after-drop-fix from claude/viewer-across-drops e8a4fba8e. Next: the rig gets Chrome's net-log per round (the client's trace of each dial) and its own workflow; one setup run, Chrome, 2 rounds a cell; then choose the option from the trace.
2026-12-23 07:46 UTC: claimed. Next: the brief.

## Result

Done. Chrome's own net-log of each dial (two setup runs) shows the cause: a dial made while the address is gone resends at +0, +0.4, +1.1, +2.4 s and Chrome ends it itself at ~4.1 s ("Timeout:4s"), so a dial crossing the restore never sees the path return; the downloader then slept a further `redialMs` (1 s). Fix in `resume()`: tries start `redialMs` apart (a dial held past it is followed at once), and `tries` 5 → 6 to cover as long a loss (every fix round on a 20 s loss was served by its 6th re-dial). New test mutated three ways; two budget tests follow the default.
Counted (run 51282772359, pre-registered at 92a670547; one macos-26 runner, Chrome 159, loopback alias removed, fix and current pages interleaved, 3 rounds a cell): 3 s loss R+1.04–1.14 s with the fix vs R+1.96–2.15 s, 3 of 3, within 1.5 s; 20 s loss 0.94–1.18 vs 0.58–1.00 (not separated); control unchanged; nothing shown failed. Options (1) re-ask order (0.01–0.02 s here) and (2) overlapping dials (the browser's handshake throttle) not taken, reasons in §4. The `error 46` handshake was not seen again (0 of 10). Safari not read (waits on SAFARI-STEPPING-STALL).
What stays: the crossing dial's own 4 s timer, 0 to ~4.2 s by the loss's length (derived); REDIAL-CROSSING-DIAL appended to measure it.
gate.sh not run here (no wasm-pack: client/transport/wasm/pkg missing); the four client node tests and the comment budget pass; the gate on the merged tree is the review's.
Outputs: claude/redial-after-drop-fix cae9bbf35, draft PR 725 into claude/viewer-across-drops; docs/transport/evidence/redial-after-a-drop.md §4.
For the owner: after a 3 s network cut Chrome now brings the reader's picture back in about 1.1 s instead of 2.1 s, because the viewer no longer waits an extra second after Chrome gives up on the attempt it made while the network was gone. A cut that ends just after a new attempt started can still cost up to about 4 s, which is Chrome's own timer; the next row measures how often.
