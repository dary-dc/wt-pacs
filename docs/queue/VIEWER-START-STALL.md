state: done
started: 2026-12-25 03:24 UTC
heartbeat: 2026-12-25 06:34 UTC
by: La27Qq1Q
outputs: claude/app-shell-tauri-arm 1b848dfc9, draft PR 847 (protocol 5687b66b2, counted run 51718621527 at c1926eb45)

## Resume

2026-12-25 06:29 UTC: 06:29 run 51718621527 done, rows pushed: serial 6 of 45 stalled, own 0 of 60, plain 0 of 60; each stall's missing modules = server sockets holding unread GETs. Next: results in §Where the start stops, design.md line, line doc, result
2026-12-25 06:18 UTC: 06:18 run 51718621527: snapshot step running; waiting. Next: download viewer-tauri-android, commit rows, results
2026-12-25 05:47 UTC: 05:47 run 51718621527: stock step done (82 min), snapshot running; waiting. Next: download viewer-tauri-android, commit rows, results
2026-12-25 05:28 UTC: 05:28 run 51718621527 still running; waiting. Next: download viewer-tauri-android, commit rows, results
2026-12-25 04:58 UTC: 04:58 run 51718621527 still running (android visits); waiting. Next: download viewer-tauri-android, commit rows, results
2026-12-25 04:29 UTC: 04:29 run 51718621527 still on the stock WebView's rounds; waiting. Next: download viewer-tauri-android, commit rows, results
2026-12-25 04:26 UTC: 04:26 run 51718621527 still on the stock WebView's rounds; waiting (wait.sh polls the android job). Next: download viewer-tauri-android, commit rows, results
2026-12-25 03:58 UTC: 03:58 run 51718621527: builds and the plugin's test passed on the runner; the stock visits running. Next as before: wait, download viewer-tauri-android, commit rows, results
2026-12-25 03:40 UTC: 04:35 protocol 5687b66b2 (§Where the start stops), run code c1926eb45 pushed; counted run 51718621527 (android, 3 arms) running ~4h. Next: gh api runs/51718621527/jobs until done, download artifact viewer-tauri-android, commit rows to docs/native/evidence/viewer-in-tauri/start-51718621527-c1926eb45/, results in §Where the start stops, then gate, PR into claude/release-v0
2026-12-25 03:31 UTC: 03:55 claimed; re-read of run 51701275023's trace: every stalled visit lacks 1-2 of the page's own preloaded modules, never reaching the plugin (theory: tiny_http 0.12 TaskPool lost wakeup); testing it on the host, then the protocol on claude/app-shell-tauri-arm
2026-12-25 03:24 UTC: claimed. Next: the brief.

## Result

Done. The page's start does not stall on its own: Tauri's localhost plugin's server (tiny_http 0.12) does. Its pool leaves a connection unread when the WebView opens more at once than it has idle threads. Shown on the host (6 connections together: one never answered in 72 of 100 trials) and on the emulator.
Re-read of the pushed trace (derived): in every earlier stall, 1 or 2 of the page's own modules never reached the plugin. The decoders' files were head.js's preloads, so the brief's theory (the digest check, the WebAssembly start) does not hold.
Counted run 51718621527 at c1926eb45, protocol 5687b66b2, measured, behaviour only (one Android 16 emulator, stock 133 and snapshot 1779747, dbts_a1). 2.4.0's tiny_http loop: 6 of 45 stalled. In each stall, `pending` names the missing modules, the plugin never logged them, and the server end of each one's connection held a GET's 723-729 bytes unread. A thread per connection (the plugin's copy, lab): 0 of 60. The plain shell interleaved: 0 of 60.
Fix: the product needs none (the page is not the cause). The lab's plugin copy serves a thread per connection, about 40 lines that replace tiny_http. Its test fails on both tiny_http arms (mutated) and passed on the runner.
Not run: the plain shell's return page fixed to ?preset=on-demand (it asked ?fill=0, refused by this release, so its returns counted only as module graphs that finished) and interleave.sh's stall count fixed to include returns. Run 51739949789, which these fixes started, was cancelled at its start.
Gate: lab parts green (--quick --no-browser). The full gate needs the WASM client's build tools (wasm-pack, wasm32), which this container lacks; CI's gate on PR 847 was not read.
Owner: Tauri on Android works only if we own its page server (or the plugin gets fixed). With that, Android is level with the plain shell on behaviour, and the choice rests on the QUIC part's language (quic.md §5 item 1).
