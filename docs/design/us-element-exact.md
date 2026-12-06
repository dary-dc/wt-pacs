# The exact frame on element playback

Which of the client's rules for a frame asked exact survive when a clip's view is played by the video element
([`us-element.md`](us-element.md), [glossary](../glossary.md) *element playback*), which change, and the smallest set that
keeps "a frame asked exact is shown exact" true while the clip is paused. Written 2026-12-06 by the queue row that asked it;
**nothing built or run**. Every line is labelled **source** (quoted, opened 2026-12-06), **derived** (from a rule or a
source, the steps given) or **theory** (expected, unmeasured). The rules are `docs/client/design.md` §Rules and
`client/README.md` §Optimal quality, exact on request, at `claude/release-2026-12-04` `abc59e2c7`; Amendments 12 and 13 are
the week's queue's (`claude/work-ledger:docs/queue-2026-11-30.md`).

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
* while seeking: "The video element represents the last frame of the video to have been rendered" (**source**, the same);
* what the page learns of it: a callback "fired the next time a frame is presented to the compositor", with `mediaTime`, "The
  media presentation timestamp (PTS) in seconds of the frame presented", and `presentedFrames`, "A count of the number of
  frames submitted for composition"; drawing "will be synchronized as a best effort", and "we might not get a callback for
  every frame" (**source**, https://wicg.github.io/video-rvfc/).

So the page knows which frame the video showed only after it showed it, and only at best effort (**derived**). While it plays,
a canvas cannot be put over one frame in time with a guarantee; while paused, the video presents nothing the page did not seek
it to.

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
| The button shows only where a press would do something | **changes**: a press while playing pauses first (E4) | which frame was pressed is known only once paused (§1) |
| The cache keeps the exact frame's coded bytes | **holds** | the downloader is unchanged |
| A pair is refused where it is stored; in the page its check holds the button | **holds** | the same |
| The exact frame's window and level at full depth, ours | **holds**; the view's are an 8-bit filter on the engine's RGB (`us-element.md` §2) | how far the two pictures differ at the switch is ELEMENT-COLOUR-MATCH's question, not a rule |
| The frame store holds decoded view frames and exact ones, 256 MiB | **changes**: on the element it holds exact frames only | the engine holds the view's (**derived**) |

## 3. The smallest set that keeps it true while paused

**E1. The video is never seeked to a frame shown exact.** Stepping onto one, the canvas draws its exact frame and the video
stays where it is, under the canvas; its exact frame not held yet, the last picture stays (the canvas, or the video's last
frame) until it is. So while paused the engine never presents the view of a frame shown exact (**derived**: paused, it presents
only the frame at the position the page sets, §1).

**E2. The canvas is opaque over the whole video box and is hidden only on the video's own callback for the frame under the
hand**: the first callback after the seek whose `presentedFrames` is above its value at the seek and whose `mediaTime` maps to
that frame, while that frame is still under the hand and not shown exact. A stale or a late callback then leaves the last picture
up, never the view of an exact frame (**derived**: by E1 the video only ever reaches frames not shown exact, but after a play it
may be parked on one, §4, and the count stops a stale callback from revealing it).

**E3. The frame index of a callback** is `mediaTime` mapped to the frame whose interval holds it. Whether that is frame-exact in
each engine is ELEMENT-STEP's cell S (`../video-containers/evidence/element-step.md`, results owed); E2 rests on it.

**E4. The exact claim is made only while paused.** A press while playing pauses, maps the paused position to a frame (E3) and
asks that one; play hides the canvas when the first callback past the paused frame comes, and the label reads *AV1 view* while
the video plays. A frame shown exact stays exact for every paused view of it.

What these four remove (**derived**): the decoded view frames in our store and the store's swap of a view frame for an exact
one; the exact series' want while playing. What they add: one canvas over the video, one callback handler, and a map from
`mediaTime` to a frame.

## 4. Open: what play shows of a frame asked exact

| option | what it keeps | what it costs (**theory**) | decides it |
| --- | --- | --- | --- |
| **A. Play shows the view of every frame**; exact while paused (§3) | Amendment 13 while paused; the element does the whole play | a reader sees an exact frame's view for one period (31.25 ms at 32 a second) each time the loop passes it | the owner: it changes Amendment 13 for the element; ELEMENT-COLOUR-MATCH says how visible the switch is |
| **B. Cover each exact frame during play by its callback** | nothing guaranteed | callbacks are best effort and may be missed (§1): the view can show anyway, and the canvas can be late onto the next frame | rejected on the source: it cannot keep the rule |
| **C. A clip with a frame asked exact plays through our path** (WebCodecs, our clock, as today) | Amendment 13 whole | two play paths switched at run time; the element's hardware decode lost for those clips | the owner, if A's switch is seen; ELEMENT-STEP and protocol B for what the element gives |
| **D. Play by seeks**: our clock sets `currentTime` frame by frame, skipping exact frames by E1 | Amendment 13 whole, one painter for exact | a seek decodes from the group's key frame, up to G − 1 more decodes a step; the element's own clock and smoothness given up | ELEMENT-STEP's cost of a step at G 1, 8, 16 |

**Recommendation: A**, with E1–E4. It is the smallest: it keeps every rule that carries the exact claim (check, block, label,
one picture while looked at) and gives up only the guarantee the engine cannot give, during motion, where the label already
claims nothing. C keeps the rule whole at the price of a second play path, D at the price of the element's clock; B cannot keep
it. **Provisional**: Amendment 13 is the owner's, and A changes it for element playback; ELEMENT-STEP (E3's mapping, D's cost)
and ELEMENT-COLOUR-MATCH (how far the view is from the exact frame at the switch) can each move it.

**What would prove it wrong.** A paused video presenting a frame the page did not seek it to (E1 fails: an engine re-presenting
after a buffer cleanup, `ManagedMediaSource`'s "active buffered media cleanup", `us-element.md` §3); a callback whose `mediaTime`
maps to the wrong frame (E3 fails); a canvas that leaves any pixel of the video box uncovered during a resize (E2 fails). Each
is a check the element probe can run headless before the phone.

**Not covered here**: the label of an exact frame of a lossy-sourced clip (997 of 1 000 archive clips, `claude/work-ledger:
docs/queue/V0-INVENTORY.md` §3); colour clips, which have no view today.
