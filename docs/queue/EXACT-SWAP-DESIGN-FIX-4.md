state: done
started: 2026-12-06 14:06 UTC
heartbeat: 2026-12-06 14:09 UTC
by: nskpRbiG
outputs: claude/us-element e89077a66 (from 2b42b84f8 rebased onto a6d9584c8): docs/design/us-element-exact.md corrected in place (a fourth dated note; E2's alpha: false, its draw at every paused callback naming the frame under the hand with the record of what the canvas holds, the draw as a VideoFrame; E4's press draw; E6's pause branch's draw, its paused seeking guard with its Was, a new bullet for a paused seek onto the presented frame; the adds' count; one "what would prove it wrong"); docs/lines/codecs.md one entry here; us-element.md's rows do not move (still seven rules); nothing built or run, nothing merged, no PR (the brief names none)
## Resume
Done 2026-12-06 14:09 UTC. Nothing to resume; EXACT-SWAP-DESIGN-FIX-4-REVIEW is due (blind, by a session that is not nskpRbiG).

## Result

By `docs/queue/EXACT-SWAP-DESIGN-FIX-3-REVIEW.md` §Result, on `us-element-exact.md` at `9680dcee0`. HTML's media page, WebCodecs
(https://w3c.github.io/webcodecs/) and WebGL 1.0's specification and IDL fetched 2026-12-06 14:07 UTC by curl, tags stripped,
whitespace folded; the Khronos registry page answered with a browser check, so WebGL was read from its source on GitHub
(KhronosGroup/WebGL `specs/latest/1.0/`). Every new quote found as a string: "Let currentPlaybackFrame be the VideoFrame at the
current playback position." (once, WebCodecs), the `VideoFrame` IDL line (twice, the IDL and its index), "Set the seeking IDL
attribute to false." and the `seeked` task (once each, HTML), "Await a stable state" (six times; the seek's is cited, in context),
`HTMLVideoElement or OffscreenCanvas or VideoFrame) TexImageSource` (once). Nothing run: every rule is **derived** or **theory**.

1. **B5 closed (derived).** E2: at every paused callback that names the frame under the hand (the hiding one, E4's press with the
   canvas down, E6's and E7's), and before a hide at once on the frame already presented, the canvas is drawn with that frame's
   picture, up or down (exact frame if shown exact, else the paused video's), and the page records which frame and which form it
   holds. E6's paused `seeking` shows it as it stands only if the record says frame under the hand, in the form shown now; else its
   exact frame if shown exact and held, else blank, *not ready* (E7's guard). The review's path (paused on P, play, press to k) now
   draws k at the press's callback; its narrower case (P made exact during the play) fails the form check and shows P's exact frame
   or blank, never P's view. E4 says the draw at its callback.
2. **M12 closed (derived).** A paused seek with no callback: at `seeked` (queued after the seek's stable state, quoted), if E3's map
   of `currentTime` names the last callback's frame and `presentedFrames` has not moved, it is settled as E2's "back on the frame";
   else the frame waits for its callback. Without it the cover is safe but the label stuck on *AV1 view*.
3. **N1 closed.** The draw is a `VideoFrame` of the video (WebCodecs' constructor takes the frame at the current playback position),
   transferred to the paint when it is in a worker (`Transferable`), uploaded by WebGL2's `texSubImage2D` (a `TexImageSource`),
   closed. `drawImage` and HTML's canvas quote are kept as *Was*; whether the `VideoFrame` is the frame the callback names is
   **theory**, for the element probe.
4. **N2 closed.** "Opaque" is `alpha: false`, as `client/paint/paint-worker.js` at `abc59e2c7` makes its context; the adds count
   seven listeners (`play` and `seeked` added).
5. Nothing else changed; recommendation A stands, provisional; `us-element.md`'s rows do not move. Fixtures: none, text only;
   the evidence it rests on is ELEMENT-STEP's and ELEMENT-COLOUR-MATCH's (headless Chromium 158 and Firefox 155, software, synthetic
   and 256² clips), nothing past that, no phone.

**For the owner, in plain words.** The cover over the paused video now always holds the slice you are on: it is repainted every
time the video settles on a slice, even when the cover is out of sight after a play, and the page remembers which slice and which
form (compressed or lossless) it holds. If something outside the page (a media key, the browser's menu) jumps the paused video,
the cover is shown only if it still holds your slice as you last saw it; otherwise it shows the lossless picture if it has it, or a
blank "not ready" until the video lands, never an older slice or the compressed picture of a slice you made lossless. A jump that
lands on the slice already shown, which may bring no frame notice, is now finished when the browser says the jump is done, so the
label does not stay stuck. The repaint itself is named in the product's own drawing code. Nothing here ran; no browser, no phone.
