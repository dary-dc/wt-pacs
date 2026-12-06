state: done
started: 2026-12-06 10:21 UTC
heartbeat: 2026-12-06 10:25 UTC
by: FLzMF7jz
outputs: findings here; two rows appended (EXACT-SWAP-DESIGN-FIX, -FIX-REVIEW); docs/lines/codecs.md one line; nothing merged
## Resume
Done 2026-12-06 10:25 UTC. Nothing to resume. Blockers B1, B2 open: EXACT-SWAP-DESIGN-FIX carries them.

## Result

Reviewed blind: `claude/us-element:docs/design/us-element-exact.md` at `4f01cdfef`. Rules read at `abc59e2c7`
(`docs/client/design.md` §Rules, `client/README.md` §Optimal quality, `client/view/controller.js` `quality`,
`client/viewer/fullscreen.js`); Amendments 12, 13 of `docs/queue-2026-11-30.md`. Sources opened 2026-12-06: HTML media
(https://html.spec.whatwg.org/multipage/media.html), video-rvfc (https://wicg.github.io/video-rvfc/), Picture-in-Picture
(https://w3c.github.io/picture-in-picture/). Evidence read: ELEMENT-STEP (with its fix, `61162b402`) and ELEMENT-COLOUR-MATCH
(`95d3f2973`); ELEMENT-STEP's raw rows recomputed here (`lab/element/rows/element-step-2026-12-06/`: headless Chromium 158 and
Firefox 155, software decode, one synthetic 552 x 420 clip of 64 frames, one 4-core container; nothing past it). Nothing run here
but that recomputation; every other line below is **derived** or **theory**, so labelled.

Checks that hold:
1. The sorting of §2 matches the rules at `abc59e2c7` row by row (check, block, label in `Controller.quality`, one picture,
   ahead decode, not ready, one ask in flight, lost with the connection, refused or failed, button, cache, pair, VOI, store).
2. Every quote is verbatim at its source (HTML's two, rvfc's four).
3. E3 paused is now measured (ELEMENT-STEP): recomputed from the rows, every one of 6 876 paused moves a browser had a callback,
   `presentedFrames` advanced on every move, and floor(`mediaTime` x 32) named the frame the pixels showed, 0 wrong, both
   browsers (**measured**, the host and clip above). E3's "owed" can become "holds paused, headless, one clip".
4. B is fairly rejected, and the evidence now makes it stronger than "best effort" (below, M3).

**B1 (blocker: the set is not enough).** E1-E4 assume the video is only ever seen inside the page's box, under the canvas. Two
ways it leaves the box are not ruled out: the browser's own full screen or inline-vs-fullscreen choice ("The absence of the
playsinline attribute does not imply that the video will display fullscreen by default. Indeed, most user agents have chosen to
play all videos inline by default", HTML: so some do not, and `playsinline` "serves as a hint"), and Picture-in-Picture
("If present ... the user agent MAY prevent the video element from playing in Picture-in-Picture mode", PiP spec: MAY, not MUST).
In either, the engine's player shows the view of any frame, its own controls can seek onto a frame shown exact (E1 not the page's),
and no canvas covers it (E2). The product's full screen is the whole page (`fullscreen.js`, `documentElement.requestFullscreen`),
so it is safe today; nothing states that it must stay so. Fix: an **E5**: the video is `playsinline`, `disablePictureInPicture`,
no `controls`, never itself the full-screen element; and since two of those are hints, on `enterpictureinpicture` or a
`fullscreenchange` whose element is the video, the exact claim ends (the label leaves *✓ Lossless*; the video paused). Derived.

**B2 (blocker: E4 rests on a map measured wrong while playing).** E4 maps "the paused position" through E3 and hides the canvas on
"the first callback past the paused frame", both during play. ELEMENT-STEP's loop cell (play) found the callback's `mediaTime`
naming another frame than the pixels in 38-41 of about 1 044 callbacks an open in Chromium and 466-470 of about 906 in Firefox,
whose `mediaTime` also "runs on across loops" (**measured**, its §2, same host and clip). So during play E3 is not frame-exact,
and "past the paused frame" has no meaning across a wrap in Firefox. Fix (derived, uses only what is measured exact): a press while
playing pauses, then **seeks to the frame of `currentTime`** and waits for that paused callback (E3 paused, measured exact) before
naming the frame asked; play hides the canvas on the first callback whose `presentedFrames` is above its value at play, no frame
map. Also say the frame asked is the one the pause lands on, which may be a frame after the one under the reader's eye at the press.

**M1 (liveness).** E2 hides only on a callback after a seek. Back on the frame the video already presents (hand Q, to exact R,
back to Q: E1 left the video at Q), no seek is needed and no callback comes, so the canvas keeps R's exact picture under Q. Not a
breach of the exact claim, but the wrong slice shown with the hand on Q. Whether a seek to the presented frame fires a callback was
not measured (ELEMENT-STEP never asked the same frame twice). Fix: keep the last callback's frame and count; if it is the frame
under the hand and no seek since, hide at once.
**M2 (smallest set).** E1 is not needed for the claim if the canvas is drawn and opaque before any seek: E2 alone keeps it hidden
over an exact frame. E1 earns its place as a second guard against a cover that fails (resize, the subpixel edge) and as saved
decodes; say that rather than "smallest" (derived).
**M3 (§1 overstates).** "only after it showed it": rvfc runs callbacks "in the rendering steps, when a new video frame is sent to
the compositor", and drawing in them shows "with the next v-sync" at best effort, "occasionally ... one v-sync late". So B could
cover on time in the normal case; it fails on missed callbacks ("we might not get a callback for every frame") and on the frame
map: ELEMENT-STEP measured 125-130 missed callbacks a G over 6 opens in Chromium, 264-266 in Firefox, at most 4 in a row, and the `mediaTime`
misnaming of B2. Rejected rightly; cite those.
**M4 (D's cost, moved by ELEMENT-STEP).** A paused step cost one rendering period, about 15 ms, to the callback (median, both
browsers); at G 16 about 1 in 5 waited a second; Chromium's p90 31.2-31.6 ms at G 16 (**measured**, headless). So D's latency fits
a 31.25 ms period at G 1 and 8 there; its cost is decode work, every step decoding from the key frame, on average (G+1)/2 decodes a
frame shown (**derived**), heat and battery on a phone (**theory**). Restate D with that.
**M5 (A's precondition, from ELEMENT-COLOUR-MATCH).** Under A every pause on an exact frame swaps the view for it. With the 4:0:0
full-range form, Chromium reads limited range (mid-tones up to 22 codes off, p99 dE00 4.4) and Firefox refuses 4:0:0; read right,
the swap is one code (our painter's +1). A holds only with the element's grey form coded limited range, or full range with the
colour description written: name it as A's condition.
**M6.** One rule not sorted: "the view series is not asked for [an exact slice], a view frame of it that arrives anyway is not
kept": on the element the whole clip's view is appended, so it **changes** (harmless while paused by E1/E2). And "Under `worker`
no frame, pixel or port reaches the page": the video is the page's by construction; **changes**, say so.
**N1.** Reveal order: the canvas is drawn with the frame under the hand before it is shown, else it flashes its last content (a
different slice); across threads if the exact paint stays in a worker. **N2.** The HTML condition quoted as "while seeking" is
"paused, and the frame ... is not available (e.g. because the video is seeking or buffering)": buffering is in it, which answers
§4's cleanup worry for the paused case at the source (engines unmeasured).

Recommendation A stands, provisional, with B1, B2 and M5 added; C and D stay the owner's alternatives.

**For the owner, in plain words.** The design says how to keep "a slice you made lossless is never shown as its AV1 view" true
when the browser's own video player draws the clip: keep our lossless picture on top of the video and only take it away when the
video reports the frame it now shows. I checked each rule against the code and the web standards, and the new step test's rows:
paused, the video reports its frame exactly in both browsers. Two holes. First, the video can escape our page: a phone may play it
full screen in its own player, or as a floating picture, where nothing of ours covers it and its own slider can land on a lossless
slice; the standards only let us hint against that, so the design must also drop the lossless claim the moment it happens.
Second, while the clip plays the browser's report of which frame it shows was wrong about half the time in Firefox and 1 in 25 in
Chromium, so a press during play must pause, settle on a frame, and only then ask. With those, and the view coded at TV levels so the
switch to lossless does not jump in brightness, the recommendation holds. Nothing here ran on a phone.
