# APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/app-features-by-route` `7c7464708` (the page,
`bcd.py`, `bcd.txt`, `docs/app/README.md`) and `a80efbfae` (`docs/lines/app.md`), PR 838, 2026-12-24.
Fixtures: reading only; `client/` at `2b7610d05` (the page's own); `@mdn/browser-compat-data` 8.1.14 (`npm pack`), a
third party's summary, not the platforms' own pages; nothing run on a device, an emulator or a browser.

## Checked, holds

* **The rescan** (*derived*): FIX-REVIEW's `scan.py` over its `files.txt` reproduces its `scan.txt` byte for byte; at 120
  it reproduces FLOOR-FIX's `scan.txt` byte for byte (`scan-120.txt` here). By hand, nothing past 120 / 26 is called but
  WebTransport (n12) and `AbortSignal.timeout`'s 124 (n35, caught), as the fix says.
* **What a name scan misses, JavaScript** (`scan2.py`, `scan2.txt`: every identifier read, not only called; constructor
  and method options as MDN's subfeatures of an interface the code names; the two pages' HTML and CSS; the built glue
  `decode/wasm/built/*/*.js`). Each JavaScript row past WebView 120 or iOS 17.4 read by hand: none used but
  `WebTransport.getStats` (160; called as `getStats?.()`, `session.ts:97`), BYOB readers (109, under `readMin`),
  `for await` over a directory handle's `keys()` (109 / 16.4, `cache.js:111`); `QuotaExceededError` is read as a
  `DOMException` name (`cache.js:9`), never as the 138 constructor; no `ReadableStream` iteration, `URL.parse`,
  `Promise.try`, import attributes or stream body to `fetch`; the WebSocket's URL is absolute `wss:`
  (`ws-session.ts:28`), not the 125 relative form.
* `bcd.txt` regenerated from 8.1.14: identical. `bcd.py`'s two new keys exist in 8.1.14 with the versions the page gives;
  top-level `await`'s `webview_ios` partial entry ends at `version_last` 26.6, as the page says.
* **m1 against `where-safari-holds-the-asks.md` §13**: the source says "Not read: whether the context was lost a second
  time"; the page now reads "lost and restored, then stalled again, a second loss not read" in n34 and §In short. Closed.
* m2 to m6 (C7b–f) each say what their finding asked; m3's ancestry claim holds (`git merge-base --is-ancestor
  ad5196b11 2b7610d05`). Nothing outside the brief changed in `7c7464708` or `a80efbfae`.

## B1: the slice slider's vertical form needs WebView 124; the page has no CSS need

`client/viewer/index.html:64`: `#slice { … width: 2em; … writing-mode: vertical-lr; }` on `<input id="slice"
type="range">` (`:122`), the slice slider along the right edge, styled for touch at `:94`–`:96`. MDN 8.1.14,
`css.properties.writing-mode.vertical_oriented_form_controls`, `webview_android` (*source*, verbatim): from 124
"Supported for select, button, textarea, textual input, range slider, meter, and progress elements."; 121–123 partial,
"Supported for select, button, textarea and textual input elements."; 119–120 partial, "Only supported for select and
button elements."; `webview_ios` 17.4 full.

So on WebView 120 to 123 the slider is laid out horizontally inside a 2 em wide column (*theory*, not run): a control
a finger cannot use. The page copes in part: one finger on the picture still scrolls the slices (`touch.js:1`), but
the page names no such cost, and §In short, §2 and the owner's paragraph say every need is met "back to 120 … or done
without at a cost we can name". §1 has no need for the page's CSS at all; the review's brief asked for it ("CSS that
hides a control"). *Decides*: the floor statement. Either the floor is 124, or 120 with this cost named.

## M1: `viewport-fit=cover` needs WebView 135

`index.html:5` asks `viewport-fit=cover` and places the bar, the slider and the overlay by `env(safe-area-inset-*)`
(`:31`). MDN 8.1.14 `html.elements.meta.name.viewport.viewport-fit`: `webview_android` 135, `webview_ios` 11
(*source*). Below 135 the WebView ignores it (*derived* from that first version); whether the bar then sits under the system's bars depends on
whether the shell draws edge to edge, which Android 15 enforces for an app targeting its API level (*theory*, not
read here from Android's page). A cell for each route, not a floor: the native shell can inset its view instead.

## Minors (for the gathering row)

* m1: `@starting-style` (`index.html:72`) is 117 / iOS 17.5, after the page's "every n35 built-in is 17.4 or older"; it
  is CSS, outside n35, and costs only the bar's fade (*theory*).
* m2: `::-webkit-slider-thumb` and `-runnable-track` (`:95`, `:96`) are `webview_ios` 18 in MDN: on iOS 17 the slider's
  touch thumb is the default one (*theory*); no iOS route below 26 is taken, so no cell moves.
* m3: FIX-REVIEW's `files.txt`, which FLOOR-FIX reran, leaves out `index.html` and `list.html` (where the CSS lives) and
  the decoders' built glue; `scan2.py` adds them. The glue gave no row past the floor.

## Fix rows

APP-FEATURES-BY-ROUTE-CSS-FIX (B1, M1; m1 to m3 if cheap) and its review, appended to `docs/queue-measure-2026-12-22.md`.
