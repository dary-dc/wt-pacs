state: done
started: 2026-12-06 11:41 UTC
heartbeat: 2026-12-06 11:43 UTC
by: 4k3wUVb7
outputs: findings here; two rows appended (EXACT-SWAP-DESIGN-FIX-2, -FIX-2-REVIEW) with their briefs; docs/lines/codecs.md one entry; nothing merged, nothing on claude/us-element
## Resume
Done 2026-12-06 11:43 UTC. Nothing to resume. Blocker B3 open: EXACT-SWAP-DESIGN-FIX-2 carries it.

## Result

Reviewed blind: `claude/us-element:docs/design/us-element-exact.md` at `8da0c7bb1` (the fix's commits `3751cd74f`, `8da0c7bb1`,
from `d9b39f25f`), against `docs/queue/EXACT-SWAP-DESIGN-REVIEW.md` §Result. Read at their sources: `client/view/controller.js`
`quality` at `abc59e2c7`; `element-step.md` at `8da0c7bb1` (cell L table, §2's missed callbacks). Sources fetched 2026-12-06 by
curl and every quote of the page matched as a string against the tag-stripped text: HTML media
(https://html.spec.whatwg.org/multipage/media.html), Picture-in-Picture (https://w3c.github.io/picture-in-picture/), video-rvfc
(https://wicg.github.io/video-rvfc/). Nothing run but that match; every finding below is **derived** or **theory**, so labelled.

Checks that hold:
1. **Nothing else changed**: `d9b39f25f..8da0c7bb1` touches `us-element-exact.md` and two rows of `us-element.md` §4 (the exact
   frame's row and the open question's), as the brief asks; the codecs line's entry is here on the ledger.
2. **B1 closed**: E5 states `playsinline`, `disablePictureInPicture`, no `controls`, never the full-screen element, and ends the
   claim on `enterpictureinpicture` or a `fullscreenchange` naming the video; its five quotes (HTML's playsinline two, PiP's two,
   HTML's controls) are verbatim. The media-key counter-case and HTML's "so that, e.g., all the same events fire" are verbatim too.
3. **B2 closed**: E4 pauses, seeks to the frame of `currentTime`, names the frame on the paused callback; play's hide uses
   `presentedFrames` alone; E3 reads measured paused (6 876 moves a browser, 0 wrong) and not while playing. Cell L's numbers match
   `element-step.md` (Chromium 125-130 missed, one at most in a row, 38-41 of about 1 044 misnamed; Firefox 264-266, up to four,
   466-470 of about 906).
4. **M1 to M6, N1, N2 closed as worded**: E2's back-on-Q case with its unmeasured premise said; E1's role as a second guard; §1's
   best effort with rvfc's quotes; D's cost from cell S and (G + 1)/2 derived; A's colour condition (22 codes, p99 dE00 4.4,
   Chromium's colr box) as `us-element.md`'s colour row says it; the two unsorted rules as *changes*; the reveal order; HTML's
   buffering case in §1 and §4. Each marked *corrected* or *added* with the old text kept.

**B3 (blocker: a pause or a seek the page did not settle).** Every rule that keeps a paused frame exact acts on a move the page makes
(E1 a step, E2 a seek, E4 a press). A plain pause is none of them: the cine's own stop, a media key or the context menu (the page's
own counter-case quote, HTML), and E5's own "the video is paused". Play has hidden the canvas (E4), so the video stays on the frame
play stopped on, which the page did not seek it to; if that frame is shown exact, its view stays up while paused, and since
`quality` reads the frame under the hand from the store ("lossless" when its exact frame is held and checked), the label can read
*✓ Lossless* over the view (**derived**). §1's "While paused, the video presents nothing the page did not seek it to" is false
after such a pause, and §4's first "what would prove it wrong" rests on it. The external `seeking` of the counter-case has the same
hole while paused on a frame not shown exact: the canvas is down (E2 hid it), so "the canvas stays" keeps nothing over the frame
sought. Fix (derived): every `pause` and every `seeking` the page did not start is settled as E4's press: the canvas drawn with
the last picture and shown at the event; the frame of `currentTime` named; shown exact, the canvas draws it and stays, no seek;
else the page seeks to it and E2 hides the canvas on its callback; the label *AV1 view* until then. HTML queues both events as
tasks ("Queue a media element task given the element to fire an event named pause", the same for seeking), so whether the engine
can present the frame before the page's handler runs is **theory**, unmeasured: a probe check, headless first.
**M7 (E1 against E4).** E4 seeks to the frame of `currentTime`; if that frame is already shown exact, E1 forbids the seek. Say: no
seek then, the canvas draws its exact frame (the same branch as B3's).
**Nit.** §3's adds name "the video's four attributes": two attributes, one absent, one condition on the full screen; say "settings".

Recommendation A still stands, provisional; B3 adds one rule and one listener pair (`pause`, `seeking`), no choice moves.

**For the owner, in plain words.** The fix closed what the first review asked: the video cannot escape into a floating window or
its own full screen without the lossless label dropping, and a press while the clip plays now pauses, settles on a frame and only
then asks for it. Looking for one more hole, I found one: the design only covers the lossless slice when our page moves the video.
When the clip simply stops (the play button, a headset's or keyboard's media key, or our own rule pausing it), the video stays on
whatever frame it was at; if that frame is one you already made lossless, the compressed picture stays on screen while paused and
the label could still say *Lossless*. The repair is small: treat every stop or jump, whoever made it, like a press: cover first, work
out the frame, then show the lossless picture or uncover. Whether a browser can show the frame before our page reacts is unmeasured
and goes to the probe. Nothing here ran on a phone.
