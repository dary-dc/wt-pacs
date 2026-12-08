# US-ELEMENT-BUILD

state: done
started: 2026-12-08 21:46 UTC
heartbeat: 2026-12-08 23:16 UTC
by: uPWJZ6gp
outputs: claude/us-element-play 9015766b7 (from 56d5d12ec on claude/release-v0 4c07d34da), no PR, nothing merged. Product:
  client/decode/fmp4.js, client/view/element.js, client/view/element-page.js, view.js, view-worker.js, controller.js (holdView),
  viewer.js, index.html, screen.js; ingest --lossy with --grey8 420 (from claude/us-element) and the metadata's sequenceHeader;
  dev-server's media-src blob:; deploy/web-files.sh. Lab: lab/element/paths/ (series.sh, race.mjs, read.mjs, rules.mjs, README.md,
  rows/dry-2026-12-08.jsonl and -read.tsv). Docs: docs/design/us-element-play.md section 2.3 corrected, section 6 Built; glossary;
  docs/lines/codecs.md.

## Resume
Done. Next: US-ELEMENT-BUILD-REVIEW. A fresh container needs, before the gate: ingest/tools.sh; client/transport/wasm/build.sh
(rustup target add wasm32-unknown-unknown; cargo install wasm-pack); client/decode/wasm/fetch_openjph.sh; for the dry run,
OUT=lab/av1/data lab/av1/fetch_data.sh SETS, lab/element/paths/series.sh OUT, then race.mjs (about 35 min headless).

## Result
**Built** behind `?play=element`, off by default: a qualifying series (optimal-quality AV1, 8-bit 4:2:0 by its `sequenceHeader`, MSE
in a worker) plays through the video element from fMP4 the view worker writes (whole groups, decode order, a full-range `colr` box);
paused, the canvas is up holding the paused video's luma (copyTo) as the slice's view frame, or its exact frame by the controller's
own rules; playing, the canvas is down and the label reads *AV1 video · not checked*. Design review D1 (a rendering step before the
canvas rises), D2 (no new GL format: the luma copy), D3 (`--grey8 420` with `--lossy`), D4 (switch off: no element module fetched,
claimed in the gate) all carried; protocol review M1 to M3 in the reader. Deviations, each in §6: the canvas up whenever paused
(E2's hide on the callback dropped) and down at any `play` event (E4's callback dropped: once in four gate runs the covered video
presented nothing while playing, measured headless); the lossless button only while paused.
**Two bugs found by the dry run and the gate, fixed**: the frame map at the fragments' whole-tick rate, read to 0.1 ms (a 10-a-second
clip named each frame's predecessor); the canvas never lowered while a covered video presented nothing.
**Checks**: fmp4.test.mjs (9 mutants killed), read.test.mjs (11), rules.mjs in the gate (10 killed, 1 survives: the guard that waits
for the page's own seek's callback). Gate `--quick` green on 9015766b7 (61 steps); skipped: the decoders' rebuild and the absence
checks (no docker daemon), the dependency audit, Mesa/Xvfb native checks, the stacks end to end, the cross-codec arm and Firefox, nginx.
**Dry run** (headless Chromium, 4-core cloud host, software decode, SwiftShader, P 16.7 ms, one round, each arm twice, five fixtures,
`usb_cine_long` lossy-sourced; at e1e942ca0, the play's canvas change after it reads no measure): first picture E 91-187 ms, ours
143-265 ms; on time loops 2-3 ours 95-100 %, E 83-100 % (M1's bound) on the short clips, 100 % on the long; steps ours one P median,
E 16-50 ms. A function check of the harness: nothing about a phone. Owed before the phone: the protocol's mutants, measures 4-5, cell T.

For the owner, in plain words: the browser's own video player can now play an ultrasound clip inside the product when you add
`?play=element` to the link; without it nothing changes. While the clip plays, the player draws it and the label says the picture is
not checked; the moment it stops, our canvas covers it with the same frame, and pressing *Lossless* works exactly as today. A test
run on a cloud computer showed the measuring tool works on both paths; it says nothing yet about your phone, which is the next step.
Nothing needs a decision from you now.
