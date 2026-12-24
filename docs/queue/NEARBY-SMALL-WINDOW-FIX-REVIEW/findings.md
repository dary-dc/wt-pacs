# NEARBY-SMALL-WINDOW-FIX-REVIEW: findings

Blind review (§Reviews) of `claude/nearby-small-window` at `a5f5c27ee` (draft PR 802 into `claude/release-v0`, whose tip
`8d8f81d40` is its ancestor, so the branch is the merged tree), 2026-12-24, by a session that wrote none of it. Node
v22.24.0 in one cloud container; the Chromium runs were not repeated (no WASM build here).

## Checked, held

* **The new test fails on `2ef69c294`.** `client/view/window.test.mjs` at `a5f5c27ee` with `2ef69c294`'s
  `downloader.js`: *a want held by a re-dial asks no acknowledged frame again* fails 3 of 3, W = 16, frame 16 on the wire
  twice (`…,24,32,33,34,16,25,…`), as the page says. At `a5f5c27ee` all 9 window tests pass, and so do the downloader,
  consumer, cache, every `client/view/` and `lab/viewer/` Node test.
* **Mutants redone** (each in its own work tree, the whole window file run):
  * the want served only at the next want (`return void serveWant()` after `await live()` removed): killed by *… is
    served once the session is back* (frames 40 and 42 never on the wire);
  * no wait on the session (`await live()` removed): killed by *a want held by a re-dial asks no acknowledged frame
    again* (the last step's frame never arrives);
  * the run ended at every want (`head === Math.min(...wanted)` return removed, the burst test's mutant): killed by
    *a pass over a series in groups puts each frame on the wire once* (38 frames for 50 steps), so the burst test's
    removal loses no kill.
* **The code read.** The want is set before the wait; `setWant`'s own `serveWant` now runs while the session is closed
  or `null`, where `issueFill` and the asks return on no session and a run it adds rides the re-dial's URL (`connect`'s
  `nextRun`); if it empties `wanted`, `resume` may stop, and `await live()` then dials. No simpler form found: the order
  is the whole change, one comment line with its pointer; comment budget ok.
* **Rerun pre-registered before its rows.** The protocol commit `7305958d1` was pushed 04:19:35 UTC (the branch's push
  activity); the first row is stamped 04:29:54; nothing but rows and docs changed after it. 40 rows, 4 runs in
  `order.py exact-slow-link`'s order (16, 4, 16, 4).
* **Rows recomputed** by an independent script: held = decoded part 18 of 18 each window, nothing coming, no failure, no
  error, link frames 60, 60 (W 4) and 48, 48 (W 16), cache reads 143, 146 and 173, 173, steps over 50 ms 19 of 198 and
  11 of 232, slowest 172 and 82 ms: every cell of `summary.py`'s table. The first-pass figures (17 of 113 painted over
  50 ms, 13 of 126 unpainted, slowest 168 ms; W 16 slowest 37 ms) and loopback's 0 of 126 and 18 ms hold.
* **Nothing outside the brief changed**: `downloader.js`, `window.test.mjs`, the evidence page, `order.py`,
  `serve.sh` (one more host, 8768), the rows, one design line and the line doc. Line docs all within 12 288 bytes.
* **CI's gate** on `a5f5c27ee`, pushed as `claude/release-nearby-small-window-fix-review` (§Merges): run 51512297573, every job green (parts, product, lab, native, deploy). The container's own gate stops at its WASM prerequisite (`gate.log` here).

## Minor (none blocks)

* m1. The rerun crosses the link on its first slow pass only; every later gesture, the fast keys included, reads the
  cache, so "far slower than the fast keys" was never put to the link. The page's scope says the link was reached on one
  pass; a run with the cache held off would reach it.
* m2. P6 ("many steps over 50 ms") had no threshold, so "refuted" is the page's reading of 17 of 113; the rows are quoted
  beside it, so nothing is hidden.
* m3. The rerun was pre-registered by the session that ran it (the brief asked that row to); the standing rule asks a
  session that will not run it. The protocol is §Protocol's, run as written, so nothing turned on it.

Ready to merge: claude/nearby-small-window, a5f5c27ee.
