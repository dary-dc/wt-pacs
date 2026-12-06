state: done
started: 2026-12-06 12:06 UTC
heartbeat: 2026-12-06 12:08 UTC
by: Hb7K91mf
outputs: claude/us-element 419c88f01 (docs/design/us-element-exact.md corrected in place, docs/design/us-element.md two rows); docs/lines/codecs.md one entry here; no PR, no merge
## Resume
Done 2026-12-06 12:08 UTC. Nothing to resume. EXACT-SWAP-DESIGN-FIX-2-REVIEW is next (a session that wrote none of the design, its reviews or fixes).

## Result

Fixed on `claude/us-element` at `419c88f01` (from `8da0c7bb1`), `docs/design/us-element-exact.md`, by
`docs/queue/EXACT-SWAP-DESIGN-FIX-REVIEW.md` §Result; text only, nothing built or run. HTML's media page fetched 2026-12-06 by curl
(https://html.spec.whatwg.org/multipage/media.html); each new quote matched once as a string against its tag-stripped text.

1. **B3 → E6** (**derived**): on a `pause` or `seeking` the page did not start (the clip's stop, a media key, the context menu,
   E5's own pause, the clip's end without a loop), the canvas is drawn with the last picture and shown, label *AV1 view*; the frame
   is named; shown exact, the canvas draws it and stays, no seek (E1); else after a pause the page seeks to it and E2 uncovers on its
   callback, after a seek E2 uncovers on the first callback past it. One departure from the review's wording, with its reason: a
   `seeking`'s frame is the paused callback's, not `currentTime`'s, because HTML queues `seeking` before it sets the new position
   (quoted). The window from the engine's pause or seek to the handler is **theory**, unmeasured, a headless probe check.
2. §1's "While paused, the video presents nothing the page did not seek it to", the counter-case paragraph and §4's first "what would
   prove it wrong" restated; each *corrected 2026-12-06 (second)* with the old text kept as *Was*; a dated note at the top.
3. **M7**: E4 does not seek to a frame already shown exact; the canvas draws it and stays (the same branch as E6).
4. **Nit**: "the video's four attributes" now "settings (two attributes, one absent, one condition on the full screen)"; the
   listeners four; "these six"; the recommendation reads E1-E6. `us-element.md` §4's two exact rows moved to match.

Fixtures: none new; the evidence cited stays ELEMENT-STEP's and ELEMENT-COLOUR-MATCH's (headless Chromium 158 and Firefox 155,
software decode, synthetic or 256² clips, no phone). Recommendation A stands, **provisional** (Amendment 13 is the owner's).

**For the owner, in plain words.** The design kept the lossless picture right only when our page moved the video. Now any stop or
jump, from the play button, a keyboard or headset key, the browser's menu or our own rule, is handled the same way as your press:
the page covers the video with the last picture, works out which slice it stopped on, and either shows that slice's lossless
picture or uncovers the compressed one. Whether a browser can flash the compressed picture in the instant before our page reacts
is not measured; the probe checks it before a phone does. Nothing changes in what you would choose: option A, still provisional.
