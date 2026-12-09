# US-ELEMENT-PHONE-CELL

state: done
started: 2026-12-09 02:36 UTC
heartbeat: 2026-12-09 03:01 UTC
by: 8UvHidKa
outputs: claude/us-element-play f1d83caad (38727f37d, 3d760bcd8, 2f1cc4d0d, f0cdbc599, 5d37739a2, f1d83caad): lab/element/paths/race.mjs, read.mjs, read.test.mjs, local-chrome.sh, README.md §The phone, rows/phone-dry-2026-12-09/ (rows, read.txt, stub-adb, mkseries.mjs, the gate log); docs/design/us-element-play.md §6 (one paragraph); docs/lines/codecs.md. No PR, nothing merged, nothing on the card.
## Resume
2026-12-09 02:36 UTC: claimed. Next: read docs/design/us-element-play.md and its protocol on claude/us-element-play, PHONE-NEXT-VALUE's ranking, the run card; then build the page arm, the scorer with a planted fault, the headless dry run, the card's commands (not on the card until reviewed).
2026-12-09 02:38 UTC: read. Plan: protocol C's cells P2 (measures 1, 2) and S2 (measure 3) on the phone through race.mjs on claude/us-element-play, the phone's Chrome over DevTools (adb forward tcp:9222, as cells 7-12 of the card), a fresh Chrome a run (force-stop), WebTransport dialled at the laptop's Wi-Fi address (demo-pair.sh DIAL), the page over adb reverse; the device log named per run, the battery's temperature per run. The planted fault: protocol C's P2 mutants (a 40 ms wait in every fourth paint of ours; E without frame 7's fragment), served through the harness's request routing, never in the product. Dry run: headless and over DevTools against a local Chromium on port 9222, the synthetic ramp of US-ELEMENT-BUILD-REVIEW's mkseries.mjs. Measure 4 (CPU, PSS), 5 (energy) and cell T (screenrecord) named as left out.
2026-12-09 02:40 UTC: 38727f37d on claude/us-element-play: race.mjs's DevTools mode (CDP, RESTART, --phone: the device log and temperature a run, a hidden page recorded), the plants slow and drop7 routed in place of clock.js and element.js, read.mjs --planted (exit 1 unless caught) and the decoder column; read.test.mjs 15 claims added, 8 mutants of the scorer killed. Next: the headless dry run on mkseries.mjs's ramp (docs/queue/US-ELEMENT-BUILD-REVIEW/mkseries.mjs, ROOT edited), clean then each plant, launched and over DevTools against a local Chromium on 9222 (RESTART relaunching it).
2026-12-09 02:50 UTC: dry run done and pushed (3d760bcd8): launched, over DevTools to a local Chromium (a new and a kept profile), and --phone with a stub adb; each plant caught on every row, the clean rows missed as either plant. Gate --quick running. Next: docs/design/us-element-play.md §6 one paragraph, docs/lines/codecs.md, then the result.
2026-12-09 03:01 UTC: done. Gate --quick green on 2f1cc4d0d; after it only docs, the rows and read.mjs's one-line arm check (read.test.mjs, comment budget, links re-run green). Another session pushed arm D (?play=element-seek) to the same branch meanwhile; one doc conflict resolved (§6's paragraph before its §7), its race.mjs and read.mjs kept. Nothing left to resume.

## Result

1. **The page arm on the phone** (`lab/element/paths/race.mjs`, *built*): `CDP=http://127.0.0.1:9222` drives the phone's Chrome through
   DevTools as the card's cells 7-12 do; each run a fresh Chrome (`RESTART`, default `am force-stop` then start); each fixture a new
   tab with the origin's storage and the HTTP cache cleared; the series dialled over the Wi-Fi (`DIAL`, `scripts/demo-pair.sh`), the
   page over `adb reverse`. `--phone` streams the device log a run and records the battery's °C a fixture; the reader names each
   row's AV1 decoder from the log (hardware only if no software name in its span) and voids a row whose page was ever hidden.
2. **The scorer with planted faults** (*built*): protocol C's two P2 mutants served by request routing in place of the product's
   module, never in the product: `--plant slow` (40 ms before every fourth paint of ours, `clock.js`) must cost our loops 2-3 at least
   15 points of frames on time against the cell's clean rows of the same arm and set; `--plant drop7` (the element without frame 7's
   fragment) must show frame 7 in no loop. `read.mjs --planted` exits 1 unless every row reads its fault; a plant never served voids
   the row. `read.test.mjs`: 16 claims added; 9 mutants of the scorer and decoder naming, each killed (three survived at first and
   the tests were strengthened).
3. **Dry run** (*measured*, function checks only): headless Chromium 1243 (SwiftShader, software decoders) on this 4-core cloud
   container, US-ELEMENT-BUILD-REVIEW's synthetic ramp (160 x 120, 24 frames at 10 a second, Q 8 G 8 4:2:0), arms E and O-sw8, one
   round a variant, in three modes: launched; over DevTools to a local Chromium restarted a run (a new and a kept profile, the kept
   one the phone's case: a clean run after a planted one read clean); `--phone` with `adb` stubbed. Slow: our loops 2-3 73.9 % on
   time against 97.8-100 % clean, caught on 6 of 6 rows; drop7: frame 7 in 0 of 3 loops, caught on 4 of 4; clean rows read as
   either plant: missed on every row. Rows and reading: `lab/element/paths/rows/phone-dry-2026-12-09/`. The host never saturated
   (every move seen, every loop logged). Nothing here is a phone number.
4. **The commands and the time for the card**: `lab/element/paths/README.md` §The phone (the plants first, then P2 and S2, 3 rounds,
   24 runs, `HW=prefer-hardware`). Phone time **about 1 h 50 min of cells, 2 h 10 min with two rests** (*derived* from the build's
   headless dry run, about 4.4 min a run of five fixtures, and four one-fixture plant runs; the phone's own pace is not measured).
   Not on the card until this row's review.
5. **Left out, named**: S2's mutant (our window at 2 frames: the run waits for the clip held, which it never would be); cell T (the
   screen's record); measures 4 (CPU, PSS) and 5 (energy), which the device kit reads; the `--phone` path against a real `adb`
   and Chrome (no device here); S2's reader split of E's first visits from revisits (US-ELEMENT-BUILD-REVIEW F2) is not done here.
6. *Fixtures and limits*: one synthetic clip, one cloud container, headless Chromium, loopback; no phone, no real link, no real
   ultrasound clip run (the data fetch was not needed for a function check).

**For the owner, in plain words.** The race between the browser's own video player and our player can now run on your phone: the
laptop drives the phone's Chrome over the USB cable, restarts it before every run, and the clips come over the Wi-Fi as in the
other cells. Before its numbers count, the run must catch two faults we plant on purpose (our player made slow on every fourth
frame, and one frame removed from the video player's clip); on a cloud test computer it caught both every time and raised no false
alarm on clean runs. The sitting would take about two hours with rests. It is not on the run card yet: a review reads it first.
Nothing needs a decision from you.
