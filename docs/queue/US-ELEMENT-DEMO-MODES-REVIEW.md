# US-ELEMENT-DEMO-MODES-REVIEW

state: done
started: 2026-12-09 03:46 UTC
heartbeat: 2026-12-09 03:52 UTC
by: A7ogXt2s
outputs: claude/us-element-play 0110af423 (the codecs line); findings here; the probe and its rows in docs/queue/US-ELEMENT-DEMO-MODES-REVIEW/ (arms.mjs, arms.json); the codecs line on
claude/us-element-play; no product change (no blocker)
## Resume
Claimed 03:46 (19 min after the row's done; its inputs had not moved since). Read 9538069d3..835ca8337 (element-page.js, viewer.js,
rules.mjs, race.mjs arm D, the design page §7, README §The demo, the dry run's read). Built ingest/tools.sh and the two servers in a
worktree at 835ca8337; ran rules.mjs; opened and stepped the three arms with a scratch probe; two mutants. Done.
## Result

**No blocker.** Reviewed at `claude/us-element-play` 835ca8337 (the branch has since moved to e604e9bfc by the phone cell's review,
lab files only). Fixtures for everything below: `rules.mjs`'s synthetic ramp (160 × 120, 24 frames, 10 fps, Q 8 G 8 4:2:0, its
exact HTJ2K series), headless Chromium on a 4-core cloud host, software decode, SwiftShader; function checks, nothing about a phone.

* **rules.mjs: every claim holds** at 835ca8337, all three arms' claims included (**measured**, one run).
* **The three arms opened and stepped headless** (`arms.mjs`, rows in `arms.json`): each opens, steps forward three and back one,
  plays 1.2 s and stops with no page error and the frame number following. `/`: no status-line name, no video, **neither element module
  requested** (the switch is off by default). `?play=element`: named `play element`, the video plays (not paused), the label *AV1 video
  · not checked*. `?play=element-seek`: named `play element by seeks` first, playing with the **video paused** and the canvas down,
  the same label; stopped, covered, *AV1 view*. Paused, the two element arms behave alike.
* **Mutants (mine)**: removing the clock's stop from `show` is **killed** (the step-while-playing claim fails). Removing `#settle`'s
  new guard (`this.#clock && i !== this.current`, a slice the clock has already left) **survives**: no claim reaches that race, as
  with the author's M5. Not a blocker: on a fast seek it shows nothing.
* **F1 (minor)**: under `element-seek`, a play of the video itself while the clock runs (a media key, if the browser routes one to a
  muted video without controls) makes the video really play; the first stop then only stops the clock and leaves the video playing
  (button stays ❚❚), and a second press stops it. Seen in `arms.json` (`mediaPlay`, `mediaPlayThenPause`, `secondPress`, the
  play called from the page). The label stays honest (*not checked*). A one-line fix if wanted: `#stop` also pauses the video.
* **F2 (nit)**: a stop between the worker painting an exact slice and its event reaching the page can show *Lossless* for that slice
  while the frame number is already the next one, until the in-flight seek lands (theory, from reading; a few ms).
* **F3 (nit, text)**: the dry run's "D 91–100 % … (`ustrus_1` 93–94 %, its 452² frames)" is right in range (re-read from the tsv,
  lowest 90.7 %), but the lowest runs are `uscine_crc3` (90.7 %, 96.3 %), not `ustrus_1`; the frame size is not shown to be the cause.
* The dry run's other numbers re-read from `demo-2026-12-09-read.tsv`: first picture O-sw8 174–292, E 89–154, D 90–138 ms; forward
  steps 17 against 33–34 ms: as written.

**For the owner, in plain words.** The three ways to open the clip work as described: with nothing in the link the element code is not
even loaded; with `?play=element` the browser's video plays; with `?play=element-seek` the video never plays and our clock walks it frame
by frame. All three step, play and stop correctly on a test clip on a cloud machine. One small oddity in the third: if something
outside the page (a media key) starts the video itself, the pause button needs two presses. That does not affect the demo's normal use,
and nothing claims "lossless" wrongly. Nothing here says how a phone behaves.
