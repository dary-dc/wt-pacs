# The phone's screen, around the picture

A design only: nothing here is built. Row PHONE-SCREEN of `claude/work-ledger:docs/queue-2026-11-30.md`, written
2026-12-04 from `claude/release-2026-12-03` at `1d02a7188` (Amendment 16). Labels: **measured** (on the page, with
its fixture), **derived** (arithmetic on measured or stated numbers), **source** (quoted verbatim, with its link),
**theory** (reasoned, not tried).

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
| 360 × 740 portrait | 54 px (7.3 %) | 82 px (11.1 %): three rows | 360 × 658 |
| 412 × 915 portrait | 54 px (5.9 %) | 78 px (8.5 %): three rows | 412 × 837 |
| 740 × 360 landscape | 29 px (8.1 %) | 29 px (8.1 %): one row | 740 × 331 |
| 915 × 412 landscape | 29 px (7.0 %) | 29 px (7.0 %): one row | 915 × 383 |

*Usual* is the cine button, the status line and the report button; *every control* adds the way back to the list,
*lossless*, the finger button and *send*. The slice's number is in the bar's status line (`frame 48 of 96`), so the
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

* **The slice's number**, `48 / 96`, today inside the status line: moved to a corner over the picture.
* **What the picture is**: the quality label (*AV1 view*, *✓ Lossless*, *Lossless check failed*), and *NOT EXACT* or
  *no digest* where they apply (`#quality`, `#mark`, already over the picture's top corners).
* **A slice missing**: the slice asked is not the one painted, because its picture has not arrived (the hand outran the
  download; `docs/design/window.md` on `claude/window-v1`). Today nothing says so but the strip, off by default. The
  number then reads the slice asked with a mark, `48 / 96 ·  …`, until its picture is painted (**theory**: the
  controller's `shown` event names the painted slice, the hand's target is the page's; the mark is their difference).
* **What one finger does**, where it does not scroll: the finger button's state (`finger: window`), as a small label,
  since a drag would otherwise do something the reader does not expect.

**May come and go**: the cine button, *lossless*, the finger button, the way back to the list, full screen
(`claude/full-screen`), the report and *send*, the status line's detail. Each is one press away, none a fact about the
picture. The slider stays (§6).

**What brings them** (**theory**, from the platform's numbers below): **a tap on the picture**, which today does
nothing there. A tap is a single finger that lifts **before it has moved 8 CSS px and within 500 ms**, with no second
finger down meanwhile:

* 8 CSS px is the scroll's own step (`touch.js` `SLICE_PX`) and Android's touch slop, so a touch that scrolled a slice
  is never a tap, and a tap never scrolled one; nothing waits to tell them apart, since the scroll starts at its first
  step as today and the tap is known at the lift.
* 500 ms is Android's long-press time; a finger held longer is a hold, not a tap, and does nothing (left for later).
* No double tap: waiting for a second tap would delay every single one by Android's 300 ms (§8).

The controls then **stay until the next tap on the picture, or 4 s after the last touch on them**; a touch on a
control restarts the 4 s. A scroll or a pinch neither shows nor hides them. A finger landing still pauses cine, as
today, so a tap during cine stops it and shows the ▶ that resumes it.

## 4. Over the picture or pushing it

A bar that pushes the picture and comes and goes would move and resize the picture each time: ruled out by the brief.
That leaves controls that are always there and push the picture once, for good (a fixed bar), or controls that lie
over the picture and never push it. Three shapes, each drawn at 360 × 740, 412 × 915 and both landscapes (the grey
shape is `dbts_b1`'s fitted slice; the dashed line marks what comes and goes):

**Today** for reference: [phone-screen-now.svg](phone-screen/phone-screen-now.svg).

### A. The picture takes the screen; the controls lie over it after a tap

![A](phone-screen/phone-screen-a.svg)

The canvas is the whole screen inside the safe area. Always over it: the number top left, the quality label top right,
the slider on the right edge. A tap brings a translucent panel over the bottom: the status line folded to one row,
then one row of controls (`←`, `▶`, *lossless*, `W/L`, full screen, report), each 40 px or more to touch; the
less-used (*send*, the status line whole) behind a tap on the status line, as today's unfold.

* Gains: at the fitted size the panel lies over the black band in portrait and covers nothing; zoomed, the picture has
  the whole screen until the reader asks for a control. The most screen for the picture of the three.
* Costs: cine and *lossless* are two presses, not one; a hidden control must be found (the first visit says "tap the
  picture for its controls" once, 3 s, kept in `localStorage`); while shown, the panel covers 64 px of a zoomed picture.
* Build (**theory**, size): the bar's CSS becomes an overlay with a hidden class; `touch.js` gains the tap (about
  15 lines, tested like its scroll); the number moves out of the status line.

### B. One fixed line of 32 px that never wraps; the rest behind ⋯

![B](phone-screen/phone-screen-b.svg)

A single row the same height at every width and in both orientations: `▶`, *lossless*, `W/L`, `⋯`, and the
received count; `⋯` opens a sheet over the picture with the rest. The number and the label over the picture as in A.

* Gains: every frequent control is one press and always visible; the picture's size is fixed once and never changes;
  nothing covers the picture but the sheet, on request.
* Costs: 32 px always (4.3 % of 740, 7.8 % of a 412 px landscape height): less than today's 54 to 82 px in portrait,
  about today's in landscape. It keeps a bar, which is what the owner asked to lose.

### C. Round buttons over the picture's edge, always shown

![C](phone-screen/phone-screen-c.svg)

No bar: six round translucent buttons along the bottom edge in portrait and the left edge in landscape, where the
letterbox lies for both fixtures at the fitted size.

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
"it's not bad". The makers' official pages: §8. *(Filled from the sources.)*

## 7. Recommendation, and the smallest thing to try by hand

*(Filled below.)*

## 8. Sources

*(Filled below.)*
