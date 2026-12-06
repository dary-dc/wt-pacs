state: done
started: 2026-12-06 12:28 UTC
heartbeat: 2026-12-06 12:31 UTC
by: NHi1Bxps
outputs: findings here; two rows appended (EXACT-SWAP-DESIGN-FIX-3, -FIX-3-REVIEW) with their briefs; docs/lines/codecs.md one entry; nothing merged, nothing on claude/us-element
## Resume
Done 2026-12-06 12:31 UTC. Nothing to resume. Blocker B4 open: EXACT-SWAP-DESIGN-FIX-3 carries it.

## Result

Reviewed blind (this session wrote none of the design, its reviews or fixes): `claude/us-element:docs/design/us-element-exact.md`
at `419c88f01` (the fix `8da0c7bb1..419c88f01`), against `docs/queue/EXACT-SWAP-DESIGN-FIX-REVIEW.md` §Result. HTML's media page
fetched 2026-12-06 12:28 UTC by curl (https://html.spec.whatwg.org/multipage/media.html), tags stripped, whitespace folded; every
new quote of the fix found once as a string. Nothing run but that match; every finding is **derived** from the quotes or **theory**.

Checks that hold:
1. **Nothing else changed**: the fix touches `us-element-exact.md` (a dated note, §1's paused sentence, E4's M7 clause, the
   counter-case paragraph, E6, the adds' count, the recommendation's E1-E6, §4's first "what would prove it wrong") and two rows of
   `us-element.md` (§3's exact-frame row, §4's open question's row), each marked *corrected* with the old text as *Was*.
2. **B3 closed**: E6 covers a `pause` or `seeking` the page did not start (the clip's stop, a media key, the context menu, E5's own
   pause, the end without a loop): cover, name, keep the exact frame with no seek, else seek and uncover by E2. Its three HTML quotes
   are verbatim; the handler's window is labelled **theory** and sent to the probe.
3. **M7 closed**: E4 does not seek to a frame already shown exact; the canvas draws it and stays. **Nit closed** ("settings").

**B4 (blocker: a load moves the video with no `pause` and no `seeking`).** HTML's load algorithm, run by `load()`, a new `src` or a
MediaSource detached and attached again: "If the paused attribute is false: Set the paused attribute to true. [...] If seeking is
true, set it to false. Set the current playback position to 0. Set the official playback position to 0." It fires `emptied`,
`abort` and `timeupdate`, never `pause` or `seeking` (**source**, quoted as the tag-stripped text reads). Once data is back, "When
the video element is paused, the current playback position is the first frame of video, and the element's show poster flag is set"
and "The video element represents its poster frame, if any, or else the first frame of the video." (**source**). So an open, a reopen or
a source reset (a re-dial that builds a new MediaSource, say) presents frame 0's view, whatever is under the hand and whatever E6
watches; if frame 0 is shown exact (the cache keeps exact frames, so a reopened clip can hold it), its view is up while paused and,
since `quality` reads the frame under the hand from the store, the label can read *✓ Lossless* over it (**derived**). Fix: the
page's own load is a move like a seek: the canvas drawn and shown before it (or at `emptied`), the clip opened on the frame under
the hand by E4/E6's branch (shown exact: the canvas draws it and stays; else seek and E2), and §4's "what would prove it wrong" names
the load. The design does not say today whether the element path ever resets its source; say it.

**M8 (a loop's wrap is a seek the page did not start).** "If the media element has a loop attribute specified, then seek to the
earliest possible position of the media resource and return." (**source**). As written, E6 then covers the play with the last
picture at every wrap and names the frame from a callback while playing, which E3 does not trust (**derived**). Nothing needs
settling while the video plays (option A shows the view, label *AV1 view*), so E6's `seeking` branch should act only while `paused`
is true; a media key's seek during play is then the play's. Not a hole in the claim, a stutter and a wrong frame under the hand.

**M9 (the end).** A clip ended without a loop pauses with `currentTime` at the end, which no frame's interval holds under E3's map
(the frame "whose interval holds it"), so E6 names no frame; E2 then waits for a callback that never matches and the canvas stays
on the last picture (**derived**). Clamp to the last frame.

**M10 (E6's "last picture").** During play the canvas is hidden and holds an older slice; E2's reveal order forbids showing it. Say
what is drawn: after a `pause`, the frame is named at once from `currentTime`, so the canvas is drawn with it (its exact frame, or
the video's own frame) before it is shown, in the same task; after a `seeking` while paused (M8), the canvas already shows, or the
video presents, the paused frame the reader saw.

**M11 (the reason for a seeking's frame).** The seek's steps run "in parallel", after "Set the seeking IDL attribute to true", and
"Any time the user agent provides a stable state, the official playback position must be set to the current playback position"
(**source**): the event is a task, so by the time the handler runs `currentTime` may already read the new position. That HTML
"queues the event before the position moves" does not show the handler reads the old one. The choice (the paused callback's frame)
stands, being measured exact (E3) whichever `currentTime` reads; restate the reason.

**Counter-cases sought (the brief's three).** Ended clip: M9. Rate change: `ratechange` moves no position; paused, nothing is
presented; playing, option A shows the view anyway; no hole (**derived**). Source reset: B4.

Recommendation A still stands, provisional; B4 adds one guarded move (the page's load), M8 narrows E6; no choice moves.

**For the owner, in plain words.** The second fix does what was asked: any stop or jump, whoever makes it, is now covered and
settled before the lossless picture is shown or uncovered, and its quotes are exact. One more hole: when the page (re)loads a clip,
the browser resets it to its first slice without the stop or jump events the design listens to. If that first slice is one you
made lossless earlier (the cache keeps it), the compressed picture would show while the label could say *Lossless*. The repair is
the same as before: treat a load like a jump. Three smaller points: a looping clip's wrap counts as a jump and would make the cine
stutter, so the rule should act only while paused; a clip stopped at its very end needs its last slice named; and the fix should
say what picture covers the video for that instant. Nothing here ran; no phone.
