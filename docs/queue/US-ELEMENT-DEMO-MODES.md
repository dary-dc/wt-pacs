# US-ELEMENT-DEMO-MODES

state: done
started: 2026-12-09 02:40 UTC
heartbeat: 2026-12-09 03:27 UTC
by: 3Cnoo46p
outputs: claude/us-element-play 835ca8337 (from 9538069d3: 8de9bbb4a the arm, 3a… rules.mjs claims, eb62e12cf harness arm D, 60dbe12c3 run notes, design §7 and glossary, f4c0dee3d the dry run rows lab/element/paths/rows/demo-2026-12-09.jsonl and -read.tsv, 835ca8337 the codecs line); no PR, nothing merged
## Resume
Claimed. Next: read the brief, docs/lines for the line, claude/us-element-play and us-element.md option D.
2026-12-09 02:42 UTC: the third arm `?play=element-seek` on claude/us-element-play 8de9bbb4a (ElementPlayer `seeks`: our rAF clock seeks the paused video a frame a period, the canvas down but on a slice shown exact; steps, scroll, jumps as `?play=element`'s paused seeks). Next: ingest/tools.sh and cargo build (running), then a seek-arm block in lab/element/paths/rules.mjs, mutants, a three-arm dry run, the run notes, the design page §7, the line doc.
2026-12-09 02:55 UTC: rules.mjs's seek-arm claims at 3a… (every claim holds; mutants M1-M4 killed, M5 "the clock seeks over a seek in flight" survives headless); race.mjs arm D (`--arms` only, the protocol's default unchanged), eb62e12cf. Running: the three-arm dry run `node lab/element/paths/race.mjs /tmp/…/series lab/element/paths/rows/demo-2026-12-09.jsonl --rounds 1 --arms O-sw8,E,D` (series from `lab/element/paths/series.sh`, fixtures fetched by lab/av1/fetch_data.sh). If stalled: rerun that command (about 15 min), then `node lab/element/paths/read.mjs` on it, then the run notes (lab/element/paths/README.md §The demo), the design page §7, docs/lines/codecs.md.
2026-12-09 02:56 UTC: run notes (README §The demo: laptop, phone; the lab host not yet, why), design §7, glossary at 2832a37b5. Dry run still running (O-sw8 3 of 5 sets so far). Next: read.mjs on the rows, commit rows and read, the gate --quick, the line doc, done.
2026-12-09 02:58 UTC: dry run at run 2 of 6 (O-sw8 done on all five sets).
2026-12-09 03:15 UTC: dry run done and pushed (f4c0dee3d: 30 rows, read). The container restarted during the gate; the gate --quick rerunning. Next: the line doc, done.
2026-12-09 03:27 UTC: scripts/gate.sh --quick green on 835ca8337 (690 s; skipped: the decoders' rebuild and absence checks by --quick, the dependency audit, the native painter and window checks, the stacks end to end, the cross-codec arm and Firefox, the nginx check). Done.

## Result

* **The third arm**: `?play=element-seek` (client/view/element-page.js `seeks`, viewer.js), off by default, beside `?play=element`. The video
  never plays: `View.play` starts a clock on the page's rendering steps that seeks the paused video to each due frame (a frame due while a
  seek is in flight is not shown); the canvas leaves, the label claims nothing. A slice shown exact is never sought (E1): the clock draws it
  on the canvas. A pause, a step or the lossless press stops the clock and settles the slice as a pause. Paused it is `?play=element`.
  The arm leads the status line (`play element by seeks` / `play element`; the incumbent shows none, its routes read `webcodecs`).
* **Checked** (headless Chromium, software, `rules.mjs`'s synthetic 160 × 120 ramp, 24 frames, Q 8 G 8, in the gate): every claim holds,
  incumbent and `?play=element` claims unchanged. Mutants: four killed (video played, exact slice sought, canvas left up, play button not
  told); one survives (a seek issued over one in flight: headless seeks land within a period).
* **How to run** (lab/element/paths/README.md §The demo): laptop, `scripts/demo-pair.sh SERIES uscine_crc1-e8` and the three links; phone,
  `adb reverse tcp:8765 tcp:8765` and `DIAL=<laptop's Wi-Fi address>`. **Lab host: not now.** The image workflow builds only
  `claude/release-v0` pushes (a manual run needs it on `main`), and the deploy's page policy lacks `media-src blob:`, so both element
  arms would be refused there; either change is the owner's, and the host is held one measuring row at a time.
* **Dry run** (measured, 2026-12-09, headless Chromium, 4-core cloud host, software decode, SwiftShader, P 16.7 ms; `uscine_crc1`-3,
  `ustrus_1`, `usb_cine_long`; one round, each arm twice mirrored; never saturated: every run complete, no move unseen): first picture
  O-sw8 174–292 ms, E 89–154, D 90–138; on time loops 2–3: O-sw8 100 %, E 85–100 % (M1 bounds), D 91–100 % (frames dropped while a seek
  was in flight, `ustrus_1` 93–94 %); paused forward steps median O-sw8 17 ms, E and D 33–34 ms. Function checks: nothing about a phone.

**For the owner, in plain words.** There are now three ways to open the same ultrasound clip. Without anything in the link, our own
decoder does all the work, as today. With `?play=element`, the browser's video player plays the clip, and when it stops our canvas shows
the frame. With `?play=element-seek`, the video player never plays at all: our clock asks it for one frame after another by jumping to
each, so it decodes for every movement and frames marked lossless stay lossless even while playing. That last one is the most expensive
for the player (each jump decodes from the last key frame), which is what the demo can show. On this cloud machine all three play
smoothly; the third drops some frames on the larger clip, and nothing here says how a phone behaves. Showing it from the lab host needs
two changes you would decide: build images for this branch, and allow the video's data in the deployed page's policy.
