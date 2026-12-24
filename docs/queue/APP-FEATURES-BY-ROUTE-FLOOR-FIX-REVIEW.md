state: done
started: 2026-12-24 23:31 UTC
heartbeat: 2026-12-24 23:37 UTC
by: tHf8UfZ4
outputs: docs/queue/APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW/ (findings, scans); claude/app-features-by-route ccfbf397b (line doc); PR 838 not merged; rows APP-FEATURES-BY-ROUTE-CSS-FIX and its review appended

## Plan

Decided: a blind review of `claude/app-features-by-route` `7c7464708` (and `a80efbfae`) against FLOOR-FIX's brief; reading only, nothing built.
1. Diff `3b191fbd2..a80efbfae` limited to the page, `bcd.py`, `bcd.txt`, `docs/app/README.md`, `docs/lines/app.md`: nothing outside the brief.
2. The floor: rerun the review's `scan.py` at 120/26 over `files.txt` at the release tip the page cites; then read for what a name scan misses: property reads (`.closed`, `.ready`, `.byobRequest` ...), constructor and method options (`{type:'module'}`, `{transfer}`, `{signal}`, `colorSpace`, `desynchronized`), CSS in the product's files (`dvh`, `:has`, `@container`, nesting, `color-mix`) against MDN 8.1.14 `css` keys; each hit read by hand.
3. `bcd.txt` regenerated from 8.1.14 and compared byte for byte; `bcd.py`'s two rows checked against MDN keys.
4. m1 against `where-safari-holds-the-asks.md` §13: the page's words versus the source's.
5. m2 to m6 each against its finding.
Ends "ready to merge: branch, commit" or fix rows (blockers only); minors gathered for the end row.

## Resume

2026-12-24 23:35 UTC: 2026-12-24 23:35 UTC: floor rescan reproduced (scan.txt identical at 119 and 120); extended scan (property reads, options, CSS, HTML) finds the slice slider's vertical form needs WebView 124 (MDN), viewport-fit 135, @starting-style iOS 17.5; m1 closed against §13; bcd.txt identical; next: findings.md and rows to docs/queue/APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW/, fix rows appended
2026-12-24 23:31 UTC: claimed. Next: the brief.

## Result

Done: one blocker, not ready to merge. Blind review of PR 838's second fix (`claude/app-features-by-route` `7c7464708`, `a80efbfae`); findings, both scans and their rows in `docs/queue/APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW/`.
Closed: the last review's B1 (`URL.canParse`, 120) and m1 to m6; m1 read against `where-safari-holds-the-asks.md` §13 ("Not read: whether the context was lost a second time"); nothing outside the brief changed; `bcd.txt` recomputed from MDN 8.1.14, byte for byte.
Rescan (*derived*): `scan.py` reproduces both earlier `scan.txt` files exactly; a wider scan (`scan2.py`: every name read, not only called, options as MDN subfeatures, the two pages' HTML and CSS, the decoders' built glue), each row read by hand, finds no JavaScript past the floor beyond what the page already names.
B1 (new): the slice slider is a range input turned upright by CSS (`client/viewer/index.html:64`, `writing-mode: vertical-lr`); MDN gives that for range sliders from WebView 124, not 121–123 or 120 (*source*). On 120–123 it would be laid out sideways in a 2 em column, unusable (*theory*, not run); one finger on the picture still scrolls slices. The page has no CSS need and names no such cost where it says "back to 120".
M1: `viewport-fit=cover` (`index.html:5`) is WebView 135 (*source*); below it the safe-area insets the bar is placed by may not apply in an edge-to-edge shell (*theory*). m1 `@starting-style` iOS 17.5; m2 `::-webkit-slider-thumb` iOS 18; m3 the scanned file list left out the HTML.
Appended: APP-FEATURES-BY-ROUTE-CSS-FIX (B1, M1, m1–m3) and its review. Line doc `docs/lines/app.md` at `ccfbf397b`; within 12 288 bytes on a scratch merge into `claude/app-options`.
Fixtures: reading only; `client/` at `2b7610d05`; MDN 8.1.14 (a third party's summary); no device, emulator or browser run; no gate run: no code changed.
For the owner: the floor fix is right for everything the code calls, but the check had only looked at JavaScript. The page's look is CSS too, and one rule there matters: the slice slider on the right edge is turned upright by a CSS feature Android's web view supports for sliders only from version 124. On 120 to 123 it would come out sideways and squashed, though swiping the picture still changes slices. The fix names the CSS needs and either moves the floor to 124 or says that cost; no route changes.
