state: done
started: 2026-12-25 06:37 UTC
heartbeat: 2026-12-25 06:50 UTC
by: rBNgvbL4
outputs: review of claude/app-shell-tauri-arm 1b848dfc9 (PR 847): ready to merge, not merged; docs/queue/VIEWER-START-STALL-REVIEW/findings.md

## Plan

Blind review of VIEWER-START-STALL (`claude/app-shell-tauri-arm` 1b848dfc9, PR 847; I wrote none of it).
1. Protocol 5687b66b2 pushed before counted run 51718621527 (run's head_sha c1926eb45, created after the protocol's push).
2. The step named from the trace: recount stalls per arm from android-rows.jsonl; for each stall check `pending` and the socket rows against trace.txt (the plugin never logged them, GET bytes unread).
3. Host repro (pool-host rows.txt, repro.rs): rerun it here if cargo is offline-capable; else say not rerun.
4. The fix: only lab code changed (no `client/`, `server/` diff vs release-v0 beyond the branch's prior work); the thread-per-connection plugin read for correctness; its test rerun and mutated (tiny_http restored -> fails) where cargo builds here.
5. The plain shell at the same visits (60 each, interleaved round by round), its return page fault weighed.
6. No emulator time quoted as a phone's; claims within fixtures; simpler form looked for.
End: "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-25 06:45 UTC: 07:05 checks so far: protocol 5687b66b2 before run 51718621527 (c1926eb45); rows identical to the artifact; 6 of 45 / 0 of 60 / 0 of 60 recomputed; 9 pending files, each an unread 723-729 B GET on the server end; tiny_http pool source quoted verbatim; host repro rerun (67 of 100); plugin test rerun stubbed and both tiny_http mutants fail; response Connection header ruled out as a simpler fix (tiny_http drops it). Next: gate on a scratch merge onto release-v0 (bf7b39065), then findings and result
2026-12-25 06:37 UTC: claimed. Next: the brief.

## Result

Done. No blocker. Ready to merge: claude/app-shell-tauri-arm, 1b848dfc9 (PR 847). Not merged, as the brief says.
Protocol 5687b66b2 is the parent of the counted run's head c1926eb45 (run 51718621527), and c1926eb45 does not change it. The committed rows are byte-identical to the run's artifact.
Recomputed from the rows (derived): serial 6 of 45 stalled, own 0 of 60, plain shell 0 of 60, interleaved at the same rounds.
The step is named from the trace, not assumed: in each stall the pending files are the ones the plugin never logged. Each one's connection holds 723 to 729 unread bytes on the server's end.
Host repro rerun here (measured, behaviour only, 4-core cloud container): 67 of 100 with 6 connections together, 0 of 30 with 4.
The plugin's test was rerun with the Tauri parts left out: it passes, and both tiny_http mutants fail. The runner's run of it passed.
The change is lab-only, as argued. The simpler fix, a Connection: close header through on_request, is ruled out: tiny_http 0.12 drops that header.
No emulator time is quoted as a phone's.
Gate on a scratch merge onto release-v0: the lab and native parts pass (--quick --no-browser). The product part stops at the WASM client's prerequisites, which this container lacks, and the branch changes no product file. Line docs are within size. CI did not run on 1b848dfc9.
Minors m1 (no read timeout and any method answered as a GET in the 40-line server) and m2 (the test does not need concurrency) are in docs/queue/VIEWER-START-STALL-REVIEW/findings.md.
Not done: docs/lines/native.md was not updated. Doing so would push to the reviewed branch and move it off 1b848dfc9; its "review owed" goes when it is merged.
Owner: the Android stall is Tauri's built-in page server, not our page. Shipping Tauri on Android means owning a small server (adding m1's two checks) or getting the plugin fixed.
