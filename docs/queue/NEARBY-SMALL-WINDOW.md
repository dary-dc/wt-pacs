state: done
started: 2026-12-24 02:07 UTC
heartbeat: 2026-12-24 03:25 UTC
by: vaXfnSyC
outputs: claude/nearby-small-window, 2ef69c294, PR 802

## Resume

2026-12-24 03:13 UTC: result pushed 0411a8ba9; gate running: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/NEARBY-SMALL-WINDOW/gate.log; next: draft PR into claude/release-v0, ledger done
2026-12-24 03:12 UTC: 40 counted runs done, all on prediction (d952269dc); next: results, design.md line, line doc, gate, draft PR
2026-12-24 02:55 UTC: counted runs going, rows pushed 16379a960; next: results into the evidence page
2026-12-24 02:43 UTC: counted runs going (bgjsjkeva; rows to lab/viewer/small-window/rows/2026-12-24.jsonl, pushed as they land); window.test messages ordered as between workers + burst test, mutated twice (a8531222d); next: results into the evidence page, the loop wait, design.md line
2026-12-24 02:32 UTC: protocol pushed 7539788a2; counted runs running: lab/viewer/small-window/serve.sh target/nsw usb_cine-q8-g8, then order.py | each line: run.mjs http://127.0.0.1:PORT N G HELD --client C --label L [--lossless] >> lab/viewer/small-window/rows/2026-12-24.jsonl
2026-12-24 02:22 UTC: step 3 harness: with browser-ordered messages no re-ask found; fast-scroll re-ask was the test harness's synchronous acks; the cine loop waits at frame 0 each loop (not designed, ask-model 12.7). usb_cine built in target/nsw (dbts_b1's 1.4 GB fetch cut by the proxy); next: step 2 in Chromium via demo-pair + ?held=
2026-12-24 02:13 UTC: step 1 pushed; step 3 in progress: a node harness (client/view/_explore.mjs, not committed) finds a fast scroll at a two-group window re-asks a group from its keyframe (32..38 twice) and the cine loop waits at frame 0; series build running (meson from a scratch venv)
2026-12-24 02:09 UTC: step 1 done (d132fb455, ?held=N); next: step 3 code reading with node tests while target/nsw series build (cargo build --release; scripts/demo-series.sh target/nsw usb_cine dbts_b1), then step 2 in Chromium
2026-12-24 02:07 UTC: claimed. Next: the brief.

## Result

No fault of *nearby* under a small window. Draft PR 802 into `claude/release-v0` (`claude/nearby-small-window` 2ef69c294); protocol pushed at 7539788a2 before the first counted run; result in `docs/client/evidence/nearby-small-window.md`.
Measured, 40 runs: 20 arms (G 8 view and G 1 exact-only series; windows 4, 8, 16, 32; WebTransport and WebSocket on loopback, WebTransport over 4 Mbit/s), each twice, seeded order. After every gesture the frames held were the want's decoded part (432 of 432), nothing stayed coming, each frame crossed the link once a run (1.00x the frames needed), lossless kept 48 of 48, nothing skipped over the cine loop.
Fixture and limits: one 64-frame 512x512 cine (usb_cine) in headless Chromium on one container; dbts_b1's 1.4 GB fetch was cut by the proxy, so no tomosynthesis volume; no phone, no level series, no link slower than the decode.
Built: `?held=N`, a lab address option for the window in frames (refused where lab/ is not served, held by crafted.mjs, mutated). Fixed: window.test.mjs called the downloader in place, so an ack could overtake an earlier want and a burst re-asked a group from its keyframe, which a browser cannot do; its messages are now tasks, and a new burst test fails on the old harness and on a mutant downloader.
As designed but may look wrong: at G 8 the window is at least two whole groups (16 frames even at ?held=4), and at a group's first frame nothing behind is kept (15 ahead, 0 behind), so the first step back waits; a cine loop's frame 0 is read at the wrap, hidden by the cache.
Gate: stopped at prerequisites (no WASM client build tools here; nothing installed) and CI's gate does not run on PRs into claude/release-v0; the touched tests, crafted.mjs, comment budget and line-doc sizes run by hand, ok (gate.log).
In plain words: we shrank the viewer's memory on purpose and moved through the series every way the row named; it kept the right pictures, fetched each once, and reread from the device anything it let go. We could not reproduce the fault you saw.
Owner: which series, device and movement showed "nearby not working correctly"? With that, the next run can aim at it (a phone can use ?held=N on a host that serves lab/).
