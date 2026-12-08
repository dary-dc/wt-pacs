# US-ELEMENT-DESIGN-REVIEW

state: done
started: 2026-12-08 21:17 UTC
heartbeat: 2026-12-08 21:19 UTC
by: j2nJD1Hk
outputs: claude/us-element-play 56d5d12ec (us-element-play.md §2.1 and §4: one blocker fixed in place; docs/lines/codecs.md); findings here; nothing built, nothing run, no PR

## Resume
Done. Next: US-ELEMENT-BUILD (its needs: this row and US-PATHS-PROTOCOL-REVIEW done, no blocker open; both hold). It carries D1 to D4 below.

## Result
Read blind: claude/us-element-play at ef3f5160d, docs/design/us-element-play.md, against the view API on claude/release-v0 at
4c07d34da (client/view/, client/viewer/, client/transport/, client/paint/paint-worker.js, ingest/coded-frames/ingest.py). Checked,
**read**: `?view=` refused but for `worker` (viewer.js); `decode: false` hands coded bytes as `decoded: false` and starts no
decoder (downloader.js inHand, start's count); refuseUnstartable; the ingest's 4:2:0 grey full range (XCOLORRANGE=FULL) and its
default `--grey8 400`; the paint's opaque WebGL2 context; View.play/pause; `?play=` unused today.

**Blocker, fixed in place (56d5d12ec).**
* **B1** The design decides the switch "once, before the downloader starts, from the metadata", but the list makes a **dialling
  link** for every AV1 view it serves with a port (client/viewer/list.js, dialFields), and on it the page starts the downloader,
  decoding with dav1d, from the link's six fields before the metadata lands (viewer.js dialEarly, View.dial). The targeted views
  are opened that way, so as written the build could not decide the switch in time. Fix (§2.1, a dated paragraph): with
  `?play=element` the page skips the early dial and opens as a plain link; the element gives up the dial's head start, named as a
  cost; a race opens both arms the same way (a lab-pinned transport already skips the dial). Keeping the dial (the header as a
  seventh link field) is a new *Open* row, worth building only if the element wins.

**For the build (no blocker).**
* **D1** Reveal order across threads: the canvas is an OffscreenCanvas drawn in the view worker; the worker's reply after a draw
  does not by itself say the page's placeholder shows the new picture (**theory**, not quoted or measured). The build tests E2's
  reveal with a mutant (show before the draw lands) and, if a stale frame is seen, waits a frame before lifting the hide.
* **D2** The painter's input formats are integer textures (R8UI, R16UI, RGB8UI, paint-worker.js formats) read by a usampler2D
  window pass; the design's "VideoFrame uploaded by texSubImage2D" must name its format: an R8UI/RED_INTEGER upload taking the red
  channel of the engine's RGB, or a second, normalized program. Its "about 30 lines" holds only for the first (**theory**).
* **D3** No series served today qualifies: grey ultrasound is ingested 4:0:0 by default, and colour ultrasound as 4:4:4 (ingest.py
  plan, the "444" layout), which the 8-bit 4:2:0 rule also excludes. The protocol's fixtures must be ingested with `--grey8 420`
  and the header field; colour (Doppler) clips stay on the incumbent. Say so in §2.1 when the build touches it.
* **D4** Switch off, nothing changes: confirmed by reading. The metadata field is ignored by every incumbent reader (checkDial
  compares only the link's keys, cacheOf's identity does not include it). The build's proof stays as §3 says: the gate and the
  viewer check byte for byte, the element's modules absent from the page's loaded scripts.

**Fixtures and limits**: a reading, nothing built or run; code at 4c07d34da only; the WebGL2 upload rule and the OffscreenCanvas
commit timing are theory, not checked against the specifications' text.

**For the owner, in plain words**: the design holds, with one gap closed. Links from the list start downloading and decoding
before the page knows anything about the clip, to show the first picture sooner. The element needs to know the clip's coding
before that starts, so when you ask for the element the page now waits for the clip's description first; it costs the element
that head start, and the comparison opens both paths the same way so it stays fair. If the element ever wins, the link can carry
the 13 bytes it needs and the head start comes back. With the switch off, nothing in today's path changes.
