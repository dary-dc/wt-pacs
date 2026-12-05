# A finger scrolls the slices (2026-12-03)

The question: how a finger on the picture steps through the slices on a touch screen, what distance a slice, which
way, and what two fingers do. The owner's word (Amendment 14 of `claude/work-ledger:docs/queue-2026-11-30.md`,
2026-12-03): a finger on the picture scrolls the slices, as RadiAnt does. Built in `client/viewer/touch.js`; the rules
are `client/README.md` §The viewer, *Touch on the picture*. Nothing here was tried on a real phone.

## 1. Sources (read 2026-12-03 by the FINGER-SCROLL row)

The survey of 2026-11-11 (`claude/slice-touch:docs/reviews/slice-touch.md` §1) quotes OHIF, Cornerstone3D, RadiAnt and
CaseStacks. Its recommendation then (a slider, one finger kept for window and level) is superseded by the owner's word
above; its quotes stand. What this row adds:

* **RadiAnt**, *Multi-touch operations*, 2D Viewer window: "Drag one finger over image | Tool chosen in the toolbar
  (browsing series by default)."; "Two fingers over image | Pinch to zoom, drag to pan image."
  (<https://www.radiantviewer.com/dicom-viewer-manual/multi-touch_operations.html>, as quoted in the survey). It
  states no distance a slice and no direction.
* **Cornerstone3D**, `packages/tools/src/tools/StackScrollTool.ts` at `c0fb73095512456d8b5bcfbe840537a32b12e5be`:
  the drag's slices, for a mouse or a finger alike (`supportedInteractionTypes: ['Mouse', 'Touch']`):

  ```ts
  const pixelsPerImage = this._getPixelPerImage(viewport);
  const deltaY = deltaPointY + this.deltaY;
  ...
  if (Math.abs(deltaY) >= pixelsPerImage) {
    const imageIdIndexOffset = Math.round(deltaY / pixelsPerImage);

    utilities.scroll(viewport, {
      delta: invert ? -imageIdIndexOffset : imageIdIndexOffset,
  ```

  with `invert: false` and `loop: false` by default, and

  ```ts
  // The Math.max here makes it easier to mouseDrag-scroll small or really large image stacks
  return Math.max(2, element.offsetHeight / Math.max(numberOfSlices, 8));
  ```

  `packages/core/src/utilities/scroll.ts` at the same commit moves a stack from `imageIdIndex` to
  `imageIdIndex + delta`. So a drag **down** (a positive `deltaPointY`) shows the **next** slice, and its distance a slice
  is the viewport's height over the slice count, at least 2 px.
* **Android**, `core/java/android/view/ViewConfiguration.java` (AOSP `frameworks/base`, `main`, read 2026-12-03):
  "Distance a touch can wander before we think the user is scrolling in dips." `private static final int TOUCH_SLOP = 8;`
  and `core/res/res/values/config.xml`: "Base "touch slop" value used by ViewConfiguration as a movement threshold
  where scrolling should begin." `<dimen name="config_viewConfigurationTouchSlop">8dp</dimen>`.
* **Three fingers.** That several Android phones take a three-finger swipe for a screenshot is **not checked** against
  an official source; no three-finger gesture is used, so nothing rests on it.

## 2. The distance a slice: 8 CSS px, every series

*Derived.* Cornerstone3D's distance depends on the series: on a phone's picture about 800 CSS px tall (an
assumption: a 412 × 915 CSS px screen less the browser's bars and ours), 50 slices are 16 px each and 280 slices 2.9 px each, the latter under
the platform's own 8 dp threshold for a scroll, so a finger's tremor would step slices. The brief asks one distance for
every series, so a slice is a fixed motion of the hand, the same in a 50-slice and a 280-slice stack.

8 CSS px is the smallest motion Android itself counts as a scroll (§1), and Chrome on Android lays out at one CSS px a
dip at the default zoom (an assumption; not measured). The cost, derived: the whole of a 280-slice stack is 2240 px of
travel, about three strokes of a phone's height; 50 slices are 400 px, about half of one. A finer step crosses a long
stack in less travel but steps on tremor; a coarser one costs travel. Nothing here measured a hand: §4, item 1, is
where that is checked.

## 3. What was built, and the browser check

`client/viewer/touch.js`, touch pointers only (`pointerType` `touch`): one finger scrolls by distance with the rest
of a slice carried, clamps at the ends and drops a push past them, and shows the slices on the way one a refresh
(`requestAnimationFrame`); lifting ends it; two fingers pinch and pan about their midpoint; the finger button turns one
finger into window and level. `client/viewer/touch.test.mjs` states each rule; each was broken on purpose (25 mutants,
24 failed the test; the survivor is equivalent: a gesture left after the last finger lifts is replaced by the next
finger's before anything reads it). The mutants: `claude/work-ledger:docs/queue/FINGER-SCROLL/mut.py`.

The browser check (`client/viewer/finger-check.mjs`): headless Chromium at 412 × 915 CSS px with touch, on synthetic
series of 50 and 280 slices; results and screenshots in §5.

## 4. What a hand must check on a real phone, in order

1. One finger dragged slowly down the picture steps one slice at a time, and 8 px a slice is neither too twitchy nor
   too slow on a 50- and a 280-slice series.
2. A quick flick shows every slice it crosses, the picture trailing the finger, and stops the moment the finger lifts.
3. At the first and last slice the scroll stops; moving back turns at once.
4. Two fingers zoom and pan with no jump when the second lands or one lifts, and the page itself never zooms.
5. The finger button switches one finger to window and level and back, and no Android system gesture (a screenshot,
   the back swipe from the edge) takes a drag begun on the picture.

## 5. Results (2026-12-03, measured in a container)

`node client/viewer/finger-check.mjs`, at `claude/finger-scroll`: **passes** on both series. Fixtures and limits:
headless Chromium (playwright's, SwiftShader), 412 × 915 CSS px at device scale 2, `hasTouch` and `isMobile`, touches
sent through the DevTools protocol (`Input.dispatchTouchEvent`), which the page receives as `pointerType` touch; two
synthetic HTJ2K series of 50 and 280 slices, every slice the contract's grey frame (`client/contract/frames/grey-16.j2c`),
filled before the gestures. No real study, no phone, no real finger: timing is headless Chromium's refresh, not a
phone's.

| claim | 50 slices | 280 slices |
| --- | --- | --- |
| 80 px down, 8 px a move: 10 slices, none leapt, the picture otherwise unchanged | pass | pass |
| 240 px in one move, lifted after three refreshes: one slice a refresh, none leapt, ends at the hand's 30 | pass | pass |
| strokes down to the last slice: stops there, never wraps; 8 px back is one slice | pass | pass |
| two fingers spreading: the picture zooms, the slice stays | pass | pass |
| the finger button: one finger moves window and level, no slice; back, 16 px up is two slices | pass | pass |
| a mouse drag moves window and level, no slice | pass | pass |

Broken on purpose, it fails: every slice to the hand at once (`show(target)`) fails *leapt over a slice*; a touch also
taken by the mouse's drag fails *a finger's scroll changed the picture*. Screenshots:
`claude/work-ledger:docs/queue/FINGER-SCROLL/shots/`.
