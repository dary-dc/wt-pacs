state: done
started: 2026-12-04 13:36 UTC
heartbeat: 2026-12-04 13:43 UTC
by: 5uX1WVRd
outputs: claude/phone-screen-build 9cd7985f6 (the CSS, client/viewer/index.html alone) and 9f00e5b38 (its line doc); screenshots and their script in docs/queue/PHONE-SCREEN-LOOK/ on this branch; no PR, nothing merged
## Result

CSS only, every rule under `body.tap` (touch screens), on top of PHONE-SCREEN-BUILD at bba584837 and 7e97b55c2. Items 1 to 5 of the brief:

1. One button style: dark translucent (#0008), a thin light edge, light 13 px text centred both ways, 44 px high, at least 44 px wide, pressed state (lighter) and focus ring (2 px light blue); *lossless* keeps a blue fill (the quality label's lossless colour).
2. The usual four (cine, lossless, full screen, the finger's mode) are one even row (they share the row's width) at 360 x 740 and wider; the way back to the list is a button like them, at the start of the next row in portrait and on the same row in landscape; the report and *send* are quiet (no edge, grey 12 px text) and sit beside it, no longer pushed to the right on their own.
3. The slider: a 4 px translucent track with a dark hairline, a 22 px white round thumb with a dark ring, so it shows over black and over white; its box (the touch area) is unchanged, 2em.
4. The status line: 12 px grey, one line, cut with an ellipsis; tapping it still unfolds it as before. The slice's number: white with a soft shadow on a small translucent backing (#0007) no larger than its text.
5. The panel fades in over 150 ms (none under prefers-reduced-motion) and goes at once. Why not a fade out: a fade out leaves the buttons pressable while it goes, and the page sets `tap` after the bar is first drawn, so a fade out also flashed the panel for 150 ms at every load and failed `check.mjs --phones` ("shown before any tap") in 28 of 28 cases (*measured*, headless Chromium). A paired series' hidden *lossless* no longer keeps an empty slot in the panel (it is over the picture, so nothing moves).

Checks (*measured*, headless Chromium with SwiftShader, emulated touch, the gate's 3-frame 16-bit grey series, loopback): `check.mjs --phones` passes (320 to 430 px portrait, 740 x 360, 915 x 412, strip off and on: every control 40 px or more and reachable, the picture's box unmoved, a scroll and a pinch leave the panel, full screen from it, turned); `--strip` passes in its three arms; `finger-check.mjs` ok; the viewer's unit tests pass; the comment budget ok. The desktop: every element's box at 1280 x 800 without touch identical before and after (25 elements, `shots.mjs --boxes`). Gate not run: the review's, as the brief says.

Screenshots, taken after the first picture is painted (the slice's number without its missing mark): `<w>x<h>-<grey|bright>-<hidden|tapped|shown>.png` at 360 x 740, 412 x 915, 915 x 412. *bright* is the same frames under a window (centre 2000, width 4000) that whites them out, zoomed in four steps so white lies under the number, the slider and the panel. *shown* unhides the list link, *lossless*, the finger's mode, *send* and full screen as the page would (the fixture has one series, no exact pair, no host keeping reports). Fixture limits: one synthetic grey disc, three frames; no real phone, no real DBT or ultrasound picture, Chromium only (the Firefox slider rules are written, not seen); fonts are the container's.

For the owner, in plain words: before, the panel's buttons were the browser's default white blocks, of different sizes, with some labels stuck to the top, the report button alone at the right of its own row, and a thick white slider over the picture's edge. Now every button is the same dark see-through block with a thin light outline and its label in the middle; the four you use most (play, lossless, full screen, what one finger does) sit side by side in one row and share it evenly; the way back to the list looks the same; the report and its *send* box are plain grey text, there if wanted but not competing. The slider is a thin line with a round handle you can see on a dark or a bright picture. The slice number top left stays readable on white because it sits on a small dark patch with a soft shadow. The panel fades in quickly and disappears at once when you tap again; it does not fade out, because a fading panel would still take presses and would flash on screen every time the page opens. Nothing about how the page behaves changed, and the desktop page is the same to the pixel.

## Resume
Done. The review (PHONE-SCREEN-BUILD-REVIEW) reads 9cd7985f6 with the build; the gate --quick is its.
