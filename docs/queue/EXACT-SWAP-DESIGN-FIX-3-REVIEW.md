state: done
started: 2026-12-06 13:36 UTC
heartbeat: 2026-12-06 13:40 UTC
by: NW3a4Kn7
outputs: findings here; rows EXACT-SWAP-DESIGN-FIX-4 and -FIX-4-REVIEW appended with their briefs (blocker B5); docs/lines/codecs.md one entry; nothing merged, nothing on claude/us-element
## Resume
Done 2026-12-06 13:40 UTC. Nothing to resume. Blocker B5 open: EXACT-SWAP-DESIGN-FIX-4 carries it.

## Result

Reviewed blind (this session wrote none of EXACT-SWAP-DESIGN, its reviews or fixes): `claude/us-element` `0feb9a93d..9680dcee0`
(`docs/design/us-element-exact.md`, `docs/design/us-element.md`), against `docs/queue/EXACT-SWAP-DESIGN-FIX-2-REVIEW.md` §Result.
Sources fetched 2026-12-06 13:37 UTC by curl (HTML's media and canvas pages, https://wicg.github.io/video-rvfc/,
https://w3c.github.io/media-source/), scripts and tags stripped, whitespace folded. Nothing run but that match; every finding is
**derived** from the quotes or **theory**; no browser, no phone.

Checks that hold:
1. **Quotes verbatim**: every new quote found as a string (the loop's seek, "Set the seeking IDL attribute to true", the stable
   state, the load's detach, paused and seeking resets, the poster sentences, MEDIA_ERR_DECODE, "Abort the overall resource
   selection algorithm", canvas's "the frame at the current playback position when the method with the argument is invoked",
   rvfc's "MUST be monotonically increasing", MSE's `If error is set to "decode"`). "in parallel" occurs 8 times; in context it is
   the seek's, after the seeking flag, as cited.
2. **Nothing else changed**: the diff touches only the two design files, at the places the status file lists, each marked
   *corrected (third)* with its *Was*; `2b42b84f8` after it on the branch is HW-CLIP-KIT's (a lab script).
3. **B4 closed**: E7 covers before the load (the reset is in the load's own steps, `emptied` queued after: matches the text), opens
   at `loadedmetadata` on the frame under the hand by E4/E6's branch, says when the element path loads, and §4 names the load.
4. **M8, M9, M11 closed** as asked: E6's `seeking` branch only while paused, a wrap the play's; the end clamped to the last frame
   (E3, also for E4 and E6's `currentTime`); the seeking frame's reason restated from the quotes.
5. **Counter-cases sought** (the brief's three; derived): *endOfStream*: MSE runs the duration change, and HTML "If the duration
   is changed such that the current playback position ends up being greater than the time of the end of the media resource, then
   the user agent must also seek to the time of the end": a `seeking` the page did not start, E6's paused branch with the clamp,
   or the play's. *A buffer removed under the paused frame*: MSE drops `readyState` to HAVE_METADATA, no pause, no seek; HTML
   keeps "the last frame of the video to have been rendered", and the re-append re-presents the same position; a callback for it
   meets E2's "not shown exact" test: no hole. *Tab hidden and shown*: callbacks run in the rendering steps, so none while hidden
   and the canvas stays up (safe); an engine pause in the background fires `pause` (E6) and its resume `play` (E4's play)
   (**theory**, engines unread); a lost context resets the canvas ("the canvas loses its backing storage and takes steps to reset
   the rendering context to its default state", HTML canvas), which stays opaque only with `alpha: false`, as the product's
   paint is (`client/paint/paint-worker.js` at `9680dcee0`): no hole if the design's "opaque" means that (nit N2).

**B5 (blocker: M10 not closed; a `seeking` while paused can show the canvas holding another slice).** E6's paused `seeking`
branch shows the canvas "as it stands", saying it "already holds the frame the reader saw (E2's draw, or that frame's exact
frame)". E2's draw runs only "in the callback that hides it". Reachable path where neither ran (**derived**): paused on P, the
canvas hidden on P's callback (drawn with P); play (E4's play hides nothing more, draws nothing); a press while playing pauses and
seeks to k, not shown exact: the canvas is already hidden, so no callback hides it and it still holds P; the reader sees k's view.
A media key or the context menu now seeks while paused: E6 shows P's picture over the box, under *AV1 view*, until a callback
names the new frame. That is the "older slice" M10 and E2's reveal order forbid. Narrower, worse: if P was asked exact before the
play and its exact frame arrived during it (P was "not shown exact" at its hide), the canvas then shows P's view, a frame now
shown exact, while paused: Amendment 13's one picture broken in the case the design says holds. Fix, one clause each: draw the
canvas from the paused video at every paused callback that names the frame under the hand, not only the hiding one (E4's press
included), and give E6's `seeking` branch E7's own guard: show the canvas as it stands only if its picture is that frame's, else
draw it blank (*not ready*).

**M12 (minor).** E6's `seeking` branch hides the canvas on "the first callback past the seek"; a seek landing on the frame
already presented may bring none (E2 already marks it unmeasured): the canvas then stays, safe but stuck. Say so there, or settle
by E2's "back on the frame the video already presents".
**N1 (nit).** E2's draw is `drawImage`, a 2D call; the product paints in WebGL2, and with the exact paint in a worker (N1 of the
design) the page must hand over a `VideoFrame` or `ImageBitmap` of the video. Name the call the paint uses.
**N2 (nit).** "Opaque" should say `alpha: false` (above, item 5). Pre-existing, not this fix's: the adds' listener count leaves
out the `play` listener the counter-case paragraph uses.

Recommendation A still stands, provisional; B5 is one draw and one guard, no choice moves.

**For the owner, in plain words.** The third fix does what was asked: reloading a clip is now treated like a jump, covered before
it starts and opened on the slice you were on; a looping clip no longer stutters at each wrap; a clip stopped at its end names its
last slice; the quotes are exact. One gap remains in the cover itself. While the clip plays the cover is hidden, and pausing by a
press does not redraw it, so it keeps the slice from before the play. If a jump then comes from outside the page (a media key, the
browser's menu) the cover is shown with that old slice for a moment, and in one rare sequence that old slice is the compressed
picture of a slice you had made lossless. The repair is small: redraw the cover whenever the video settles on a slice, and show it
at such a jump only if it holds the slice you are on. Nothing here ran; no browser, no phone.
