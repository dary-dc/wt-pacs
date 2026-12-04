# Full screen in the viewer (2026-12-04)

The question: how the viewer gives a small screen the whole display, on which browsers, and what a hand must still check.
The owner's word (Amendment 16 of `claude/work-ledger:docs/queue-2026-11-30.md`, 2026-12-04): full screen is wanted in
the viewer, for what it gives a small screen. Built in `client/viewer/fullscreen.js`; the rules are `client/README.md`
§The viewer, *Full screen*. **Nothing here was tried on a real phone or an iPad.**

## 1. Sources (read 2026-12-04 by the FULL-SCREEN row)

* **The Fullscreen API**, WHATWG Living Standard (<https://fullscreen.spec.whatwg.org/>). A request is refused unless the
  page's "relevant global object has transient activation or the algorithm is triggered by a user generated orientation
  change", and then: "Reject promise with a TypeError exception and terminate these steps." `fullscreenEnabled`:
  "Returns true if document has the ability to display elements fullscreen and fullscreen is supported, or false
  otherwise." `navigationUI`: "If set to "hide", more screen space is preferred."; "The default value "auto" indicates
  no application preference." Leaving: "User agents should provide a means of exiting fullscreen that always works and
  advertise this to the user."; "If the user initiates a close request, this will trigger the fully exit fullscreen
  algorithm."; "user agents that use the Esc key to exit fullscreen use keyboard lock to prevent immediate exit on key
  press."
* **Which browsers**, MDN's browser-compat-data 8.1.12 (published 2026-12-03; `api.Element.requestFullscreen`,
  `api.Document.fullscreenEnabled`, `api.Document.fullscreenchange_event`), unprefixed versions:

  | browser | full screen of an element | note, verbatim |
  | --- | --- | --- |
  | Chrome, desktop and Android | 71 | |
  | Edge | 79 | |
  | Firefox, desktop and Android | 64 | |
  | Samsung Internet | 10.0 | |
  | Safari, Mac | 16.4 (prefixed `webkit` from 5.1) | |
  | Safari, iOS and iPadOS | 16.4, *partial* (prefixed from 12) | "Only available on iPad, not on iPhone."; "Shows an overlay button which can not be disabled. Swiping down exits fullscreen mode, making it unsuitable for some use cases like games." |

  The `navigationUI` option (browser-compat-data 6.0.0, `options_navigationUI_parameter`; the key is gone from 8.1.12):
  Chrome and Chrome Android 71, Safari 16.4, Firefox and Safari on iOS `false`. A browser without the member ignores it (Web IDL
  dictionaries; *theory*), so the page passes it everywhere.
* **The cut-out and the home bar.** CSS Round Display Level 1 (<https://www.w3.org/TR/css-round-display-1/>),
  `viewport-fit`: `auto`: "This value doesn't affect the initial layout viewport, and the whole web page is viewable.";
  `cover`: "The initial layout viewport and the visual viewport are set to the circumscribed rectangle of the physical
  screen of the device." browser-compat-data 8.1.12, `html.elements.meta.name.viewport.viewport-fit`: Chrome Android
  135, Firefox Android 79, Safari iOS 11, Samsung Internet 29.0, no desktop browser; `env(safe-area-inset-*)`: Chrome 69,
  Firefox 65, Safari 11. Chrome's *Edge-to-edge* (<https://developer.chrome.com/docs/css-ui/edge-to-edge>, 2025-02-28):
  "From Chrome 135, the viewport is allowed to extend into Android's gesture navigation bar."; "To opt-in to
  edge-to-edge, set `viewport-fit` to the value of `cover`."; "The change in Chrome 135 targets small-screen devices."
* **An iPhone, from the home screen.** Apple, *Supported Meta Tags* (Safari HTML Reference, archived):
  `apple-mobile-web-app-capable`: "If `content` is set to `yes`, the web application runs in full-screen mode;
  otherwise, it does not. The default behavior is to use Safari to display web content." WebKit, *Web Push for Web Apps
  on iOS and iPadOS* (2023-02-16): a site serving a manifest "with its display member set to standalone or fullscreen"
  becomes a Home Screen web app, and "when you tap on its icon, the web app opens like any other app on iOS or iPadOS
  instead of opening in a browser."

## 2. What the page does (built)

* A control in the bar (four corners, `aria-label` *Full screen*) and the `f` key put **the whole page**
  (`document.documentElement`), bar and overlays with it, in full screen with `navigationUI: "hide"`, and take it out.
  Only on the reader's press or key: the standard refuses a request without one, and a refused request leaves the page
  as it was.
* The control reads the browser's state (`fullscreenchange`), not its own, so leaving by Escape, the back gesture or an
  iPad's swipe reads the same as leaving by the control. In full screen Escape is the browser's way out, and the page's
  reset (zoom, pan, window and level) does not run on it.
* Hidden where `document.fullscreenEnabled` is false: Safari on an iPhone, an iframe
  without `allow="fullscreen"`. No prefixed API: every browser in the table has had the standard one since 2023 or
  earlier.
* Entering and leaving is a resize: the picture is fitted again by the page's `resize` path, which repaints the current
  frame and asks nothing (`View.resize` → the controller's `resize` → `repaint`).
* `viewport-fit=cover` on the viewer's page, with the overlays, the slider and the bar moved in by `env(safe-area-inset-*)`
  and the picture held inside the safe area. On a desktop the insets are 0 and the page is laid out as before; on a
  phone the bar sits above the home bar, its background ending there.

## 3. Checked (headless Chromium, the gate's three-frame grey series; *measured* on that host only)

`client/viewer/check.mjs --phones`, run by `client/viewer/run_check.sh`: at 320, 360, 390, 412 and 430 CSS px, strip
off and on, every control of the bar on screen with the full-screen control among them, `frame N of M` whole, nothing
under the bar, and the picture the same height with the control shown and hidden; at 412 px, `f` enters full screen
with the slice and the frames received unchanged, leaving by `document.exitFullscreen()` turns the control back, and a
browser whose `fullscreenEnabled` is false shows no control. Each of four mutants of the page fails it: the `f` key
removed, the control shown whatever the browser offers, the control taking a row of its own, the control not following
`fullscreenchange`. `client/viewer/fullscreen.test.mjs` (node) states the same of the module, five mutants killed. Headless Chromium has no screen, no cut-out and no home
bar: the insets are 0 there, so the safe-area layout is checked by reading only.

## 4. Not built

* **An iPhone**: no full screen for a page in Safari or any other iOS browser (§1). A page opened from the home screen
  as a web app runs without Safari's bars: it would take a web app manifest with `display` `standalone` or
  `fullscreen` (or the `apple-mobile-web-app-capable` tag) served beside the viewer, and its own way back to the list.
  Not built: the owner did not ask for an installed app.
* Rotation is left to the device: the page does not lock the orientation (`screen.orientation.lock` needs full screen
  and is refused on iOS); a rotation in full screen is a resize like any other.

## 5. What a hand must check on a phone

1. Android, Chrome: the control enters full screen; the status and navigation bars go; the bar sits above the gesture
   bar and nothing lies under the camera's cut-out, portrait and landscape.
2. The system's back gesture leaves full screen, the control turns back, and the slice and zoom are kept.
3. Rotating in full screen: the picture refits, the slice is kept, nothing is asked again (the strip, `?strip=1`, shows
   no new asks).
4. A pinch and a one-finger scroll in full screen work as outside it.
5. Firefox on Android: the same as 1 and 2.
6. An iPad (Safari 16.4 or later): the control is there; the overlay button Apple draws does not cover the slice's
   number; a swipe down leaves and the control turns back. An iPhone: the control is absent.
