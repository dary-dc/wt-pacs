state: done
started: 2026-12-08 20:37 UTC
heartbeat: 2026-12-08 20:41 UTC
by: QCTPXKFC
outputs: claude/us-element-play ef3f5160d (from claude/release-v0 4c07d34da): docs/design/us-element-play.md, docs/lines/codecs.md §In flight. No PR (the brief asks none). Nothing built.
## Resume
Done. Next: US-ELEMENT-DESIGN-REVIEW (blind, against the view API on claude/release-v0), then US-ELEMENT-BUILD.
## Result
**The design** (docs/design/us-element-play.md; theory, from the code read at 4c07d34da and the sources quoted there):
* **Switch**: `?play=element`, off by default (`?view=` is taken), honoured per series only for an optimal-quality pair's AV1
  ultrasound view whose sequence header says 8-bit 4:2:0, that `MediaSource.isTypeSupported` accepts, where
  `MediaSource.canConstructInDedicatedWorker` is true; otherwise the incumbent, with the reason on the status line.
* **Frames**: the downloader's existing `decode: false` mode hands coded frames to the view worker; the want is the whole clip in
  whole groups (no memory window); the fMP4 writer (lab/element/fmp4/fmp4.js, 92 lines) moves into client/decode/, init with a
  full-range `colr` box; groups appended whole, key frame first; the `MediaSource` in the view worker, its handle to the page's video.
* **Needs one metadata field**: the 13-byte sequence header (fmp4-wt.md's form M), so the switch is decided before the downloader
  starts; no envelope or wire change.
* **Page**: the video under the view worker's opaque canvas; E1-E7 (us-element-exact.md) whole; the painter gains a VideoFrame input.
* **Loses**: window/level and the frame check while playing (label "AV1 video · not checked"); paused, our painter applies them.
* **Adds** about 470 lines (theory); **removes in code nothing** (DBT keeps every part); switch off: incumbent untouched.
* **Open**: MSE in worker vs page; failure mid-session; a check of the paused picture; the grey form (the owner's); form M.
**Fixtures and limits**: none run; every number is quoted from on-branch evidence (headless, software decode, one to three clips).

**For the owner, in plain words**: today our code decodes each ultrasound frame and paints it. This page shows how the browser's own
video player could play the clip instead, which may let the phone's video chip do the work with fewer copies. The player never
gives the frames back, so while the clip plays we cannot check them or apply window and level; whenever it stops, our canvas covers
it, and that is where the exact frame and its check stay, by the seven rules already reviewed. It is a switch, off unless asked,
for ultrasound clips coded in the form the phone's chip accepts, and with it off nothing in today's path changes. One small ingest
change is asked: the clip's 13-byte codec header in its metadata. Nothing is decided: the review, then the build, then the race.
