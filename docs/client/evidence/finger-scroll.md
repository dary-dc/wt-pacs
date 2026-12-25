# A finger scrolls the slices (2026-12-03)

The question: how a finger on the picture steps through the slices on a touch screen, what distance a slice, which
way, and what two fingers do. The owner's word (Amendment 14 of `claude/work-ledger:docs/queue-2026-11-30.md`,
2026-12-03): a finger on the picture scrolls the slices, as RadiAnt does. Built in `client/viewer/touch.js`; the rules
are `client/README.md` §The viewer, *Touch on the picture*. Nothing here was tried on a real phone; §6 is the phone cell, not yet run.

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
2. A quick flick shows every slice it crosses, the picture trailing the finger; lifted, it shows the rest the hand
   covered and stops there. *Corrected 2026-12-25:* this item said "stops the moment the finger lifts", which is not what
   was built: the trail runs on to the hand's slice (`touch.test.mjs`, "lifted, it shows the rest the hand covered and
   stops"; §5's 240 px row ends at the hand's 30). §6 measures what that run-on costs a stop.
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

## 6. The phone cell (protocol, pre-registered 2026-12-25 by the FINGER-SCROLL-CELL row; nothing run)

One cell of the one phone sitting (`claude/work-ledger:docs/queue-measure-2026-12-22.md` §The phone: one sitting).
It runs §4's items 1 and 2 as counted trials; items 3 to 5 stay a pass or fail on the sheet.

### 6.1 The decision and its outcomes

**Decides:** `SLICE_PX` (`client/viewer/touch.js`): keep 8 CSS px a slice, or another, or a distance by the series.
Arms: **4, 8, 16** CSS px (half and double the built one). Cornerstone3D's rule (§1, the picture's height over the slice
count) gives 12–14 px on these two series (*derived*, an 800 px picture), between 8 and 16, so it needs no arm of its own.

Two bars, each per arm and series, over both rounds:

* **Precise:** at least 11 of the 12 stops end on their slice, and the far stops' median overshoot is at most 1 slice.
* **Crossing:** the median stroke covers at least half the series (two strokes from end to end).

| outcome | when | leads to |
| --- | --- | --- |
| **K** | 8 meets both bars on both series | 8 stays; §2's "not tried on a phone" becomes "tried on one phone, one hand" |
| **F** | 8 fails *precise* on a series, 16 meets both on both | a fix row: `SLICE_PX = 16`, the constant and this page, nothing else |
| **C** | 8 fails *crossing* on a series, 4 meets both on both | as F, with 4 |
| **S** | the two series are met by different arms only | a design row: a distance by the series (the picture's height over the count, floor and ceiling from these rows), for the owner |
| **N** | no arm meets both bars on a series | the table goes to the owner as a trade; a speed-dependent step is a question for a later row, not built |

The owner's rating of each block (*too slow*, *right*, *too twitchy*) decides nothing alone; between two arms that both
meet both bars it picks, and if it contradicts the bars the result says so.

### 6.2 Predictions (*theory*) and what refutes them

* **P1, the stroke.** A comfortable stroke on a phone's picture is 300–500 CSS px (*assumption*, unsourced): 38–62 slices
  at 8, 19–31 at 16, the whole series at 4. So 8 and 4 cross both series in one or two strokes, 16 in two or three.
  *Refuted* if 8's median stroke is under 28 slices (half of `dbts_a1`).
* **P2, the stop.** Overshoot grows with the step's smallness: far stops' median 2–4 slices at 4, 0–2 at 8, 0–1 at 16;
  near stops end on target at every arm. *Refuted* if 8's far-stop median overshoot is over 2, or 4's is under 1.
* **P3, the run-on.** The trail shows one slice a refresh (§3), so it falls behind the hand only above 60 slices/s at a
  60 Hz refresh: 480 px/s at 8, 240 at 4, 960 at 16 (*derived*). A far stop approached fast runs on after the lift; that
  run-on is part of its overshoot, so P2 is where it shows. Neither browser's refresh on a 90 or 120 Hz screen is checked.
* **P4, the window.** Both series fit their memory window whole (`memoryWindow`, `client/view/controller.js`:
  `usb_cine` 1 024 frames of 256 KiB against 64, `dbts_a1` 65 frames of 3.9 MiB against 56; *derived*), and trials
  begin after the fill ends, so no step waits on a fetch or a decode: every step's paint wait is at most two refreshes.
  *Refuted* by any step past the fill waiting over 50 ms: then the paint, not the hand, is what the reader feels, and
  the row that runs it appends its fix row the same day.

**The frames the window must hold at that speed** (*derived*, reported beside P4, decides nothing here). From each
trial's peak rate v (the most steps in any 250 ms, × 4), a series larger than its window empties the A frames held ahead
(about ¾ of W, `ask-model.md` §15) on a stroke longer than A ÷ (1 − 1 ÷ (v · t)), t the decode a frame. For
`dbts_b1`'s 26 MiB frames (W = 9, A ≈ 7) at v = 30 slices/s and the container's 80 ms (`memory-window-by-device.md`
§3), that is about 12 slices: a stroke of P1's length on such a series waits. The phone's t is not measured.

### 6.3 Fixtures and set-up

* **The phone and its browser:** the sitting's own, as its viewer cells; the screen's CSS size is the report's
  `device`. **The operator: the owner's hand alone**, the phone held as a reader holds it, one finger.
* **Series:** `usb_cine` (64 × 512², 8-bit, a short cine) and `dbts_a1` (56 × 1142×1785, 12 of 16 bits, the
  50-slice DBT), each its exact series on the sitting's series server, visit reports kept (`--reports`).
* **Arms by origin:** three page origins on the sitting's host, each `server/dev-server.py` run from its own work tree of
  the sitting's build with one line changed, against the same series servers:

  ```bash
  for px in 4 8 16; do
    git worktree add --detach /tmp/finger-$px "$BUILD"
    sed -i "s/^export const SLICE_PX = 8;$/export const SLICE_PX = $px;/" /tmp/finger-$px/client/viewer/touch.js
    grep -c "^export const SLICE_PX = $px;$" /tmp/finger-$px/client/viewer/touch.js   # 1, or stop
  done
  python3 -I -c 'import json, random; print(json.dumps(dict(zip("ABC", random.SystemRandom().sample([4, 8, 16], 3)))))' > arms.json
  ```

  The sheet names the arms A, B and C; `arms.json` maps them to px and ports and is read after the last rating.
  Each page is opened `?telemetry=1`: the report's `steps` (`[atMs, frame, waitMs]`, one a slice the finger shows,
  `client/viewer/telemetry.js`) are the rows. A report holds about 1 100 steps in 16 KiB; a block is about 400, so one
  visit a block, and its `stepsLeftOut` must be 0.

### 6.4 A block, and the order

A block is one arm on one series, one visit: open, wait for the fill's end (the status line reads `fill … ms`, not `filling`),
then on the sheet's line:

1. **Two strokes:** from slice 1, one stroke down, as you would to page through, and lift; then one up. Rest 3 s.
2. **Six stops:** for each target, move until the number reads it, lift, and rest 3 s with the finger off the screen.
   A fumble (a wrong target, a tap that brings up the bar) is marked on the sheet and kept, flagged.
3. §4's items 3 to 5, each pass or fail, then the rating.

Rows are split into trials at gaps of 1.5 s or more. A stop's **overshoot** is the most slices shown past its target in
the direction of travel; its **error** the last slice less the target (frames in `steps` count from 0, the number from 1).
A stroke's **slices** are its steps. Two rounds; in each, the series and then the arms in a seeded order, the targets
drawn from the target slice before (near 2–5 slices away, mid 10–20, far 30 or more), seed `20261225-finger`:

```python
import random
r = random.Random("20261225-finger")
series = {"usb_cine": 64, "dbts_a1": 56}
bands = {"near": (2, 5), "mid": (10, 20), "far": (30, 63)}
for rnd in (1, 2):
    for s in r.sample(list(series), 2):
        n = series[s]
        for arm in r.sample(["A", "B", "C"], 3):
            cur, ts = 1, []
            for b in r.sample(list(bands), 3) + r.sample(list(bands), 3):
                lo, hi = bands[b]
                cur = r.choice([k for k in range(1, n + 1) if lo <= abs(k - cur) <= hi])
                ts.append(f"{cur} ({b})")
            print(f"| {rnd} | {s} | {arm} | " + ", ".join(ts) + " |")
```

| round | series | arm | stops, in order |
| --- | --- | --- | --- |
| 1 | dbts_a1 | B | 41 (far), 39 (near), 52 (mid), 10 (far), 27 (mid), 25 (near) |
| 1 | dbts_a1 | C | 54 (far), 56 (near), 42 (mid), 27 (mid), 22 (near), 55 (far) |
| 1 | dbts_a1 | A | 5 (near), 43 (far), 53 (mid), 4 (far), 23 (mid), 18 (near) |
| 1 | usb_cine | B | 6 (near), 59 (far), 47 (mid), 49 (near), 30 (mid), 63 (far) |
| 1 | usb_cine | C | 6 (near), 22 (mid), 62 (far), 42 (mid), 39 (near), 9 (far) |
| 1 | usb_cine | A | 35 (far), 37 (near), 18 (mid), 54 (far), 39 (mid), 41 (near) |
| 2 | usb_cine | A | 6 (near), 50 (far), 37 (mid), 54 (mid), 7 (far), 9 (near) |
| 2 | usb_cine | C | 43 (far), 41 (near), 57 (mid), 52 (near), 33 (mid), 63 (far) |
| 2 | usb_cine | B | 54 (far), 59 (near), 40 (mid), 30 (mid), 62 (far), 64 (near) |
| 2 | dbts_a1 | C | 38 (far), 27 (mid), 31 (near), 1 (far), 17 (mid), 19 (near) |
| 2 | dbts_a1 | A | 4 (near), 24 (mid), 54 (far), 56 (near), 44 (mid), 2 (far) |
| 2 | dbts_a1 | B | 3 (near), 23 (mid), 55 (far), 40 (mid), 45 (near), 1 (far) |

Each arm and series has 12 stops, 4 of each band, and 4 strokes.

### 6.5 Time it adds to the sitting (*derived*)

A block: the fill (seconds once the host is warm, the link's), 2 strokes and 6 stops at about 8 s each with the
rests, items 3 to 5 and the rating: about 2 min. 12 blocks are about 25 min, the three origins' start about 5: **about
30 min**, on any link, since nothing is timed during the fill. It may go anywhere in the sitting's order.

### 6.6 Limits, said before the run

One phone, one hand, its owner's; 24 stops and 8 strokes an arm, enough to see a bar missed by a wide margin, not to
rank two arms that both pass. Two series of 56 and 64 slices: a 280-slice stack is outside this cell (§2's travel there
is 2 240 px at 8, *derived*), and so is a series larger than its window (P4). The browser's refresh rate is not read.
