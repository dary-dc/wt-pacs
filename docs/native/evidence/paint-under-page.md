# The page's controls over the app's paint (iOS simulator)

The trial T2 of `docs/app/evidence/ways-into-an-app.md` §9.4 (way c1, on `claude/app-options`): the app paints the frames
with the native client's painter in a Metal view, and a transparent web view above it keeps the viewer's controls.
Behaviour only: no time from a simulator is a phone's.

## Decision

**Can the page keep the controls while no frame enters it, the frames painted by the app beneath?**

| outcome | what it leads to |
| --- | --- |
| A. Every check below passes on both runtimes | c1's first form (the native view under the page, every touch to the page, which tells the app) works as behaviour; its second form (the native view above the page) is not built; what is left is a phone's feel and the owner's choice of way |
| B. The picture does not show through, or the controls are not drawn over it | c1 fails on that runtime as built; the second form (the native view above, at the rectangle the page reports) is tried |
| C. Gestures reach the painter with frames skipped (fewer painted than asked) | the first form cannot pass the reader's gestures; the second form is tried, the gestures native |
| D. The app does not repaint on its return, or paints while away | the painter's life-cycle is fixed before any other step |

## The way

* **The app** (`lab/viewer-shell/ios/Under.swift`): a `CAMetalLayer` view filling the window, and above it a
  `WKWebView` with `isOpaque = false` and clear backgrounds, its scroll view held still. A message handler with reply
  (`addScriptMessageHandler(_:contentWorld:name:)`) answers the page's `{show: i}` by painting frame *i* and replying
  what was painted. The painter stops while the app is not active and paints the shown frame again on its return, as
  Apple asks: "When your app is deactivated, stop sending work to Metal. Enable that code only after your app is
  reactivated." (O134 in the ways file).
* **The native side** (`lab/app-painter/`): `client/native`'s downloader (`dial`, one fill over `wt-pacs/1` to the
  series server), its decode (dav1d and OpenJPH at `ingest/tools.sh`'s pins, built for the simulator by
  `lab/viewer-shell/ios/decode.sh`), each frame's samples held only once they match the metadata's digest, and its
  wgpu painter drawing into the layer's drawable. Each paint is read back from the drawable and compared byte for byte
  with the same frame painted off screen by the same painter.
* **The page** (`lab/viewer-shell/under/`): the product viewer's own `slider.js` and `touch.js`, unchanged, over a
  transparent element the size of the window; `show(i)` is one message. Frames, decode and paint never load in it.

## Protocol

Pre-registered 2026-12-23, before the first counted run; setup runs carry `[setup]` and are not counted.

**Fixtures.** The demo's first set `dbts_a1` as `scripts/demo-series.sh` makes it (CI's `series` job); `series-server
--raw-quic` on the same macOS 15 runner over loopback; iPhone 16 simulators on iOS 18.6 and 26.2, GitHub's `macos-15`
image; 3 rounds, each runtime in turn. The page's gestures are DOM pointer events the page dispatches on itself
(`under.js`), so UIKit's touch delivery and hit testing are not exercised: in the first form every touch is the web
view's, which is UIKit's default for a view on top.

**Each visit** (`lab/viewer-shell/ios/under.sh`): launch; wait until the app holds every frame; **scroll**, one
finger 12 moves of 16 CSS px down the picture, a move a refresh; **jump**, the slider set to ⌊2n/3⌋; mark *before*
(the simulator's screen and the painter's read-back saved); the app sent away to Settings for 10 s and brought back;
the app repaints; **jump** to slice 1; mark *return* (screen and read-back again).

**Checks and predictions** (*theory* from the code; `under_verdict.py`):

1. *Loaded*: every frame held, each exact by its digest (or unchecked if the metadata has none), none failed.
2. *Scroll*: `touch.js` steps a slice each 8 px, so 24 slices, **24 messages, 24 frames painted, 0 bytes differing**.
3. *Jump*: **1 message, 1 frame painted, 0 bytes differing**, before and after the return.
4. *Picture through*: between the status bar (62 pt) and the home indicator (40 pt), outside each control's box
   (6 CSS px around it), at least **99 %** of the screen's pixels within ±2 of the read-back on every channel. Refuted
   below 99 %; a colour conversion between the drawable and the screenshot would show as a uniform offset, reported
   with the largest difference.
5. *Controls over*: in the box of the slider, the finger button and the frame number, at least **5 %** of pixels
   differing from the read-back by more than 16.
6. *Every show painted*: the painter's own paint count equals the shows the app received, less those it answered
   unpainted, plus its repaints.
7. *Away and back*: one repaint on return, painted, 0 bytes differing; no show answered "away".

**Mutants**, once per runtime in round 1, each must fail a check (*killed*): `--opaque` (the web view left opaque:
fails 4) and `--drop 3` (every third show answered "painted" with no paint: fails 6).

**Counted for the result**: the messages a gesture costs (2, 3), the page's paint left unused (lines of the viewer's
view, paint and decode modules the page no longer loads) and the Swift and Rust added.

## Results

Not run yet.
