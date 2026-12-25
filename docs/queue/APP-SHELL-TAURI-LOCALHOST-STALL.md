state: done
started: 2026-12-25 01:18 UTC
heartbeat: 2026-12-25 03:02 UTC
by: eW3PtHvc
outputs: claude/app-shell-tauri-arm 2dce165c0, draft PR 847

## Resume

2026-12-25 03:00 UTC: rows pushed a731b6d56; refuted: threaded arm stalled (stock r3 first; snapshot r2 return), served==written in every stalled visit, page stops after the decoders' files before view-worker.js; next: page results section, line doc, design.md line, append page-stall row + review
2026-12-25 02:44 UTC: run 51701275023: stock step done 02:24, snapshot step running; next: rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/
2026-12-25 02:24 UTC: counted run 51701275023: stock step running since 01:34 (02:30 now), longer than predicted; next: rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/
2026-12-25 02:04 UTC: counted run 51701275023 still in stock visits (02:05); next: rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/
2026-12-25 01:54 UTC: counted run 51701275023 still in stock visits; local gate stops at check_links on 3 links that fail the same on claude/release-v0 2b7610d05 (pre-existing); next: rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/
2026-12-25 01:44 UTC: counted run 51701275023 in its stock visits; gate running locally at 231dfd91b; next: rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/, verdict.py, served/written pairing
2026-12-25 01:34 UTC: gate green at 231dfd91b (log in ledger docs/queue/APP-SHELL-TAURI-LOCALHOST-STALL/gate.log, to push); counted run 51701275023 still running; next as before
2026-12-25 01:24 UTC: code pushed 231dfd91b; counted run 51701275023 (Android, [android]) running; next: wait it (gh api runs/51701275023), fetch artifact viewer-tauri-android, rows into docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/, verdict.py, pair served/written from logcat
2026-12-25 01:21 UTC: protocol pushed c01eedbe9 (viewer-in-tauri.md §The plugin answering each request on its own thread); next: lab/viewer-tauri/localhost-plugin (patched 2.4.0), drive.rs switch, workflow 12 rounds stock, commit with [android]
2026-12-25 01:18 UTC: claimed. Next: the brief.

## Result

Refuted: the localhost plugin answering each request on its own thread still stalls, and the plugin's writes are not the cause. Protocol pushed at c01eedbe9 before the run; counted run 51701275023 at 231dfd91b (Android only: the same x86_64 Android 16 emulator, stock WebView 133 and Chromium snapshot 1779747; behaviour only, nothing on a phone). Rows and the trace: docs/native/evidence/viewer-in-tauri/stall-51701275023-231dfd91b/ (a731b6d56); page at 2dce165c0.
Measured: threaded plugin, 2 stalls in 16 visits (stock stopped at 7 by run.sh's rule after round 3's first visit never loaded; snapshot 1 in 9). The serial mutant (2.4.0's loop restored, interleaved): 6 in 45 (stock 3 in 36, snapshot 3 in 9). So the mutant did stall, at about the same rate (near 1 in 8 for both).
The served/written trace names no stalled write: in all 8 stalled visits every response served was written, and the page's own resource list shows each one ended. The page stops asking right after the decoders' files (htj2k.js, xxh3.js, wasm-glue.js, openjph.js and .wasm, xxh3.wasm) and never asks view-worker.js. Theory, not shown: the digest check or the decoder's WebAssembly start does not finish.
The fix does not belong upstream. Across three runs: 10 of 97 localhost visits never loaded, on both WebViews; the plain shell had 0 of its 9 per WebView, too few visits to clear it. Android's line of "Which shell leads" is now open.
Appended: VIEWER-START-STALL (find the step the page's start waits on and fix it, with the plain shell counted at the same visits) and its review.
Gate: the local scripts/gate.sh stops at check_links on 3 links (docs/av1/queue.md, docs/cloud-queue.md), which fail the same way on claude/release-v0 2b7610d05. The steps after it did not run, and CI's gate did not run. The comment budget passes, and the line doc is 12273 bytes.
For the owner: we thought Tauri's small web server was freezing because it answers one request at a time. A version that answers them in parallel freezes just as often, and a record of every answer shows the server sent everything it was asked for. Our page stops asking, right after it downloads the image decoders. So the fault most likely lies in our page's start-up on Android, not in Tauri, and the next row finds it and fixes it.
