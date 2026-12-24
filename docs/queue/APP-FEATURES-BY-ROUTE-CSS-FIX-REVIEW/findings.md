# APP-FEATURES-BY-ROUTE-CSS-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/app-features-by-route` `0c39b87f9` (C8 to C10: the page,
`bcd.py`, `bcd.txt`, `docs/app/README.md`, `docs/lines/app.md`), PR 838, 2026-12-24. Fixtures: reading only; `client/`
at `2b7610d05` (the page's own; `0c39b87f9` changes no file under `client/`); `@mdn/browser-compat-data` 8.1.14
(`npm pack`), a third party's summary, not the platforms' own pages; nothing run on a device, an emulator or a browser.

## Checked, holds

* **The rescan** (*derived*): FLOOR-FIX-REVIEW's `scan2.py` over its `files.txt` (which holds `viewer/index.html`,
  `viewer/list.html` and both decoders' built glue), at WebView 120 / iOS 17.4, reproduces its `scan2.txt` byte for
  byte (`scan2-rerun.txt` here). Its 130 `css.*` and `html.*` rows read by hand against both pages' `<style>`, `<meta>`
  and markup: four are used, `writing-mode` on a range input (124), `viewport-fit` (135), `@starting-style` (117 /
  17.5) and `::-webkit-slider-*` (iOS 18), each in n36; the rest are keyword values or elements the pages do not use
  (`anchor-size`, `stretch`, `white-space: collapse`, `text-decoration`'s longhand values, `speculationrules`,
  `interactive-widget`, …): the page's C10 sentence holds. No `calc()` divides units; no `popover`, `inert` or `<dialog>`.
* `bcd.txt` regenerated from 8.1.14 by the branch's `bcd.py`: identical; the six new keys give the versions the page
  quotes, and the MDN notes it quotes verbatim are MDN's.
* **The floor, wherever it is stated, names the slider's cost**: §In short (its first paragraph and its new bullet),
  §2, the n36 row and cell, `docs/app/README.md:60`, the owner's paragraph and `docs/lines/app.md`. The choice of 120
  over 124 follows the page's own rule ("met, or done without at a cost we can name") and is said where it is made.
* **The cost is real and is what the page says** (*derived* from the code): `touch.js:1` "one finger scrolls the
  slices", its default label "finger: slices" (`touch.js:44`); `#number` shown only on a touch screen
  (`index.html`, `body:not(.tap) #number { display: none; }`), set at `viewer.js:452`.
* M1 as a cell per route, the edge-to-edge consequence labelled *theory*; P10 fetched 2026-12-24 and quoted verbatim.
* m1 to m3 of FLOOR-FIX-REVIEW each answered as worded (C10). Nothing outside the brief changed; no product file.
* A scratch merge of `0c39b87f9` onto `claude/app-options` (PR 838's base) is clean; every line doc within 12 288
  bytes (`app.md` 3 946). The gate was not run: the change is documents only and the row does not merge.

## Blockers

None.

## Minors (for the gathering row)

* m1: `docs/app/README.md:60` says "the slice slider is not draggable" as fact; the page labels it *theory*, not run
  (probe item 13). Strictly, a horizontal range in a 2 em column can still be dragged across those 2 em (about 26 px at
  the page's 13 px), the whole series in that span, and on a touch screen its track is styled 4 px wide
  (`::-webkit-slider-runnable-track`), so the page's "not draggable along the series" is the better wording.
* m2: §2 says "every other product need is older" one sentence before naming the CSS's 124 and 135; "every other
  script need" would not be contradicted by the next sentence.
* m3: `bcd.txt` prints MDN's partial ranges with `version_removed` as their end (`121-124`, `119-121`), exclusive,
  while the page writes 121–123 and 119–120; both right, but `bcd.py`'s header does not say the end is exclusive.

No fix row: wording only (the file's §Rules, a line doc or a doc's wording is a minor).

Not merged (the row's output): PR 838 as is, `claude/app-features-by-route` `0c39b87f9`, no blocker.
