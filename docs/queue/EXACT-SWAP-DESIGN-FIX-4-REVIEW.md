state: done
started: 2026-12-06 14:29 UTC
heartbeat: 2026-12-06 14:30 UTC
by: 8c2RYjvt
outputs: findings here; docs/lines/codecs.md one entry; no blocker, so no fix row; nothing on claude/us-element, nothing merged
## Resume
Done 2026-12-06 14:30 UTC. Nothing to resume. No blocker open; M13, M14, N3, N4 are for the element probe or whoever builds E2 and E6.

## Result

Reviewed blind (this session wrote none of EXACT-SWAP-DESIGN, its reviews or fixes): `claude/us-element` `9680dcee0..e89077a66`
(`docs/design/us-element-exact.md`), against `docs/queue/EXACT-SWAP-DESIGN-FIX-3-REVIEW.md` §Result. Sources fetched 2026-12-06
14:27 UTC by curl (https://w3c.github.io/webcodecs/, HTML's media and canvas pages, the WebGL 1.0 and 2.0 IDL and the 1.0
specification from https://github.com/KhronosGroup/WebGL `specs/latest/`), scripts and tags stripped, whitespace folded. Code read at
`abc59e2c7`. Nothing run but those matches; every finding is **derived** from the quotes and the code, or **theory**; no browser, no phone.

Checks that hold:
1. **Quotes verbatim**, each found as a string: WebCodecs' "Let currentPlaybackFrame be the VideoFrame at the current playback
   position." (once, in the constructor's `HTMLVideoElement` branch, as cited) and `[Exposed=(Window,DedicatedWorker), Serializable,
   Transferable] interface VideoFrame`; WebGL's `HTMLVideoElement or OffscreenCanvas or VideoFrame) TexImageSource` (the typedef's
   tail; WebGL2's IDL has `texSubImage2D` overloads taking it); HTML's "Await a stable state", "Set the seeking IDL attribute to
   false.", "Queue a media element task given the media element to fire an event named seeked at the element." (in that order, in
   the seek's synchronous section) and the official-position sentence.
2. **Nothing else changed**: the fix's commit touches only `us-element-exact.md`, at the places its status lists, each marked
   *corrected (fourth)* or *added (fourth)* with its *Was*; `a6d9584c8` and `2b42b84f8` in the range are HW-CLIP-KIT's (lab scripts).
3. **B5 closed.** E2 draws the canvas at every paused callback naming the frame under the hand, up or down (E4's press included,
   restated in E4), and keeps which frame and form it holds; E6's paused `seeking` shows it only if that record matches the frame
   under the hand as shown now, else draws its exact frame or blank. The review's path (play, a press while playing, then a media
   key's seek while paused) now shows the press's frame k as drawn at k's paused callback; the narrower path (P made exact during
   the play) fails the record's form and draws P's exact frame or blank. Re-walked with an exact frame arriving while paused and a
   media key's pause after a play: no path left where the cover shows another slice or the view of a frame shown exact.
4. **M12 closed** for E6's seeks (settled at `seeked` when the paused position names the last callback's frame and
   `presentedFrames` has not moved). **N1 closed**: the draw is a `VideoFrame` made in the callback, transferred to a worker paint,
   uploaded by `texSubImage2D`, closed. **N2 closed**: `alpha: false` is the product's (`client/paint/paint-worker.js` line 200 at
   `abc59e2c7`); seven listeners counted, `play` and `seeked` among them.
5. **Counter-cases** (the brief's two; derived). *Canvas resized or page zoomed while paused*: a resize clears WebGL's buffer ("The
   table below also shows the value to which these buffers shall be cleared when first created, when the size is changed, or after
   presentation when the preserveDrawingBuffer context creation attribute is false.", **source**, WebGL 1.0), but today's paint
   sets the size and draws in the same call (`paint-worker.js` `paint()`), and `resize` repaints the frame under the hand or skips it
   (`controller.js` `repaint()`), so the record stays true if the element's paint keeps that (N3); the box is shared, and a cover
   leaving pixels during a resize is already in §4's "what would prove it wrong". *A second clip in the same element*: a load, so E7
   covers it, except M13.

**M13 (minor).** E2's record names "which frame" but not which clip. A second clip opened in the same element restarts the frame
indices, so E7's "the picture E2 keeps, if it is that frame's" can accept clip one's slice k as clip two's slice k and show it under
*AV1 view* until the callback. No exact claim breaks (the label claims nothing), but it is the "another slice" the record exists to
stop. One word: the record names the clip and the frame.
**M14 (minor, pre-existing since the first fix; liveness, no claim breaks).** M12's settle sits under E6, but the page's own paused
seeks land on the presented frame by construction: E4's press and E6's `pause` branch seek to the frame of `currentTime`. If such a
seek brings no callback (unmeasured, E2), E4 never names or asks the frame (the press does nothing) and E6's cover stays on *AV1
view*. And after a play, "the last callback's frame" is a playing callback's, whose `mediaTime` named another frame than the pixels
in 38-41 of about 1 044 callbacks in Chromium and 466-470 of about 906 in Firefox (**measured**, ELEMENT-STEP cell L, as the page
quotes), so the settle's test can miss there too. Say that the settle covers every paused seek, and add to the probe's checks:
does a paused seek onto the presented frame bring a callback, in each engine.
**N3 (nit).** Say where the record lives: with the paint's held picture, set when the draw lands (the reveal order across threads),
emptied on a lost context; a resize that clears without redrawing must empty it too.
**N4 (nit, theory).** E2 draws while the canvas is down and shows it later; with `preserveDrawingBuffer: false` the buffer is cleared
after presentation. Whether a hidden canvas's last drawing is what shows when it is shown again (and which hiding: `visibility` or
`display`) is a check for the element probe.

No blocker: no fix row appended. Recommendation A still stands, provisional (Amendment 13 is the owner's).

**For the owner, in plain words.** The fourth fix closes the gap the last review found: the cover over the video is now redrawn
every time the paused video settles on a slice, and it remembers which slice it holds and whether that is the compressed or the
lossless picture; a jump from outside the page (a media key, the browser's menu) shows the cover only if it holds the slice you
are on, else a blank "not ready". The quotes are exact, and nothing else in the page moved. Two small points remain, neither a
risk to the lossless claim: the cover's memory should name the clip as well as the slice, so opening a second clip in the same
player cannot show the first clip's slice for a moment; and the page's own pause-and-jump may land on the slice already shown and
get no signal back, so a press could do nothing until it is tried again; the browser probe should check that first. Nothing here
ran; no browser, no phone.
