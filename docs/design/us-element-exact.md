# The exact frame on element playback

Which of the client's rules for a frame asked exact survive when a clip's view is played by the video element
([`us-element.md`](us-element.md), [glossary](../glossary.md) *element playback*), which change, and the smallest set that
keeps "a frame asked exact is shown exact" true while the clip is paused. Written 2026-12-06 by the queue row that asked it;
**nothing built or run**. Every line is labelled **source** (quoted, opened 2026-12-06), **derived** (from a rule or a
source, the steps given) or **theory** (expected, unmeasured). The rules are `docs/client/design.md` §Rules and
`client/README.md` §Optimal quality, exact on request, at `claude/release-2026-12-04` `abc59e2c7`; Amendments 12 and 13 are
the week's queue's (`claude/work-ledger:docs/queue-2026-11-30.md`).

**Corrected 2026-12-06, after its blind review** (`claude/work-ledger:docs/queue/EXACT-SWAP-DESIGN-REVIEW.md`; nothing run here):
the four rules were not enough. A video can leave the page's box (the engine's full screen, Picture-in-Picture), so **E5** is added;
E4 rested on a frame map ELEMENT-STEP measured wrong while playing, so it is rewritten on what is measured exact; E3 is now
measured paused. Also an E2 liveness case, what "smallest" means, §1's best effort, D's cost, A's colour condition, two rules
unsorted, the reveal order, and HTML's buffering case. Each change is marked *corrected* where it stands, the replaced text kept as
*Was*. Evidence used: [`element-step.md`](../video-containers/evidence/element-step.md) and
[`element-colour-match.md`](../video-containers/evidence/element-colour-match.md), both headless Chromium 158 and Firefox 155,
software decode, synthetic or 256² fixtures, one container; nothing past that, no phone.

**Corrected again 2026-12-06, after its fix's blind review** (`claude/work-ledger:docs/queue/EXACT-SWAP-DESIGN-FIX-REVIEW.md`;
nothing run here): every rule acted on a move the page makes, so a pause or a seek the page did not start (the clip's own stop, a
media key, the context menu, E5's own pause) could leave the view of a frame shown exact up while paused, under *✓ Lossless*. **E6**
is added and §1's paused sentence, the counter-case paragraph and §4's first "what would prove it wrong" restated to match; also M7
(E4 against E1) and one word in §3. Marked *corrected* where each stands, the replaced text kept as *Was*.

**Corrected a third time 2026-12-06, after the second fix's blind review**
(`claude/work-ledger:docs/queue/EXACT-SWAP-DESIGN-FIX-2-REVIEW.md`; nothing run here): the page's own load (an open, a reopen, a
source reset) moves the video to its first frame with no `pause` and no `seeking`, so **E7** is added, with when the element path
loads; E6's `seeking` branch acts only while paused (a loop's wrap is the play's); a position at the clip's end names the last
frame (E3); what the canvas draws at E6's events is said (E2 keeps it holding the frame the reader sees); the reason for a
seeking's frame is restated. §1's paused sentence, the adds' count, the recommendation and §4's first "what would prove it wrong"
follow. Marked *corrected (third)* where each stands, the replaced text kept as *Was*. HTML, video-rvfc and MSE fetched 2026-12-06
13:07 UTC; every new quote found once in the tag-stripped text.

**Corrected a fourth time 2026-12-06, after the third fix's blind review**
(`claude/work-ledger:docs/queue/EXACT-SWAP-DESIGN-FIX-3-REVIEW.md`; nothing run here): the canvas was drawn only in the callback
that hides it, so after a play and a press (the canvas already down) it still held the slice from before the play, and E6's paused
`seeking` showed it as it stood (B5). Now it is drawn at every paused callback that names the frame under the hand, the page keeps
which frame and which form it holds, and E6's `seeking` shows it only if that is the frame under the hand as it is shown now, else
draws it blank (*not ready*), E7's guard. Also a seek onto the presented frame settled at `seeked` (M12), the draw named in the
product's WebGL2 paint (N1), "opaque" as `alpha: false` and the `play` listener counted (N2). Marked *corrected (fourth)* where each
stands, the replaced text kept as *Was*. HTML's media page, WebCodecs and WebGL's specification (its source on GitHub; the registry
page answered with a browser check) fetched 2026-12-06 14:07 UTC; every new quote found as a string in the tag-stripped text.

## 1. What changes

```text
today     view frames ─▶ frame store ─▶ our paint ◀─ exact frame (checked), in the frame's place in the store
element   view bytes ─▶ fMP4 ─▶ <video>: decode, clock, draw          the engine paints the view
          exact frame (checked) ─▶ our paint, on an opaque canvas over the video, same box
```

Today one painter shows every picture, so "the view of a frame asked exact is never painted again" is a rule of what the
store holds. On the element there are two painters and the engine's is not ours: the view of a frame is painted whenever the
video element presents it, and the page can only cover it or keep the video from reaching it. What the video shows:

* paused: "The video element represents the frame of video corresponding to the current playback position" (**source**,
  HTML, https://html.spec.whatwg.org/multipage/media.html);
* "When the video element is paused, and the frame of video corresponding to the current playback position is not available
  (e.g. because the video is seeking or buffering)", and "When the video element is neither potentially playing nor paused (e.g.
  when seeking or stalled)": "The video element represents the last frame of the video to have been rendered" (**source**, the
  same; buffering is in it). *Corrected 2026-12-06. Was:* "while seeking", which left buffering out;
* what the page learns of it: a callback "fired the next time a frame is presented to the compositor", with `mediaTime`, "The
  media presentation timestamp (PTS) in seconds of the frame presented", and `presentedFrames`, "A count of the number of
  frames submitted for composition"; drawing "will be synchronized as a best effort", and "we might not get a callback for
  every frame" (**source**, https://wicg.github.io/video-rvfc/).

* how late: callbacks run "in the rendering steps, when a new video frame is sent to the compositor"; drawing in them shows "with
  the next v-sync", and "a callback can occasionally be fired one v-sync late, relative to when the new video frame was
  presented"; "if there is a heavy load on the main thread, we might not get a callback for every frame (as measured by a
  discontinuity in the presentedFrames)" (**source**, video-rvfc).

So in the normal case a canvas drawn in the callback can meet the frame on time; it cannot be guaranteed to, because callbacks
are missed and, while playing, the callback's `mediaTime` does not always name the frame shown: over 6 opens a G, 125–130 missed
callbacks in Chromium (never two in a row) and 264–266 in Firefox (up to four), and `mediaTime` naming another frame than the
pixels in 38–41 of about 1 044 callbacks in Chromium and 466–470 of about 906 in Firefox, whose `mediaTime` also runs on across
loops (**measured**, ELEMENT-STEP cell L, headless, software, one synthetic clip). While paused, the video presents the frame at
its current position (§1's first quote), which is a frame the page seeked to, or, after a pause or a seek the page did not start,
one E6 has named and settled, or, after the page's own load, one E7 has settled; the canvas covers the box from that event (from
before the load, for E7) until it is settled (**derived**), and the callback names the paused frame exactly (E3). *Corrected
2026-12-06 (third): the load added.* *Corrected 2026-12-06 (second). Was:* "While paused, the video presents nothing the page did not
seek it to (**derived**, §1's first quote), and the callback names it exactly (E3)", false after a pause the page did not start.
*Corrected 2026-12-06. Was:* "So
the page knows which frame the video showed only after it showed it, and only at best effort (**derived**). While it plays, a
canvas cannot be put over one frame in time with a guarantee".

## 2. Each rule on the element

| rule today | on the element | why |
| --- | --- | --- |
| An exact frame is checked against its ingest digest before it is handed on; one not checked `true` is never shown as exact | **holds** | the exact path is ours, unchanged |
| A mismatched exact frame is decoded again, then blocked, never painted, the reader told | **holds** | the same |
| *✓ Lossless* only on the paint of an exact frame checked `true`; the label decided in one place (`Controller.quality`) | **holds**, with one more input | the label must also know the video is playing (rule E4) |
| A frame asked exact has one picture: its exact frame takes its place in the store, its view never painted again, whatever the movement (Amendment 13) | **holds while paused** (E1–E3); **not while playing** | §1: the engine paints the view of every frame it plays through |
| Near it again, its exact frame is decoded ahead like any neighbour | **holds while paused**; while playing, nothing uses it | under option A the play shows the view |
| Not ready yet: the last picture stays | **holds**, as a rule of the canvas (E2) | the canvas is the last picture until the video shows the new frame |
| One exact ask of the viewer's own in flight, the frame under the hand first; a press goes out beside it | **holds** | the exact series' downloader is unchanged |
| A frame already shown exact whose exact frame is lost with the connection is not ready, never its view | **holds while paused** (E1) | the video is never seeked to it |
| A refused ask or a failed check shows the view, red, and the button | **holds** | the video is seeked to that frame, then the canvas hidden (E2) |
| The button shows only where a press would do something | **changes**: a press while playing pauses, seeks and asks the frame it lands on (E4) | which frame was pressed is known only once paused and seeked (§1, E3) |
| The cache keeps the exact frame's coded bytes | **holds** | the downloader is unchanged |
| A pair is refused where it is stored; in the page its check holds the button | **holds** | the same |
| The exact frame's window and level at full depth, ours | **holds**; the view's are an 8-bit filter on the engine's RGB (`us-element.md` §2) | how far the two pictures differ at the switch is ELEMENT-COLOUR-MATCH's question, not a rule |
| The frame store holds decoded view frames and exact ones, 256 MiB | **changes**: on the element it holds exact frames only | the engine holds the view's (**derived**) |
| The view series is not asked for a frame asked exact; a view frame of it that arrives anyway is not kept | **changes**: the whole clip's view is appended to the video | harmless while paused by E1 and E2 (**derived**); *added 2026-12-06* |
| Under `worker`, no frame, pixel or port reaches the page | **changes**: the video element is the page's by construction | the element is a page element; the exact paint may stay in the worker (N1 below); *added 2026-12-06* |

## 3. The smallest set that keeps it true while paused

**E1. The video is never seeked to a frame shown exact.** Stepping onto one, the canvas draws its exact frame and the video
stays where it is, under the canvas; its exact frame not held yet, the last picture stays (the canvas, or the video's last
frame) until it is. So while paused the engine never presents the view of a frame shown exact (**derived**: paused, it presents
only the frame at the position the page sets, §1). E1 is not needed for the claim if the canvas is drawn and opaque before any
seek (E2 alone keeps it covered); it earns its place as a second guard against a cover that fails (a resize, a sub-pixel edge)
and as decodes saved (**derived**; *corrected 2026-12-06*: the set is "the smallest" only with that said).

**E2. The canvas is opaque (its context made with `alpha: false`, as the product's paint is, `client/paint/paint-worker.js` at
`abc59e2c7`; *added 2026-12-06 (fourth)*) over the whole video box and is hidden only on the video's own callback for the frame under the
hand**: the first callback after the seek whose `presentedFrames` is above its value at the seek and whose `mediaTime` maps to
that frame, while that frame is still under the hand and not shown exact. A stale or a late callback then leaves the last picture
up, never the view of an exact frame (**derived**: by E1 the video only ever reaches frames not shown exact, but after a play it
may be parked on one, §4, and the count stops a stale callback from revealing it). **Back on the frame the video already
presents** (hand on Q, to exact R, back to Q: by E1 the video stayed at Q) no seek is needed and no callback may come, which would
leave R's picture under the hand on Q; so the page keeps the last callback's frame and count, and when that frame is the one under
the hand with no seek since, the canvas is hidden at once (**derived**; whether a seek to the presented frame fires a callback is
not measured; *added 2026-12-06*). **Reveal order**: the canvas is drawn with the frame under the hand before it is shown, never
shown with its last content (another slice), across threads too if the exact paint stays in a worker (**derived**; *added
2026-12-06*). **The canvas holds the frame the reader sees**: at every paused callback that names the frame under the hand (the
one that hides it, E4's press with the canvas already down, E6's and E7's), and before the canvas is hidden at once on the frame the
video already presents, the canvas is drawn with that frame's picture, up or down: its exact frame if shown exact, else the paused
video's own picture of it. The page keeps with the canvas which frame its picture is and in which form (view or exact); E6 and E7
read that record. The video's picture is a `VideoFrame` made from the video in the callback ("Let currentPlaybackFrame be the
VideoFrame at the current playback position.", **source**, WebCodecs, https://w3c.github.io/webcodecs/), handed to the paint,
transferred when the paint is in a worker (`[Exposed=(Window,DedicatedWorker), Serializable, Transferable] interface VideoFrame`,
the same), uploaded by WebGL2's `texSubImage2D` taking a `TexImageSource` (`HTMLVideoElement or OffscreenCanvas or VideoFrame)
TexImageSource`, **source**, WebGL 1.0's IDL, which WebGL2 extends, https://github.com/KhronosGroup/WebGL `specs/latest/1.0/`), and
closed. So a cover shown at a later event starts from what the reader saw, never from an older slice (**derived**; whether the
`VideoFrame` made is the one the callback names is **theory**, for the element probe). The count holds across a load:
`presentedFrames` "MUST be monotonically increasing" (**source**, video-rvfc; engines unmeasured). *Corrected 2026-12-06 (fourth).
Was:* "in the callback that hides it, the canvas is first drawn with that frame's picture from the paused video (`drawImage`, which
uses "the frame at the current playback position when the method with the argument is invoked", **source**, HTML's canvas page)":
drawn only when it hides, so after a play and a press it held the slice from before the play; and `drawImage` is a 2D call, while
the product paints in WebGL2.

**E3. The frame index of a callback while paused** is `mediaTime` mapped to the frame whose interval holds it; a time at or past
the last frame's interval (a clip ended without a loop pauses with `currentTime` at its end) names the last frame. E4 and E6 map
`currentTime` the same way (**derived**; *the clamp added 2026-12-06 (third)*: without it the end named no frame, E2 waited for a
callback that never matched, and the canvas stayed on the last picture). **Measured exact
while paused**: 0 wrong and 0 unread of 6 876 paused moves a browser, under both targeting rules (the frame's start and its
middle), at G 1, 8 and 16; recomputed by the review from the rows, every paused move had a callback, `presentedFrames` advanced on
each, and floor(`mediaTime` × 32) named the frame the pixels showed (**measured**, ELEMENT-STEP cell S, headless Chromium 158 and
Firefox 155, software, one synthetic 552 × 420 clip of 64 frames). **Not exact while playing** (§1's cell L numbers), so no rule
uses it during play. *Corrected 2026-12-06. Was:* "Whether that is frame-exact in each engine is ELEMENT-STEP's cell S (results
owed); E2 rests on it."

**E4. The exact claim is made only while paused, on a frame the page seeked to.** A press while playing pauses, then **seeks to
the frame of `currentTime`** and waits for that paused callback (E3, measured exact) before naming the frame and asking it; if that
frame is already shown exact, there is no seek (E1): the canvas draws its exact frame and stays (*added 2026-12-06*, the same branch
as E6's); else, at that paused callback, the canvas, down since the play, is drawn from the video (E2; *added 2026-12-06 (fourth)*);
the frame asked is the one the pause lands on, which may be a frame after the one under the reader's eye at the press. Play hides the
canvas on the first callback whose `presentedFrames` is above its value at play, with no frame map; the label reads *AV1 view*
while the video plays. A frame shown exact stays exact for every paused view of it (**derived**, using only what ELEMENT-STEP
measured exact). *Corrected 2026-12-06. Was:* "A press while playing pauses, maps the paused position to a frame (E3) and asks that
one; play hides the canvas when the first callback past the paused frame comes" — a map measured wrong while playing, and "past"
has no meaning across a wrap where Firefox's `mediaTime` runs on.

**E5. The video never leaves the page's box.** It is `playsinline`, `disablePictureInPicture`, has no `controls`, and is never
itself the full-screen element (the product's full screen is the whole page, `client/viewer/fullscreen.js` at `abc59e2c7`
`documentElement.requestFullscreen`); and since two of those are hints, on `enterpictureinpicture`, or on a `fullscreenchange`
whose `document.fullscreenElement` is the video, the exact claim ends: the label leaves *✓ Lossless* and the video is paused
(**derived**). Outside the box the engine's own player shows the view of any frame, with no canvas over it, and its own controls
can seek onto a frame shown exact. The sources (**source**, opened 2026-12-06):

* HTML (https://html.spec.whatwg.org/multipage/media.html): `playsinline` "If present, it serves as a hint to the user agent that
  the video ought to be displayed "inline" in the document by default, constrained to the element's playback area, instead of
  being displayed fullscreen or in an independent resizable window. The absence of the playsinline attribute does not imply that
  the video will display fullscreen by default. Indeed, most user agents have chosen to play all videos inline by default, and in
  such user agents the playsinline attribute has no effect."
* Picture-in-Picture (https://w3c.github.io/picture-in-picture/): "If the disablePictureInPicture attribute is present on the
  video element, the user agent MAY prevent the video element from playing in Picture-in-Picture mode or present any UI to do
  so."; on entering, the user agent must "Fire an event named enterpictureinpicture using PictureInPictureEvent at this".
* HTML, without `controls`: "Even when the attribute is absent, however, user agents may provide controls to affect playback of
  the media resource (e.g. play, pause, seeking, track selection, and volume controls), but such features should not interfere
  with the page's normal rendering. For example, such features could be exposed in the media element's context menu, platform
  media keys, or a remote control." and "Seeking must be implemented in terms of seeking to the requested position in the media
  element's media timeline."

**The counter-case this last quote gives** (sought again 2026-12-06): a media key or the context menu can play, pause or seek the
video with no press on the page. The page follows a `play` it did not start as the reader's play (E4's play: the canvas leaves on
the next presented frame, the label reads *AV1 view*), and a `pause` or a `seeking` it did not start by E6, so none breaks the
claim (**derived**; the events fire "so that, e.g., all the same events fire", HTML; engines unmeasured). *E5 and this paragraph
added 2026-12-06; corrected 2026-12-06 (second). Was:* "and a `seeking` it did not start as a seek by E2 (the canvas stays until
the callback for the frame under the hand), so neither breaks the claim": with the canvas already hidden, nothing stayed over the
frame sought.

**E6. Every pause, and every seek while paused, that the page did not start is settled like a press.** The clip's own stop
at its end, a media key, the context menu, and E5's own pause make no move the page chose, yet leave the video parked on some
frame, perhaps one shown exact, whose view would then stay up while paused (*added 2026-12-06*).

* **A `pause`** the page did not start: in the handler's task the frame is named from `currentTime` (E3's map, the end clamped),
  the canvas drawn with it and then shown, the label *AV1 view* until settled. Shown exact: its exact frame (not held, the canvas
  is drawn blank and the frame is *not ready*, never its view), and the canvas stays, with no seek (E1). Not shown exact: the
  paused video's own picture of it (E2's draw; *corrected 2026-12-06 (fourth)*, it read `drawImage`), then the page seeks to it and E2
  hides the canvas on its callback.
* **A `seeking` while `paused` is true** that the page did not start: the canvas is shown as it stands only if E2's record says it
  holds the frame under the hand in the form that frame is shown in now (its exact frame if shown exact, else its view); else it is
  drawn with that frame's exact frame if shown exact and held, else blank (*not ready*), and then shown; the label *AV1 view*. The
  first callback past the seek names the frame (E3), which becomes the frame under the hand: shown exact, the canvas draws its exact
  frame and stays; else E2 hides it. The canvas is not drawn from the video at a `seeking`: the frame at the current playback
  position may already be the one sought, perhaps the view of a frame shown exact (**derived**). *Corrected 2026-12-06 (fourth).
  Was:* "the canvas, which already holds the frame the reader saw (E2's draw, or that frame's exact frame), is shown as it stands":
  after a play and a press it held the slice from before the play, perhaps the view of a frame since shown exact.
* **A paused seek that lands on the frame the video already presents** may bring no callback (E2's case, unmeasured), leaving the
  canvas up and the label on *AV1 view*: safe, but stuck. So at `seeked`, if E3's map of `currentTime` names the last callback's
  frame and `presentedFrames` has not moved since the seek, the seek is settled at once as E2's "back on the frame the video already
  presents": that frame becomes the frame under the hand, shown exact the canvas draws its exact frame and stays, else it is drawn
  from the video and hidden; any other frame waits for its callback (**derived**). At `seeked` the position has settled: the seek's
  steps "Await a stable state", then "Set the seeking IDL attribute to false." and "Queue a media element task given the media
  element to fire an event named seeked at the element." (**source**, HTML), and at a stable state the official position is set to
  the current one (quoted below). *Added 2026-12-06 (fourth).*
* **A `seeking` while playing** is the play's, as E4's play: a loop's wrap ("If the media element has a loop attribute specified,
  then seek to the earliest possible position of the media resource and return.", **source**, HTML) or a media key's seek during
  play settles nothing, since the label claims nothing while the video plays; a later `pause` is settled by the first branch
  (**derived**).

**The frame of a `seeking` is its paused callback's, not `currentTime` read in the handler.** The seek's steps run "in parallel"
after "Set the seeking IDL attribute to true", and "Any time the user agent provides a stable state, the official playback position
must be set to the current playback position" (**source**, HTML): the event is a task, so the handler may read the old position or
the new one; the callback's frame is measured exact while paused (E3) whichever it reads (**derived**). The page's own pause (E4's
press) is E4's; E6 is E4 without the ask. Both events are tasks: "Queue a media element task given the media element and the
following steps: Fire an event named timeupdate at the element.Fire an event named pause at the element." (**source**, HTML, the
internal pause steps, as the tag-stripped text reads), and the clip's end without a loop pauses the same way ("Set the paused
attribute to true.Fire an event named pause at the media element.", **source**, the same). **The window** from the engine's pause
or seek to the page's handler, in which the engine may present the parked frame's view under no canvas, is **theory**, unmeasured:
the element probe checks it headless first (a pause and a seek by script standing in for a media key, the canvas's first paint
against the video's callback).

*Corrected 2026-12-06 (third). Was:* "On a `pause` or a `seeking` the page did not start: the canvas is drawn with the last picture
and shown at the event [...] and after a `seeking`, E2 hides it on the first callback past the seek, whose frame (E3) becomes the
frame under the hand (**derived**). The frame of a `pause` is the frame of `currentTime`, as E4; the frame of a `seeking` is the
paused callback's, since HTML queues the event before the position moves": the `seeking` branch acted during play too (a loop's
wrap made the cine stutter), "the last picture" was an older slice during play, and the queued event does not show the handler
reads the old position.

**E7. The page's own load is a move like a seek** (*added 2026-12-06 (third)*). HTML's load algorithm, run by `load()`, a `src`
set or a `srcObject` set, detaches a MediaSource ("If the media element's assigned media provider object is a MediaSource object,
then detach it."), fires `emptied` as a queued task, and resets the position with no `pause` and no `seeking`: "If the paused
attribute is false: Set the paused attribute to true." [...] "If seeking is true, set it to false. Set the current playback position
to 0. Set the official playback position to 0." (**source**, HTML, as the tag-stripped text reads). Once data is back: "When the
video element is paused, the current playback position is the first frame of video, and the element's show poster flag is set" /
"The video element represents its poster frame, if any, or else the first frame of the video." (**source**, the same). The video
has no `poster`, so it presents frame 0's view whatever is under the hand; if frame 0 is shown exact (the cache keeps exact frames,
so a reopened clip can hold it), that view is up while paused, and since `Controller.quality` reads the frame under the hand from
the store, the label could read *✓ Lossless* over it (**derived**, the review's). So:

* **before** the page starts a load, the canvas is drawn with the frame under the hand (its exact frame if shown exact and held;
  the picture E2 keeps, if it is that frame's; else blank, *not ready*) and shown, the label *AV1 view* unless the canvas shows an
  exact frame. Before, not at `emptied`: the position is reset in the load's own steps and `emptied` comes after, as a task
  (**derived**);
* **once metadata is loaded** (`loadedmetadata`), the clip opens on the frame under the hand by E4/E6's branch: shown exact, the
  canvas draws its exact frame and stays, with no seek (E1); else the page seeks to it, frame 0 included, and E2 hides the canvas on
  its callback (**derived**).

**When the element path loads** (the design; nothing built): at a clip's open, at its reopen from the list, and after a media
error. A decode error ends the source for good: MSE's "If error is set to "decode"" runs "the media data is corrupted steps"
(**source**, https://w3c.github.io/media-source/), which set "the error attribute to the result of creating a MediaError with
MEDIA_ERR_DECODE" and "Abort the overall resource selection algorithm" (**source**, HTML), so going on needs a new source, a load.
It never loads on a reconnect, which appends the next fragments to the same `SourceBuffer`, nor on a `ManagedMediaSource` cleanup,
which removes buffered ranges that are appended again when needed (**derived**). A later design that resets the source otherwise
(a re-dial that builds a new MediaSource) is a load, covered by E7 as it stands.

What these seven remove (**derived**): the decoded view frames in our store and the store's swap of a view frame for an exact
one; the exact series' want while playing. What they add: one canvas over the video, one callback handler, a map from
`mediaTime` to a frame used only while paused, the video's settings (two attributes, one absent, one condition on the full screen)
and seven listeners (`enterpictureinpicture`, `fullscreenchange`, `play`, `pause`, `seeking`, `seeked`, `loadedmetadata`), the
canvas drawn from the paused video at each paused callback that names the frame under the hand, and the record of which frame and
form it holds (E2). *Corrected 2026-12-06: it read "these four", without E5's adds. Corrected 2026-12-06 (second). Was:* "these
five", "the video's four attributes and two listeners". *Corrected 2026-12-06 (third). Was:* "these six", "four listeners".
*Corrected 2026-12-06 (fourth). Was:* "five listeners", without the counter-case's `play` and M12's `seeked`; "at each settle".

## 4. Open: what play shows of a frame asked exact

| option | what it keeps | what it costs (**theory**) | decides it |
| --- | --- | --- | --- |
| **A. Play shows the view of every frame**; exact while paused (§3) | Amendment 13 while paused; the element does the whole play | a reader sees an exact frame's view for one period (31.25 ms at 32 a second) each time the loop passes it. **Its condition** (*added 2026-12-06*, from ELEMENT-COLOUR-MATCH): every pause on an exact frame swaps the view for it, so the view's grey form must be coded limited range, or full range with the colour description written (or, in Chromium, a full-range `colr` box); else Chromium reads the 4:0:0 full-range form as limited (mid-tones up to 22 codes off, p99 ΔE00 4.4) and Firefox refuses 4:0:0; read right, the swap is one code (**measured**, headless, software, 256² fixtures) | the owner: it changes Amendment 13 for the element |
| **B. Cover each exact frame during play by its callback** | nothing guaranteed | in the normal case it may cover on time (§1); it fails on missed callbacks (125–130 over 6 opens a G in Chromium, 264–266 in Firefox) and on `mediaTime` naming another frame while playing (38–41 of about 1 044 in Chromium, 466–470 of about 906 in Firefox) (**measured**, ELEMENT-STEP cell L, headless) | rejected on the source and the measure: it cannot keep the rule. *Corrected 2026-12-06. Was:* "callbacks are best effort and may be missed (§1): the view can show anyway, and the canvas can be late onto the next frame" |
| **C. A clip with a frame asked exact plays through our path** (WebCodecs, our clock, as today) | Amendment 13 whole | two play paths switched at run time; the element's hardware decode lost for those clips | the owner, if A's switch is seen; ELEMENT-STEP and protocol B for what the element gives |
| **D. Play by seeks**: our clock sets `currentTime` frame by frame, skipping exact frames by E1 | Amendment 13 whole, one painter for exact | a paused step cost one rendering period, about 15 ms to the callback (median, both browsers, every G), and at G 16 about 1 step in 5 waited a second period (Chromium p90 31.5–31.6 ms) (**measured**, ELEMENT-STEP cell S, headless, software): so D's latency fits a 31.25 ms period at G 1 and 8 there. Its cost is decode work: both engines decode from the key frame on every step, forward too, on average (G + 1)/2 decodes a frame shown (**derived**), and heat and battery on a phone (**theory**); the element's own clock and smoothness given up. *Corrected 2026-12-06. Was:* "a seek decodes from the group's key frame, up to G − 1 more decodes a step" | the owner, if A's switch is seen; protocol B for a phone's step cost |

**Recommendation: A**, with E1–E7 and A's colour condition (*corrected 2026-12-06*: it read "with E1–E4"; then "with E1–E5"; then
"with E1–E6"). It is the smallest: it keeps every rule that carries the exact claim (check, block, label,
one picture while looked at) and gives up only the guarantee the engine cannot give, during motion, where the label already
claims nothing. C keeps the rule whole at the price of a second play path, D at the price of the element's clock; B cannot keep
it. **Provisional**: Amendment 13 is the owner's, and A changes it for element playback. ELEMENT-STEP and ELEMENT-COLOUR-MATCH
have since run (headless, software): the first measured E3 exact while paused and wrong while playing, which moved E4, not the
choice; the second added A's colour condition, not a change of choice (*corrected 2026-12-06*: it read that they "can each move
it"). A phone's hardware decoder and display can still move it (protocol B).

**What would prove it wrong.** A paused video presenting, with the canvas down, a frame other than the one the page seeked to,
E6 settled or E7 opened on (*corrected 2026-12-06 (second)*; was "a frame the page did not seek it to", which every pause the page
did not start satisfies; *corrected (third)*: E7 added); the view of a frame shown exact presented between an engine's pause or
seek and the page's handler, before the canvas is up (E6's window, **theory**); the view of frame 0, or of any frame, presented with
the canvas down between a load the page started and E7's settle, at an open, a reopen or a source reset after an error (E7 fails;
*added 2026-12-06 (third)*); the canvas shown at a paused `seeking` with another slice's picture, or the view of a frame shown
exact (E2's record or E6's guard fails; *added 2026-12-06 (fourth)*); any of these fails E1, E6 or E7, for instance an engine re-presenting
after a buffer cleanup, `ManagedMediaSource`'s "active buffered media cleanup", `us-element.md` §3; for the paused case HTML
answers it at the source: "When the video element is paused, and the frame of video corresponding to the current playback
position is not available (e.g. because the video is seeking or buffering)" it represents the last frame rendered, so a cleanup
leaves the last frame up, engines unmeasured; *added 2026-12-06*); a paused callback whose `mediaTime` maps to the wrong frame (E3
fails; none in ELEMENT-STEP's 13 752 moves, headless); a canvas that leaves any pixel of the video box uncovered during a resize
(E2 fails); the video shown outside the page's box with no `enterpictureinpicture` or `fullscreenchange` the page can see (E5
fails). Each is a check the element probe can run headless before the phone, but the last, which needs a phone.

**Not covered here**: the label of an exact frame of a lossy-sourced clip (997 of 1 000 archive clips, `claude/work-ledger:
docs/queue/V0-INVENTORY.md` §3); colour clips, which have no view today.

## 5. The decision for the owner: A, C, D, or WebCodecs for every movement

Written 2026-12-07 by the queue row that asked it, for the owner to decide and to learn the design; **nothing built or run**.
Four candidates: §4's **A**, **C** and **D** (B is rejected there), and beside them **W**: no video element at all, the clip's
view decoded by WebCodecs with `prefer-hardware` (the *neighbour*, [`us-element.md`](us-element.md) §1) and painted by our
painter, as today's clips are with `prefer-software`. Labels as the page's: **source**, **measured** (with its fixture),
**derived**, **theory**. The decode counts are ELEMENT-SEEK-DECODES' ([`element-step.md`](../video-containers/evidence/element-step.md)
§3, headless Chromium 158 and Firefox 155, software, one synthetic 552 × 420 clip, reviewed); nothing here is a phone's.

### 5.1 Each in plain words

**A. The browser's player plays; we cover it only while paused.** Playing, the reader sees the player's AV1 view of every
frame, a frame asked exact included, for one period (31.25 ms at 32 a second) each time the loop passes it; the label reads
*AV1 view*. Scrolling and jumping move the paused player one frame at a time (a seek each); a frame shown exact appears exact on
our canvas over the player, the others as the player's view. Paused, a frame asked exact is shown exact once it arrives, and
the switch from view to exact is one grey code if the view's range is read right (the colour condition, below).

**C. A as long as no frame of the clip is asked exact; from the first ask, the clip moves to our path.** Before the ask, as A.
At the first ask the clip is loaded into today's path (WebCodecs, our clock, our painter) and stays there: from then on every
movement is W's, exact frames exact during play too. Amendment 13 holds whole. The switch itself is a reload of the clip's view
on another decoder, a first picture of its own (**theory**, its cost unmeasured).

**D. The player never plays: our clock seeks it frame by frame.** Every frame shown, playing or not, is a paused seek; a frame
shown exact is skipped by the seek (E1) and drawn exact on the canvas. The reader sees exact frames exact in every movement;
the smoothness of play depends on whether each seek lands within a period.

**W. No player: one painter for every movement, as today.** The view is decoded by WebCodecs, asking for the phone's hardware,
kept in our frame store and painted by our painter; an exact frame takes the view's place in the store. Playing, scrolling,
jumping and paused all show a frame asked exact as exact, with no cover and no swap between painters. Today's rules hold as
written (§2's left column), so none of E1–E7 exists.

### 5.2 The rules each needs

E1–E7 in one sentence each (§3 has them whole): **E1**, the player is never moved onto a frame shown exact, so it cannot paint
its view while paused; **E2**, the canvas is opaque, covers the whole box and is lifted only by the player's own callback for the
frame under the hand, after it was drawn with that frame; **E3**, the frame of a paused callback is its time mapped to a frame,
the end naming the last; **E4**, the exact claim is made only while paused, and a press during play pauses first; **E5**, the
player never leaves the page's box (no Picture-in-Picture, no full screen of its own), and if it does the claim ends; **E6**, a
pause or a paused seek the page did not start (the clip's end, a media key, the menu) is settled like a press; **E7**, the page's
own load is covered before it starts, since it moves the player to frame 0 with no event. **The colour condition**: the view's
grey must be coded limited range, or full range with its colour written (a colour description, or in Chromium a full-range `colr`
box), and 4:2:0 for Firefox, else the swap is up to 22 codes in Chromium and nothing plays in Firefox
([`element-colour-match.md`](../video-containers/evidence/element-colour-match.md) §5.6, **measured**, headless, software).

| | A | C | D | W |
| --- | --- | --- | --- | --- |
| E1–E7 | all | all, until the switch | E1–E3, E5–E7; E4's press is ours, play being ours | none |
| colour condition | yes | yes, until the switch | yes | the range given to the decoder (`config.colorSpace`): exact for full-range neutral grey on one phone at 256² (**measured**, `us-element.md` §2) |
| Amendment 13 ("a frame asked exact has one picture") | while paused only: changed for the element, the owner's | whole | whole | whole |

### 5.3 Decode work a movement (decodes of the view; the exact frame's one HTJ2K decode is the same in all four)

| movement | A | C | D | W |
| --- | --- | --- | --- | --- |
| play, a frame shown | 1, the player's | as A, then W | a seek a frame: (k − key + 1) + the read-ahead; G 8 forward: 9.3 Chromium, 4.6 Firefox (**measured**, the counts) | 1, once; the loop's later passes 0, from the store |
| a step, paused | (k − key + 1) + the read-ahead: G 1, 5.8 Chromium, 1.0 Firefox; G 8, 9.3 and 4.6; G 16, 13.4 and 8.6 (means, forward, **measured**) | as A, then W | as A | 0 once the frame is in the store (the window) |
| a step onto a frame shown exact | 0 (E1: the player stays) | as A, then W | 0 | 0 |
| a jump | as a step, same counts | as A, then W | as A | 0 once in, else k − key + 1 to the picture, from the group's key frame, and the group's rest after it, the whole group landing in the store (today's rule, `client/README.md` §Groups at `d6244315a`; corrected 2026-12-07, *was* "1 from the key frame's decode") |

What that costs in time (**derived**, `element-step.md` §3.2, serial decodes, an upper bound): at the clip's size in software a
paused step is 1–12 ms in either player; on a phone's hardware, borrowing the S23's 5.5–8.3 ms a decode at 256², 33–50 ms at G 1
and 74–112 ms at G 16 in Chromium. **For D that is play, between two bounds** (corrected 2026-12-07): of G 1's 6 decodes in
Chromium only the first is the frame shown; the other 5 are the read-ahead *after* it (`element-step.md` §3.1). So the frame's
own path at G 1 is 1 decode, 5.5–8.3 ms, inside a 31.25 ms period (**derived**, the same numbers), and the 6 serial decodes,
33–50 ms, are an upper bound that holds only if the read-ahead delays the next seek, which nobody has measured (the flush at a
seek, §3's `video_renderer_impl` Reset). Both borrow a 256² decode time, which understates the clip's 552 × 421. D's step on the
S23 lies between about 1 and 6 decodes' time: **undecided until protocol B's cell S** runs on the phone. In headless software D's
paused step reached the callback in about 15 ms (median, every G) and fits the period at G 1 and 8 (**measured**, ELEMENT-STEP
cell S). *Was*: "**For D that is play**: 33–50 ms a frame against a 31.25 ms period means D, in Chromium on that phone's
decoder, would not hold 32 a second even at G 1 (**derived**, a smaller size's decode time, so it understates the clip's
cost)."

### 5.4 Memory, the code, the phones

**Memory.** W keeps decoded view frames in the frame store (256 MiB, the window's): 552 × 421 = 232 392 bytes a frame, 4.9–6.5 MB
for `uscine_crc1`–`3`, about 135 MB for `usb_cine_long`'s 515 frames of 512² (**derived**, one byte a sample); and each frame
passes through a `copyTo` buffer of 929 568 bytes (RGBA) before the pack (**derived**). A, C (before its switch) and D keep only
coded bytes in the page and exact frames in the store; the player keeps its own few decoded frames (Chromium's read-ahead of 5,
Firefox's queue: §3's sources). Measured so far, headless and software only: W's draw (cell C's *copy*) grew Chrome's PSS by
81 MiB (71–92) over a 10 s cine (`us-element.md` §5.1's dry run); the player's memory is not measured (protocol B's cell M).

**The code.** W is not one word (corrected 2026-12-07). Changing only `prefer-software` to `prefer-hardware`
(`client/decode/av1-webcodecs.js` line 85 at `d6244315a`) would reach **no** hardware on the S23 and would move every device
off today's WebCodecs software path, because (each at `d6244315a`):

* the per-layout probe (`probe`, line 24) decodes a 16 × 16 unit (`av1-probe.js`) through the same `configure`; the S23's
  hardware decoder refuses 16 × 16 (`isConfigSupported` false, `OperationError`; its declared minimum is 96 × 96: **measured**,
  one S23, Chrome 157, `hardware.md` §19.1 on `claude/hardware-table`);
* a failed probe sends every frame to dav1d-WASM (`av1.js` `webcodecs`, line 40, and `decodeFrame`, lines 67–70), not to
  WebCodecs software: "A decode error closes a WebCodecs decoder with `EncodingError`. There is no fall-back to software inside
  it" (**source**, `hardware.md` §4.1), and "`prefer-hardware` on Android is MediaCodec or nothing" (**source**, `hardware.md`
  §12). So on a phone without AV1 hardware, "9.76 % of smartphone device usage had AV1 hardware decode in 2024 Q2"
  (**source**, `hardware.md` §7, a vendor's sample, its bias stated there), the clip would go from WebCodecs software to our
  slower WASM decoder (**derived**);
* past the probe, the frame the S23's hardware hands back is `RGBA` (**measured**, `hardware.md` §19), and `readFrame`'s
  `FORMATS` (line 162) has `RGBX` and `BGRX` but no `RGBA`, so it throws `format RGBA` and the frame is redone in dav1d-WASM
  (**derived**); where hardware hands back `NV12` (Chrome on Windows and Mac, Safari on Mac and iPhone: **source**,
  `hardware.md`'s table) `FORMATS` has no `NV12` either.

W's code as it must be (**theory**, nothing built): (1) `prefer-hardware` first and today's `prefer-software` kept as the
fall-back, a second `configure` when the first is refused or fails, since `no-preference` took software at 256 × 256 on the S23
(**measured**, `hardware.md` §19's table) and so is no substitute; (2) a probe unit the hardware takes, at least 96 × 96 on the
S23, in the clip's own form; (3) `RGBA` (and `BGRA`) read by `readFrame` as `RGBX` and `BGRX` are, through the existing
R = G = B check (`grey()`, line 214, already in the code: not an add) at full range; (4) `NV12` read from its Y plane with a
neutral-chroma check, or desktops and the iPhone stated out of W's hardware reach. And the 4:2:0 view form made the clips'
form: today it is the ingest's option `--grey8 420` (full range, mid-grey chroma, `087709f04`), whose default is `"400"`
(`ingest.py` `plan(..., grey8="400")`). A few lines and a probe unit, not one word; still the smallest of the four. *Was*: "W:
one word, `prefer-software` → `prefer-hardware` (…line 85 at `d6244315a`), the 4:2:0 view form the lossy ingest writes since
2026-12-06, and the R = Y check on the hardware's RGBA; nothing else changes."
A: the fragmenting into fMP4 (`lab/element/fmp4/fmp4.js`, 92 lines, provisional), the MSE source and the video element, and
§3's adds (one canvas, the callback handler, the paused map, seven listeners, the canvas's record); it removes the clip's view
frames from the store. C: all of A and all of today's path, plus a run-time switch between them, the only option with two play
paths. D: A's player and rules without its play, plus our clock driving `currentTime`.

**Which phones reach hardware.** Android Chrome: W, by `prefer-hardware`, which on Android is the device's MediaCodec or nothing
(**source**, `hardware.md` §12 on `claude/hardware-table`, Chromium's `video_decoder_broker.cc`); the player, 4:2:0 Main in
hardware where the phone has an AV1 decoder, 4:0:0 in software (**theory**, `us-element.md` §4). **The iPhone's route**: from the
A17 Pro (iPhone 15 Pro) both reach Apple's hardware decoder: Safari's player plays AV1 only with a hardware decoder, and WebKit
"Added support for WebCodecs AV1 when an AV1 hardware decoder is available" (**source**, Safari 17.5's notes, quoted in
`hardware.md` §4.3), giving 8-bit `NV12`, whose readback is untested; that holds for the player, and for W only once `readFrame` reads `NV12`
(above; corrected 2026-12-07). The player on an iPhone needs the Managed Media Source,
"only available when an AirPlay source alternative is present, or remote playback is explicitly disabled" (**source**, WebKit,
`us-element.md` §3). Before the A17 Pro neither reaches hardware: the player plays no AV1, and WebCodecs AV1 is software behind a
preview preference (**source**, `hardware.md` §4.3), so W falls back to today's dav1d in WASM and A has no view at all.
Firefox on Android: its player allows AV1 only in hardware (**source**, `element-colour-match.md` §5.1); its WebCodecs on
Android is not read here.

**What the phone protocols still owe** (none run): for W, protocol A (`us-element.md` §5: is `prefer-hardware` exact and on time
on a whole clip, L and V) and its cell C (the copies, CPU and memory a frame); for A, C and D, protocol B (§6: cells P, F, M and
S; S has only its headless dry run) and §5.5's phone colour cells of `element-colour-match.md`; for A alone, §4's "what would prove
it wrong" checks, headless first, then the one that needs a phone (E5); for the iPhone, an Apple device (none in the kit).

### 5.5 Recommendation (theory and derived; provisional until protocols A and B have run)

**W first, A as the element's form if W fails on the phone.** W keeps every exact rule whole with no new rule (Amendment 13
needs no change), one painter, the grey check, and steps from memory (0 decodes against 4.6–13.4 a step for the player at G 8–16);
it can reach the same hardware as the player on Android Chrome and, once it reads `NV12`, on the iPhone from the A17 Pro; its
code is hardware first with today's software decoder kept as the fall-back, an `RGBA` read, a probe unit the hardware takes, and
the ingest's `--grey8 420` made the clips' form (§5.4: a few lines, **theory**). *Was* (corrected 2026-12-07): "it reaches the
same hardware as the player on Android Chrome and on the iPhone from the A17 Pro, and it is one word of code plus a form the
ingest already writes." What it gives up against the player is the copies (the `copyTo` and the pack a frame) and the
engine's own clock; whether those cost the phone anything that matters is exactly protocol A's cell C. Among the element's
options A stays §4's choice: C keeps the rule at the price of two play paths, the only option that does, and D's play costs a seek a frame, whose time on a
phone's hardware decoder in Chromium lies between one decode (inside a period) and six (over it), undecided until protocol B's
cell S (§5.3, **derived**). *Was* (corrected 2026-12-07): "C keeps the rule at the price of two play paths, the only option that
does, and D's play costs a seek a frame, which a phone's hardware decoder in Chromium would not fit in a period." So A stays
the element's form ahead of D only provisionally: if cell S puts D's step inside the period, D keeps Amendment 13 whole on the
element at the price of A's player.

**What would change it.** Protocol A finds `prefer-hardware` not exact (V's R ≠ Y on neutral chroma) or over 1 % late on the
phone while protocol B finds the player in hardware without dropped frames: then A. Cell C finds W's copies costing the phone
clearly more CPU or memory than the player (cell M), beyond the A/A spread: then A, with the owner's word on Amendment 13. A
phone whose WebCodecs refuses AV1 in hardware where its player plays it (Firefox on Android, an iPhone's `NV12` readback failing):
the player there, A. A phone's hardware decoder whose single decode is far faster than the S23's 5.5–8.3 ms at 256²: D's play
becomes possible, and with it Amendment 13 whole on the element.

**For the owner, in plain words.** There are two ways to show an ultrasound clip with the phone's video chip: let the browser's
own video player do everything, or ask the browser for the chip's decoded frames and paint them ourselves as we do today. The
player cannot be told "do not show this frame", so every way of using it to keep an exact frame on screen needs seven extra rules
and a cover laid over it; even then, during play, a frame you asked to see exact flashes by as the compressed view (option A), or
we keep two players (C), or we drive the player one frame at a time (D), which makes it decode on average 13 frames, at most
21, for each one shown at a group of 16 in Chromium; only the first of them is the frame shown, so whether D is fast enough on a
phone is not known until the phone's step test. Painting the chip's frames ourselves (W) keeps every exact rule as it is today,
including the check that what is painted is right, and can reach the chip on the same phones; what it costs is one copy of each
frame, which the phone test already written measures. It is not one word of code: asked only for the chip, the browser has no
fallback, and our code today would refuse the chip's frames (a picture layout it does not read, a test frame too small for the
chip) and quietly decode the clip in our slower WebAssembly decoder, on the S23 and on every phone without the chip alike. Done
right it is a few lines: the chip first, today's software decoder as the fallback, the chip's layout read. So the recommendation
is W, and A if the phone shows W is not exact, is late, or costs much more than the player.

*Was* (corrected 2026-12-07): "…or we drive the player one frame at a time, which makes it decode up to 13 frames for each one
shown and is likely too slow on a phone (D). Painting the chip's frames ourselves (W) keeps everything as it is today, including
the check that what is painted is right, changes one word in the code, and reaches the chip on the same phones; what it costs is
one copy of each frame, which the phone test already written measures. So the recommendation is W, …"
