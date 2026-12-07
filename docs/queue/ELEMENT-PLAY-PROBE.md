state: done
started: 2026-12-07 16:36 UTC
heartbeat: 2026-12-07 16:51 UTC
by: K8JudmLe
outputs: claude/us-element e399057fc (from bbcc5f7c5; commits 35d31b6b1, 1d1951090, e399057fc): lab/element/play.html, phone_play.py, phone_play_test.py (in scripts/gate.sh), play_forms.mjs, phone.sh play|first|costs (+ -dry, dry); lab/devices/hwclip-worker.js (the cine may draw into a page's canvas) and hwclip.py (Sampler takes the page's name); docs/design/us-element.md §6 amended (dated 2026-12-07, before any phone row) and §4's two evidence cells; lab/element/README.md; docs/lines/codecs.md; rows in lab/element/rows/element-play-dry-2026-12-07/. No PR (the row names none).
## Result
1. **Built**: protocol B's cells P, F and M as one page and its host, each open a fresh browser, the device log read per open
   (protocol A's names and rule), CPU and PSS by lab/devices/hwclip.py's Sampler. `lab/element/phone.sh play|first|costs` on the
   phone, `play-dry|first-dry|costs-dry` or `dry` headless. Nothing in the product.
2. **Amendment** (us-element.md §6, dated before any phone row): the fixture's forms are ffmpeg's libaom at crf 8 G 8, not the
   ingest's coder (bytes not the product's); P times three loops from play() to the callback after the third wrap; F hands both arms
   the clip whole, each end the first rendering step once its frame can be shown; M's W draws into the page's visible canvas (cell C
   drew off screen), so both arms reach the screen.
3. **Mutants, page level, all caught** (*measured*, headless): P, E420 without frame 7's fragment read 4 dropped of 64 (not without
   drops); F, E delayed 100 ms moved E - W by 100.0 ms; M, the clip attached and never played read 0.0 s of the renderer's CPU
   against 1.5 s played. The reader: phone_play_test.py, 12 mutants of phone_play.py killed (reader-mutants.txt in the rows).
4. **Dry run** `phone.sh dry`, 2 min 13 s, green. Fixtures and limits: uscine_crc1 (one sound liver clip, 21 frames, 552 x 421),
   Q 8 G 8; headless Chromium 158, software decode, no-preference standing in for W's prefer-hardware, SwiftShader, one 4-core
   container; P 2 rounds, F 2, M 1 of 10 s. Not verdicts: the loop counters run on across loops (64-67 at the third wrap, three
   loops 1 987-1 998 ms against a 2 219 ms bound); F a tie inside one period (E 16.8 ms, W 16.5); M's PSS peak growth E 21 MiB, W 344.
   A first trial dropped 1 frame in 1 of 4 headless opens (rows not kept), so the dry claim reads the drop counter, not zero drops.
5. **Phone time** (*derived*, at an assumed 5-8 s a fresh Chrome start): P about 4 min, F about 6, M about 21; about 31 min.
6. **Gate**: `scripts/gate.sh --quick --no-browser` stopped at its prerequisites in this fresh container (the WASM client not built:
   "missing client/transport/wasm/pkg/transport_wasm_bg.wasm"); its lab steps run alone green: hwclip_test.py, phone_step_test.py,
   phone_play_test.py, comment_budget.sh.

**For the owner, in plain words.** The phone round needed three element-playback cells that had no tool: does the phone's video
element play the clip without dropping frames (P), who shows the first picture sooner, the video element or WebCodecs (F), and what
each costs the phone in CPU and memory over 90 seconds of looping (M). They now exist as one page and three commands, each of which
first runs a deliberately broken version (a missing frame, a 100 ms delay, a clip that never plays) and refuses to count the cell
unless the breakage shows. On the cloud machine everything ran and caught its breakage; nothing there says how the phone will
behave, because the cloud has no hardware decoder. One thing worth knowing ahead: on software frames, drawing WebCodecs' frames
into a canvas grew Chrome's memory by about 340 MB where the video element grew about 21 MB; cell C already saw this, and the
phone's hardware frames decide whether it holds there. About 31 minutes of the phone, once the review passes and the run card takes them.
## Resume
Done 2026-12-07 16:51 UTC. Nothing to resume. Next: ELEMENT-PLAY-PROBE-REVIEW (blind); SW-ARM-COSTS may start (its needs are met).
