state: done
started: 2026-12-06 14:37 UTC
heartbeat: 2026-12-06 15:21 UTC
by: qjjqrgMz
outputs: claude/page-cell-level 94f3d529d (from main ab2cc0fb0): docs/client/evidence/non-cine-series.md section 11 (and section 4.4 corrected in place), docs/client/design.md's line, docs/lines/client.md; rows, summaries and commands in lab/av1/decode/resolution-level/raw/level1-2026-12-06/; lab/av1/decode/resolution-level/probes.mjs. No PR (the row names none); nothing merged. PAGE-CELL-LEVEL-REVIEW appended (4293abdde).
## Resume
Done. Nothing owed by this row; its review is PAGE-CELL-LEVEL-REVIEW.
## Result
* Fixture: ffdm_d's pinned files are gone (404); its source's version 2 serves the same four views, with changed pixels
  (frames digest 3bc89394..., pinned f81eb4ad...). As coded they match to 0.2 % (4.80 MB a frame against 4.81; level 2's prefix
  7.0-7.4 % against 7.0-7.5 %). Measured on version 2, labelled; data.json not re-pinned.
* L's bytes (measured): level 1's smallest exact prefix 26.2-26.6 % of the frame; predicted 25.8-29.0 %: not refuted.
* L's first picture (measured, one frame alone, 10 rounds interleaved, less the 40 ms round trip): x0.344 of W's at 5 Mbit/s
  (2.50 s against 7.20), x0.363 at 20, x0.418 at 50; predicted x0.26-0.29 at 5: refuted as stated. The exact frame no later (x0.98-1.00).
* Why (theory, not measured): the fill asks the prefix and the rest together and the server sends both, so the rest shares
  the link. The four-view fill gives the same first picture (so not other frames' prefixes), and the excess grows with the rate.
* Four views in one fill (measured): all four level pictures on screen at x0.27 / x0.28 / x0.31 of the whole fill's time.
* Probes (measured): WebCodecs says yes to AV1 level 6.0 Main 10 at 3328x4096 in software, no with prefer-hardware (no GPU);
  a 4097-row frame paints here (WebGL limit 8192). V's link arm not run (no level-6 encode or dav1d WASM build on this host).
* Fixtures and limits: one 70 um detector's four views (version 2), no 50 um frame; 4-core cloud host, no GPU, headless Chromium 158,
  software decode; fixed-rate relay links, no loss, no radio, CPU unthrottled (nothing about a phone); the client at 3d9e25c4e
  (the last with the layer preview), not today's main. Gate --quick --no-browser green on the branch (47 steps; skips listed by it).
* For the owner, in plain words: a 2D mammogram is one big picture, so the reader waits for all of its bytes. The picture's
  own file can be cut so its first quarter already decodes to an exact picture at a phone's screen size; we measured that
  quarter at 26.6 % of the bytes, as predicted. On test links that picture appeared 2.3 to 2.9 times sooner than the whole
  frame (2.5 s instead of 7.2 s at 5 Mbit/s), and the full exact frame came no later. It was less than the 3.5 times the
  bytes promise, likely because the rest of the file travels alongside the first quarter instead of after it. Nothing
  changes in the product: today's client no longer has this path, and whether to show an exact smaller picture first stays
  your question (exact-frame-layout item 5).
