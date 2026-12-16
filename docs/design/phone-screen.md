# The phone's screen, around the picture

**Option A is built** (§4 A; what stands is [`../../client/README.md`](../../client/README.md) §The viewer, *A touch screen's page*);
the rest is a design. Row PHONE-SCREEN of `claude/work-ledger:docs/queue-2026-11-30.md`, written
2026-12-04 from `claude/release-2026-12-03` at `1d02a7188` (Amendment 16). Labels: **measured** (on the page, with
its fixture), **derived** (arithmetic on measured or stated numbers), **source** (quoted verbatim, with its link),
**theory** (reasoned, not tried).
Corrected 2026-12-04 after its review: the tap defined by the largest distance from where it landed (§3), the
number and the mark placed together, the live strip, `#counts` and `#ask` placed, A's scope and its cost in
landscape (§4), the trial recounted (§7).

## 1. The question

The owner's hand on one Android phone, 2026-12-03 (`claude/phone-tour:docs/phone-rows/raw/finger-2026-12-03/`): the
scroll never felt stuck, a pinch changed no slice, and the bar under the picture is what bothers. In the owner's words,
the picture "IMO should always have" the height the bar takes, "because screen is already small enough to keep
cutting"; "buttons could be allowed to appear on touch only or something like that in order to have more screen for
the image". The same run's answers (`answers.json`): the window and level button was found and understood, "but I was
expecting three fingers because I thought we decided that"; "zoom on the image area zooms the image, and in the
buttons area in the web app zooms the page".

So: what must always be seen, what may come and go and what brings it, controls over the picture against a bar that
pushes it, and the gestures whole. **The picture never moves or changes size because a control does** (the brief).

## 2. Today, measured

The release's page (`client/viewer/index.html` at `1d02a7188`), served as files with no series, its status line set to
a typical `frame 48 of 96 · …`, in headless Chromium with touch, at 1 CSS px a device px; the bar's height and the
canvas's are read from the page (**measured**, 2026-12-04; the browser's own address bar is not in these viewports).

| viewport (CSS px) | bar, usual controls | bar, every control shown | the canvas, every control shown |
| --- | --- | --- | --- |
| 360 × 740 portrait | 54 px (7.3 %) | 82 px (11.1 %): three rows | 360 × 658 (derived) |
| 412 × 915 portrait | 54 px (5.9 %) | 78 px (8.5 %): three rows | 412 × 837 (derived) |
| 740 × 360 landscape | 29 px (8.1 %) | 29 px (8.1 %): one row | 740 × 331 (derived) |
| 915 × 412 landscape | 29 px (7.0 %) | 29 px (7.0 %): one row | 915 × 383 (derived) |

*Usual* is the cine button, the finger button (shown on every touch screen: `touchOn` sets it visible when
`maxTouchPoints > 0`), the status line and the report button; with the finger button the bar is still 54 px at
360 × 740 (**measured** by the review, 2026-12-04). *Every control* adds the way back to the list, *lossless* and
*send*. The canvas column is the viewport less the bar (**derived**): in a page with no series `viewer.js` never sets
`--bar`, and the canvas measured 711 px tall at 360 × 740 whatever the bar. The slice's number is in the bar's status line (`frame 48 of 96`), so the
bar cannot go without it moving somewhere else.

**What the bar costs the picture** (**derived**, the paint fits the frame whole in the canvas,
`client/paint/paint-worker.js` `Math.min(width / dw, height / dh)`): `dbts_b1`'s slices are 2560 × 3328, taller than
wide; `us_liver`'s frames 760 × 421, wider than tall (`docs/FIXTURES.md`).

| viewport | `dbts_b1` fitted, with the bar → without | `us_liver` fitted, with the bar → without |
| --- | --- | --- |
| 360 × 740 portrait | 360 × 468 → 360 × 468: **nothing** (the width binds) | 360 × 199 → the same: nothing |
| 412 × 915 portrait | 412 × 536 → the same: nothing | 412 × 228 → the same: nothing |
| 740 × 360 landscape | 255 × 331 → 277 × 360: **+8.8 %** a side | 597 × 331 → 650 × 360: +8.8 % |
| 915 × 412 landscape | 295 × 383 → 317 × 412: **+7.6 %** a side | 754 × 383 → 811 × 412: +7.6 % |

So at the fitted size the bar costs the picture nothing in portrait, where black bands lie above and below it
(190 px of them at 360 × 740), and 8 to 9 % of its height in landscape. **Zoomed in**, the picture fills the canvas,
and the bar costs what it covers: 11 % of a 360 × 740 screen's height with every control, 8 % in landscape. The
owner's complaint holds where a reader looks closely, which is where it matters.

## 3. What must always be seen, what may come and go

**Always** (each is a fact about the picture now on screen; hiding one would let the reader misread the picture):

* **The slice's number**, `48 / 96`, today inside the status line: moved to the top-left corner over the picture,
  where `#mark` sits today. `#mark` (*NOT EXACT*, *no digest*, the level mark) moves directly under the number, and
  `#telemetry` under the mark; the three stack in that order at fixed places, so none moves when another appears
  (drawn in A, B and C).
* **What the picture is**: the quality label (*AV1 view*, *✓ Lossless*, *Lossless check failed*), and *NOT EXACT* or
  *no digest* where they apply (`#quality`, top right; `#mark`, under the number, above).
* **A slice missing**: the slice asked is not the one painted, because its picture has not arrived (the hand outran the
  download; `claude/window-v1:docs/design/window.md`). Today nothing says so but the strip, off by default. The
  number then reads the slice asked with a mark, `48 / 96 ·  …`, until its picture is painted (**theory**: the
  controller's `shown` event names the painted slice, the hand's target is the page's; the mark is their difference).
* **What one finger does**, where it does not scroll: the finger button's state (`finger: window`), as a small label,
  since a drag would otherwise do something the reader does not expect.

**May come and go**: the cine button, *lossless*, the finger button, the way back to the list, full screen
(`claude/full-screen`), the report and *send*, the status line's detail. Each is one press away, none a fact about the
picture. The slider stays (§6).

**What brings them** (**theory**, from the platform's numbers below): **a tap on the picture**, which today does
nothing there. **A tap** is a touch that meets all four, checked at the lift:

1. one finger, and no second finger came down while it was down;
2. the **largest distance from where it landed, in any direction**, stayed under 8 CSS px for the whole touch (not its
   distance at the lift);
3. it **stepped no slice** (no `show` from the scroll while it was down);
4. it lifted **within 400 ms** of landing.

Whatever else one finger does is not a tap, so:

* **down and back** (8 px down, 8 px up, lifting where it landed): it went 8 px from where it landed and stepped two
  slices; not a tap, the controls do not change.
* **a sideways swipe** of 8 px or more: it scrolls nothing today (the scroll reads vertical travel alone) and is not a
  tap either; it does nothing.
* **a push past an end** (down at the last slice, up at the first) of 8 px or more: it steps nothing (`past` drops the
  carry) and is not a tap; it does nothing. One of under 8 px is a tap, unless it then comes back far enough to step a slice.
* **a hold** over 400 ms that never went 8 px: not a tap, nothing (left for later).

Why these numbers:

* 8 CSS px is the scroll's own step (`touch.js` `SLICE_PX`) and Android's touch slop (8 dp). CSS px equal dp where
  Chrome's device pixel ratio is the screen's density (**theory**; the page's zoom is off, §5). Condition 2 implies
  condition 3 except after a push past an end, where the dropped carry lets a step come within 8 px of the landing
  (at the last slice, 5 px down then back to 3 px above the landing steps one slice back); that is why 3 is checked. Nothing
  waits to tell a tap from a scroll: the scroll starts at its first step as today and the tap is known at the lift.
* 400 ms is Android's long-press time.
* No double tap: waiting for a second tap would delay every single one by Android's 300 ms double-tap time (§8).
* In window mode the same test holds; a level drag has no dead zone today, so a tap there may have nudged window and
  level by under 8 px of travel, which the tap keeps (**theory**).

The controls then **stay until the next tap on the picture, or 5 s after the last touch on them**; a touch on a
control restarts the 5 s, as Android's own video player's controls (`DEFAULT_SHOW_TIMEOUT_MS = 5000`, §8). A scroll or a pinch neither shows nor hides them. In slice mode a finger
landing pauses cine, as today, so a tap during cine stops it and shows the ▶ that resumes it; in window mode
`pointerdown` starts the level drag and does not pause, so a tap there shows the controls with cine still running.

## 4. Over the picture or pushing it

A bar that pushes the picture and comes and goes would move and resize the picture each time: ruled out by the brief.
That leaves controls that are always there and push the picture once, for good (a fixed bar), or controls that lie
over the picture and never push it. Three shapes, each drawn at 360 × 740, 412 × 915 and both landscapes (the grey
shape is `dbts_b1`'s fitted slice; the dashed line marks what comes and goes):

**Today** for reference: [phone-screen-now.svg](phone-screen/phone-screen-now.svg).

### A. The picture takes the screen; the controls lie over it after a tap

![A](phone-screen/phone-screen-a.svg)

**On touch screens only.** The page chooses A once at load where the primary pointer is coarse
(`matchMedia("(pointer: coarse)")`, a phone or tablet; a laptop with a touch screen keeps a fine primary pointer), so
nothing moves later. A desktop has no tap to bring the controls and keeps today's bar unchanged (**theory**).

The canvas is the whole screen inside the safe area. Always over it: the number top left with `#mark` under it, the
quality label top right, the slider on the right edge. A tap brings a translucent panel over the bottom: the status line folded to one row,
then one row of controls (as built: `←`, `▶`, *lossless*, full screen, what a finger does; *report* under them), each 40 px or more to touch; the
less-used (*send*, the status line whole) behind a tap on the status line, as today's unfold.

Where today's other pieces go (Amendment 12: the strip "covers no picture"):

* **The live strip** (`?strip=1`): a fixed 8 px line along the screen's bottom edge, the canvas above it, set once at
  load from the URL as `viewer.js` does today (`body.strip`), so nothing moves. The panel, when shown, sits directly
  above the strip and never covers it.
* **`#counts`** (the strip's counts, today inside the bar): designed for the panel's status row; **built otherwise** 2026-12-04, always seen
  with the strip, above its line on as many 20 px lines as it wraps to (two at 320 px; corrected 2026-12-05, a second line had
  covered the panel's foot), out of the picture: the owner, with the phone in hand, wanted them "always visible once the
  line is visible".
* **`#ask`** (the report's question, today placed from `--bar`): centred over the picture at a fixed distance from the
  bottom, above where the panel shows (64 px, plus the strip's 8 when on, plus 0.6 em), so the panel's coming and going
  never moves or covers it.

* Gains: at the fitted size in portrait the panel lies over the black band and covers nothing; zoomed, the picture has
  the whole screen until the reader asks for a control. The most screen for the picture of the three.
* In landscape the fitted slice spans the screen's height, so while shown the 64 px panel covers the slice's bottom
  18 % at 740 × 360 (64/360) and 16 % at 915 × 412 (64/412) (**derived**). This does not change the order: it is paid
  only while the controls are shown, where B's line costs 8 % there always.
* Costs: cine and *lossless* are two presses, not one; a hidden control must be found (the first visit says "tap the
  picture for its controls" once, 3 s, kept in `localStorage`); while shown, the panel covers 64 px of a zoomed picture.
* Build (**theory**, size): the bar's CSS becomes an overlay with a hidden class; `touch.js` gains the tap (about
  25 lines with its test, the four conditions of §3); the number moves out of the status line; what hangs on `--bar`
  today takes fixed values (§7).

### B. One fixed line of 32 px that never wraps; the rest behind ⋯

![B](phone-screen/phone-screen-b.svg)

A single row the same height at every width and in both orientations: `▶`, *lossless*, `W/L`, `⋯`, and the
received count; `⋯` opens a sheet over the picture with the rest. The number and the label over the picture as in A.

* Gains: every frequent control is one press and always visible; the picture's size is fixed once and never changes;
  nothing covers the picture but the sheet, on request.
* Costs: 32 px always (4.3 % of 740, 7.8 % of a 412 px landscape height): less than today's 54 to 82 px in portrait,
  3 px more than today's 29 px in landscape. It keeps a bar, which is what the owner asked to lose.

### C. Round buttons over the picture's edge, always shown

![C](phone-screen/phone-screen-c.svg)

No bar: six round translucent buttons along the bottom edge in portrait and the left edge in landscape, where the
letterbox lies for both fixtures at the fitted size. The number with `#mark` under it top left, as in A; the strip
(`?strip=1`) a fixed 8 px line along the bottom edge, the canvas and the buttons above it; `#counts` behind `⋯`;
`#ask` centred above the button row at a fixed place.

* Gains: one press for everything, no tap to learn, the whole screen for the canvas.
* Costs: zoomed, they always cover the picture's edge; icons alone must be learned (`L`, `W/L`); the row moves from
  bottom to side on rotation, and at 320 px six 40 px buttons fill the width.

## 5. The gestures, whole

| fingers | on the picture | on a control or the panel |
| --- | --- | --- |
| one, moving | scrolls the slices (today), or window and level with `W/L` on | nothing: no page scroll, no page zoom |
| one, a tap | shows or hides the controls (§3) | presses the control |
| two | pinch zooms, drag pans (today) | nothing (today: zooms the whole page) |
| three | window and level, or nothing: §6 | nothing |

**The page's zoom.** A pinch that starts on the bar zooms the page because only the canvas says `touch-action: none`
(`index.html`); the page's viewport allows zoom. No gesture on the viewer should do that: the controls and the page get
`touch-action: none` as well (taps still press), which stops a pinch begun on them in Chrome (§8, MDN). The viewport's
`user-scalable=no` is not the fix: browsers may ignore it (§8).

## 6. Window and level by three fingers, or the button

The owner's rule (12-04 01:55): where Android phones take three fingers for a screenshot, the button stays as it is,
"it's not bad". The makers' own pages (**source**, §8, read 2026-12-04):

| maker | a three-finger gesture of the system | on out of the box? |
| --- | --- | --- |
| Google (Pixel, stock Android) | none found; the screenshot is the buttons, Overview or voice | — |
| Samsung | none; its gesture is a palm swipe, "Tap Palm swipe to capture, and then tap the switch." | — |
| vivo | "Swipe down with three fingers to take a quick screenshot." | **yes**: the manual says how "to disable this feature" |
| Xiaomi | "Slide three fingers down to take a screenshot." | a switch: "When you enable the feature, …" |
| OnePlus | "3-finger swipe down: Screenshot." and "3-finger touch and hold: Take a partial or scrolling screenshot." | a switch; default not stated |
| OPPO | "Swipe down with three fingers to quickly take a screenshot."; "Swipe up with 3 fingers to enter the split-screen mode." | a switch; default not stated |
| Motorola | "Touch & hold three fingers on the screen." "(If this doesn't work, turn Three-finger screenshot on.)" | a switch; default not stated |
| Huawei | "Swipe down from the middle of the screen with three fingers to take the screenshot." | a switch; default not stated |
| Apple (iPhone) | "Undo the last edit: Swipe left with three fingers, then tap [button] or Undo at the top of the screen."; "Redo the last edit: Swipe right with three fingers, then tap [button] or Redo at the top of the screen."; also "Copy: Pinch closed with three fingers." | yes, always |

Not found on an official page: realme, Honor's phones, Nothing. What a page receives when the system takes the
fingers is not documented: the Pointer Events spec lets the browser cancel the touches, and the page would then see
`pointercancel` mid-drag (`touch.js` already stops there).

**Verdict, by the owner's rule: the button stays.** At least one maker takes a three-finger swipe down out of the box
(vivo), five more offer it as a setting a reader may have turned on, and on a phone that takes it a downward drag for
level would take a screenshot instead. A gesture that works on some phones and photographs the screen on others is
worse than a button that works on all. Three fingers are not added beside it either: the same phones would misfire.
What a desktop viewer does differs because its screen is not a phone's: RadiAnt's three fingers are on Windows touch
screens (`claude/slice-touch:docs/reviews/slice-touch.md` P2). In option A the button moves into the panel, and a
small `W/L` label stays over the picture while it is on (§3).

## 7. Recommendation, and the smallest thing to try by hand

**Option A**, with two changes that hold whatever is chosen:

1. **No gesture zooms the page**: `touch-action: none` on the page, not only the canvas. Today a pinch on the bar zooms
   the whole page (the owner's answer). Taps still press buttons.
2. **The slice's number leaves the status line** for a corner over the picture, with the *missing* mark (§3).

Why A over B and C (**theory**, until a hand has tried it): it is the only one that gives the picture the whole
screen when the reader looks closely (zoomed), which is where the bar costs; in portrait at the fitted size its panel
lies over black and costs nothing even when shown. B keeps a bar, which is what the owner asked to lose; C covers a
zoomed picture's edge all the time. A's cost, two presses for cine and *lossless* and a hidden control to discover, is
the video player's, which readers know; the slider and the labels that matter stay without a tap.

What decides it: a hand on the phone. **The smallest thing to try** (not built): A behind a URL switch
(`?controls=tap`) on a branch from the release, about 70 lines (**theory**, not counted from a build): the panel's
CSS, the tap in `touch.js` with its test, the number and the mark in the corner, the `touch-action` line, and what
hangs on `--bar` today and takes fixed values under A (the canvas's inset and its `body.strip` twin, `#strip`,
`#slice` and `#ask`'s bottoms, and the `ResizeObserver` in `viewer.js` that sets `--bar`, which A's switch skips), then on the owner's phone, portrait and landscape, with
`dbts_b1`: zoom in, scroll, tap for the controls, start cine, press *lossless*, let the panel go by itself. Three
questions: was a control ever hard to find, did a tap ever scroll a slice (or a scroll show the panel), does 5 s feel
too short or too long. FULL-SCREEN (`claude/full-screen`) adds the browser's own bars to what the picture gains, and
its button would sit in A's panel.

## 8. Sources

Read 2026-12-04; quotes are verbatim as served. Pages read through a fetch tool that extracts text may differ in
spacing; the PDFs and the Android source were searched as text.

* Android `ViewConfiguration.java` (AOSP, `main`): "Distance a touch can wander before we think the user is scrolling
  in dips." `TOUCH_SLOP = 8`; `TAP_TIMEOUT = 100`; `DOUBLE_TAP_TIMEOUT = 300`; `DEFAULT_LONG_PRESS_TIMEOUT = 400`;
  the device's value is `config_viewConfigurationTouchSlop`, `8dp`, which makers may override.
  https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/java/android/view/ViewConfiguration.java
* Pointer Events 3: tap and double-tap "methods for determining a tap or double-tap gesture are out of scope"; the
  browser may cancel when "The user attempts to interact using more simultaneous pointer inputs than the device
  supports." https://www.w3.org/TR/pointerevents3/
* MDN, `touch-action`: "When a gesture is started, the browser intersects the `touch-action` values of the touched
  element and its ancestors, up to the one that implements the gesture"; `none`: "Disable browser handling of all
  panning and zooming gestures." https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action
* WebKit, iOS 10: "Now, we ignore the `user-scalable`, `min-scale` and `max-scale` settings."
  https://webkit.org/blog/7367/new-interaction-behaviors-in-ios-10/ ; Chrome on Android: "To zoom in on pages that
  prevent zoom, turn on Force enable zoom." https://support.google.com/accessibility/answer/96810
* Android immersive mode, for "videos, games, image galleries, books": hidden bars come back "with system gestures,
  such as swiping from the edge of the screen" and are "automatically hidden after a short timeout."
  https://developer.android.com/develop/ui/views/layout/immersive ; Media3 `PlayerView`: "hide_on_touch - Whether the
  playback controls are hidden by touch events." "Default: true"
  https://developer.android.com/reference/androidx/media3/ui/PlayerView ; `PlayerControlView`
  `DEFAULT_SHOW_TIMEOUT_MS = 5000` https://developer.android.com/reference/androidx/media3/ui/PlayerControlView
* The makers (§6): Google https://support.google.com/pixelphone/answer/2811098 and
  https://support.google.com/accessibility/android/answer/6006949 ; Samsung
  https://www.samsung.com/us/support/answer/ANS10002500/ ; Xiaomi https://www.mi.com/global/support/article/KA-33146/ ;
  OnePlus (OnePlus Open user manual)
  https://service.oneplus.com/content/dam/support/user-manuals/en/OnePlus_Open_User_Manual_EN.pdf ; OPPO (ColorOS 11.1
  user guide) https://ipics.oppo.com/oppo_nl/answer/ColorOS_11.1_User_Guide_V1.1.pdf ; vivo (user manual)
  https://in-exstatic-vivofs.vivo.com/gdHFRinHEMrj3yPG/1736324435975/fa46b9bfabcff339da339aa9b9be4e15.pdf ; Motorola
  https://help.motorola.com/hc/3590/15/na/en-us/CGd0e354.html ; Huawei
  https://consumer.huawei.com/en/support/content/en-us15886668/ ; Apple
  https://support.apple.com/guide/iphone/select-and-edit-text-iph1a9cae52c/ios
* Other viewers: RadiAnt, *Multi-touch operations*: "Drag one finger over image | Tool chosen in the toolbar (browsing
  series by default)"; "Three fingers over image | Drag up/down to change brightness, drag left/right to change
  contrast."; "Double tap on image | Maximize/restore panel."
  https://www.radiantviewer.com/dicom-viewer-manual/multi-touch_operations.html . OsiriX HD's manual: one finger
  "Change the window level, by moving vertically."; "Double tap to toggle the zoom level between 100% and
  fit-to-screen."; two fingers "Pinch to zoom in and out." https://www.osirix-viewer.com/Manual . Cornerstone3D (OHIF's
  engine): a swipe is a move of "more the `48px`" within "the first `200ms`"
  https://cornerstonejs.org/docs/concepts/cornerstone-tools/touchEvents ; OHIF issue 6292, "touch-action: none should
  be scoped to the image canvas, which needs raw gestures, not to body." https://github.com/OHIF/Viewers/issues/6292
  (a reason to keep the list page and any scrolling panel `pan-y`, not `none`). None of these documents a tap that
  hides the toolbars; the video player and immersive mode are the precedent.
* Not found on an official page: realme, Honor's phones and Nothing on three fingers; Google Photos or Material 3 on a
  tap that toggles controls; what a page receives when the system takes three fingers.

## 9. For the owner, in plain words

The bar under the picture takes 54 to 82 px of a phone's height in portrait and 29 px in landscape (measured on the
page). At the size the picture opens with, a portrait phone loses nothing to it, because a breast slice is taller than
wide and leaves black space above and below; in landscape the slice is 8 to 9 % smaller than it could be, and once
you zoom in the bar hides up to 11 % of the screen. The proposal (option A) gives the picture the whole screen: the
slice number and *AV1 view* / *Lossless* stay in the corners and the slider on the side, and everything else appears
over the picture when you tap it, and goes on the next tap or after 5 seconds, like a video player's controls. A tap
is a short touch that never strays 8 px from where it landed, in any direction, the same distance that scrolls one
slice, so a tap never scrolls and a scroll never shows the controls; a finger that went down and back up, or sideways,
is not a tap. This is for phones and tablets; a desktop keeps today's bar. In landscape the tapped-up panel covers
about a sixth of the slice while it is shown. Three fingers for window and level: one maker's phones take a three-finger swipe for
a screenshot out of the box and five more offer it as a setting, so by your rule the button stays. The pinch that
zooms the whole page when it starts on the bar is one CSS line to fix. Nothing is built; the smallest trial is option
A behind a URL switch, about 70 lines, for your hand on the phone.
