state: done
started: 2026-12-06 11:17 UTC
heartbeat: 2026-12-06 11:19 UTC
by: QowxAEPB
outputs: claude/us-element 8da0c7bb1 (3751cd74f, 8da0c7bb1; from d9b39f25f): docs/design/us-element-exact.md corrected in place, docs/design/us-element.md two rows; docs/lines/codecs.md one entry here; no PR (the branch's rows are not merged); nothing built or run
## Resume
Done 2026-12-06 11:19 UTC. Next: EXACT-SWAP-DESIGN-FIX-REVIEW. Sources opened 2026-12-06 by curl and quoted verbatim: HTML media (playsinline, controls absent, the paused-not-available case), Picture-in-Picture (disablePictureInPicture, enterpictureinpicture), video-rvfc (v-sync, missed callbacks).

## Result

Text only, by `EXACT-SWAP-DESIGN-REVIEW.md` §Result; every change marked *corrected* or *added* in place, the replaced text kept as *Was*.
Evidence cited: ELEMENT-STEP and ELEMENT-COLOUR-MATCH (headless Chromium 158 and Firefox 155, software decode, one synthetic 552 x 420 clip of
64 frames and 256² fixtures, one container; no phone). Nothing run here. `scripts/check_links.py` 0 unresolved; the full gate not run (docs only).
- **B1**: E5: `playsinline`, `disablePictureInPicture`, no `controls`, never the full-screen element; the claim ends on `enterpictureinpicture` or a `fullscreenchange` naming the video. HTML and PiP quoted verbatim (**source**).
- **B2**: E4 rewritten: a press while playing pauses, seeks to the frame of `currentTime`, names it on the paused callback; play hides the canvas on `presentedFrames` alone. E3 **measured** exact paused (0 wrong of 6 876 moves a browser), not while playing (38-41/~1 044 Chromium, 466-470/~906 Firefox).
- M1 (back on the presented frame: hide at once), M2 (E1 a second guard, not needed for the claim), M3 (§1 and B with rvfc's v-sync quotes and the measured misses), M4 (D: ~15 ms a paused step, (G+1)/2 decodes a frame, **derived**), M5 (A's range condition), M6 (two rules sorted *changes*), N1 (reveal order), N2 (HTML's buffering case quoted whole).
- **Counter-case sought once more** (beyond the review): HTML lets a user agent play or seek a video with no `controls` (context menu, media keys); the page follows such a `play` as E4's play and such a `seeking` by E2. **Derived**, engines unmeasured.
- Recommendation unchanged: **A**, with E1-E5 and the colour condition, provisional (Amendment 13 is the owner's).

**For the owner, in plain words.** The design for keeping a lossless slice from ever being shown as its compressed view, when the browser's own video player draws the clip, now closes the review's two holes. First, the video must stay inside our page, under our lossless picture: we tell the browser no floating picture, no full screen of its own, no controls of its own, and since those are only hints, the moment the browser does it anyway the page stops claiming *lossless*. Second, pressing *lossless* while the clip plays now pauses, settles the video on a frame, and asks for that frame, because the tests showed the browser's report of which frame is on screen is exact when paused but often wrong while playing. I also found that the browser may let media keys play or move the video without our page asking; the page treats that like the reader's own play or step, which keeps the rule. The recommendation is the same, and still yours to accept: it changes "a lossless slice is always shown lossless" to "always while paused". Nothing here was run, and nothing on a phone.
