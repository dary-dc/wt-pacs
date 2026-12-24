state: done
started: 2026-12-24 04:02 UTC
heartbeat: 2026-12-24 04:41 UTC
by: hZN6kYp8
outputs: claude/nearby-small-window a5f5c27ee, PR 802

## Resume

2026-12-24 04:34 UTC: All three parts pushed, a5f5c27ee. Next: gate --brief log into ledger, PR 802 body, ledger.py done.
2026-12-24 04:32 UTC: Rerun running (2 of 4 pushed). Next: summary.py on rows/2026-12-24-exact-slow-link.jsonl, results section, verdict corrected, line doc, PR 802 body, done.
2026-12-24 04:19 UTC: Rerun pre-registered 7305958d1 (serve.sh 8768, order.py exact-slow-link). Builds: cargo build --release -p series-server; PATH=scratch meson venv scripts/demo-series.sh target/nsw usb_cine. Next: NODE_PATH=$(npm root -g) run.mjs http://127.0.0.1:8768 64 1 HELD --client ts --label 'exact-only-slow-link run k' >> lab/viewer/small-window/rows/2026-12-24-exact-slow-link.jsonl per order.py exact-slow-link
2026-12-24 04:17 UTC: (1)+(2) done a3d2fcd91: fix (want set at once, serveWant after live) + two re-dial tests (fail on 2ef69c294 / kill M1 no-serve-after-dial), burst test removed. Next: page Read-in-the-code corrected; then (3) pre-register exact series over serve.sh 4 Mbit/s windows 4,16 ts x2, push, run.
2026-12-24 04:07 UTC: B1 reproduced: new test 'a want held by a re-dial asks no acknowledged frame again' (window.test.mjs, drop() lever) fails on 2ef69c294 (frame 16 twice). Trying fix: want set at once, serving after live(). Next: commit test+fix on claude/nearby-small-window, mutants, page, then (2) burst test, (3) rerun.
2026-12-24 04:02 UTC: claimed. Next: the brief.

## Result

B1 closed. Measured (Node harness, the real downloader): a want sent while the session re-dials was set after the dial, behind the acks sent after it, and asked again frames they let go (frame 16 twice at W = 16 on 2ef69c294; not with the dial unheld). Fixed in downloader.js's `command`: the want is set at once, only its serving waits on the session; nothing added but the order.
Tests (window.test.mjs, a `drop()` lever): "a want held by a re-dial asks no acknowledged frame again" fails on 2ef69c294; "... is served once the session is back" kills M1 (want set, never served after the dial). All 9 window tests and the downloader's pass.
(2) The burst test removed, its "fails on the old harness" corrected in place on the page (the review's 5 of 5 pass there).
(3) M1 closed: rerun pre-registered at 7305958d1 (serve.sh 8768, order.py exact-slow-link), 4 runs: the exact series over 4 Mbit/s at windows 4 and 16, held = decoded part 18 of 18 each, nothing coming, no failure, 60 / 48 link frames a run (once each). The link shows at W 4 on the first pass only (17 of 113 painted steps over 50 ms; 0 on loopback); P6 refuted as derived (156 ms a frame vs 150 ms a step: a 4 % lag a window absorbs).
Fixtures and limits: one 64-frame 512 x 512 cine, headless Chromium, one container; the re-dial in the Node harness only; no phone, no link several times slower than the steps.
Gate stops at prerequisites (WASM client unbuilt, nothing installed); Node tests by hand ok but ts/telemetry (bundles unbuilt); crafted.mjs fails the same 10 checks on the parent here.
Outputs: claude/nearby-small-window a5f5c27ee, draft PR 802 updated; NEARBY-SMALL-WINDOW-FIX-REVIEW next.
For the owner, in plain words: if the connection was being re-opened while you moved, pictures already received could be fetched again; that is fixed and tested. With full-quality pictures over a slow link, the viewer still kept the right pictures and fetched each once. Whether this was the fault you saw is not known.
