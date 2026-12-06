state: done
started: 2026-12-06 13:07 UTC
heartbeat: 2026-12-06 13:10 UTC
by: mu76n9S3
outputs: claude/us-element 9680dcee0 (from 0feb9a93d): docs/design/us-element-exact.md corrected in place (a third dated note, §1's paused sentence, E2, E3, E6 rewritten with its Was, E7 added, the adds' count, the recommendation, §4's first "what would prove it wrong"); docs/design/us-element.md two exact rows; docs/lines/codecs.md one entry here; nothing built or run, nothing merged, no PR (the brief names none)
## Resume
Done 2026-12-06 13:10 UTC. Nothing to resume; EXACT-SWAP-DESIGN-FIX-3-REVIEW is due (blind, by a session that is not mu76n9S3).

## Result

By `docs/queue/EXACT-SWAP-DESIGN-FIX-2-REVIEW.md` §Result, on `us-element-exact.md` at `419c88f01`. HTML's media and canvas pages,
video-rvfc and MSE fetched 2026-12-06 13:07 UTC by curl, tags stripped, whitespace folded; every new quote found as a string
(one hit each, "Abort the overall resource selection algorithm" three, the same words). Nothing run; every rule is **derived** or
**theory**, labelled.

1. **B4 closed by E7**: the page's own load (`load()`, `src`, `srcObject`) resets the position to 0 with no `pause` or `seeking`
   (quoted); before the page starts one, the canvas is drawn with the frame under the hand and shown, the label *AV1 view* unless
   it shows an exact frame; at `loadedmetadata` the clip opens by E4/E6's branch (shown exact: the canvas stays, no seek; else a
   seek, frame 0 included, and E2). Before, not at `emptied`: the reset is in the load's own steps, `emptied` a later task.
   E2's count holds across a load: `presentedFrames` "MUST be monotonically increasing" (video-rvfc; engines unmeasured).
2. **When the element path loads** (said, as asked): an open, a reopen from the list, and after a decode error (MSE runs "the
   media data is corrupted steps", which end the resource: a new load); never on a reconnect (same `SourceBuffer`) nor on a
   `ManagedMediaSource` cleanup. A later re-dial that builds a new MediaSource is a load E7 already covers.
3. **M8**: E6's `seeking` branch acts only while `paused` is true; a loop's wrap (quoted) or a media key's seek during play is the play's.
4. **M9**: E3's map clamps a time at or past the last frame's interval to the last frame; E4 and E6 use the same map.
5. **M10**: E2 now draws the canvas from the paused video in the callback that hides it (HTML canvas: "the frame at the current
   playback position when the method with the argument is invoked"), so it always holds the frame the reader sees; a `pause`
   draws the named frame (exact, blank *not ready*, or the paused video's picture) before showing; a `seeking` shows the canvas as
   it stands and never draws from the video, which may already hold the frame sought.
6. **M11**: the seeking frame is the callback's because the seek runs "in parallel" and the official position moves at a stable
   state, so the handler may read either position; the old reason ("HTML queues the event before the position moves") is kept as *Was*.
7. Recommendation A stands, provisional, now with E1-E7; `us-element.md`'s §2 exact row and §4 row say seven rules.

**For the owner, in plain words.** When the page opens a clip, opens it again, or rebuilds the player after a decode error, the
browser jumps the video to its first slice without announcing a stop or a jump. If that first slice is one you made lossless
earlier, its compressed picture could show under a *Lossless* label. The design now treats its own loads like a jump: it covers the
video with the right picture before loading and opens on the slice under your hand. Three smaller points are fixed: a looping clip no
longer stutters at each wrap, a clip stopped at its very end names its last slice, and the cover always holds the picture you were
looking at. All of this is written design, nothing built or measured; the element probe checks the timing on a desktop first, then
a phone.
