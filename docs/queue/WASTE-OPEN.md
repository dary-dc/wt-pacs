state: done
started: 2026-12-22 15:42 UTC
heartbeat: 2026-12-22 16:24 UTC
by: sFsi7nbX
outputs: claude/waste-open 10e7fff00; docs/queue/WASTE-OPEN/page.md; no PR

## Plan

Decided by the brief: area OPEN, link to first picture, counted not timed, on the product's page and server.
1. Theory floor first: the least requests, round trips (dependency depth), bytes of HTML/JS/WASM, transport asks
   and bytes the first picture of one series needs; and the deploy images' least size and start.
2. Count on the real product: the release server and the static host (dev-server.py; nginx's config read for
   parity), a synthetic DBT-like series, headless Chromium driven by Playwright with CDP: every request (URL,
   bytes, initiator, depth in the chain), JS/WASM coverage (fetched and not run before the first picture), the
   server's asks and reads from its own telemetry. Three open variants: cold, warm cache, the list page first.
3. Images: Containerfile layers' sizes and the start path read; built and timed only if docker runs here
   (named in the result if not), else CI's last image run read.
4. One table (resource, floor, counted, ratio); each ratio > 1.2 explained from the code to the function:
   needed or waste. Earlier evidence (opening-order, manifest-preload, dav1d-fetched-on-need, view-worker-start,
   list-preload) cited, not redone.
5. Up to three fix rows with reviews appended to the queue file for clear fixes; else why nothing.
Checked by: the counts' raw rows on claude/waste-open, the script that made them re-runnable, the page's table.

## Resume

2026-12-22 16:22 UTC: 16:45 counts done: 3 rounds cold/warm, rows at claude/waste-open f70997681 lab/page-open/rows/open-counts-2026-12-22.json; images read from the registry manifests. Next: the page docs/queue/WASTE-OPEN/page.md, fix rows (web image on nginx alpine-slim; openjph glue without embind), line doc, done
2026-12-22 15:48 UTC: 16:15 counting script pushed on claude/waste-open (4dd7c4877); next: run it (NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs OUT 3), the floor, the page
2026-12-22 15:42 UTC: claimed. Next: the brief.

## Result

Done. `docs/queue/WASTE-OPEN/page.md`; counts on `claude/waste-open` `10e7fff00` (`lab/page-open/open-counts.mjs`, rows
`lab/page-open/rows/open-counts-2026-12-22.json`), method pushed at `19e251635` before the first count.
Counted on the product's page (TS client, HTJ2K grey-16 ×24, headless Chromium, dev host): cold, 36 requests at the host
(74 in the browser, the rest realms' cache hits), 176.0 KB gz to the first picture, nothing fetched twice, nothing unused
but the reports' offer after the picture; warm, 4 requests. 60 % of the JS runs before the first picture (the rest is the
session's). Ratios over 1.2 explained: requests ×4.0 by unbundled modules (measured free on HTTP/2), warm ×1.33 by the
offer, JS by later actions, the server image by openssl's certificate: needed.
Waste, two fix rows appended with reviews: WEB-IMAGE-SLIM (the web image's nginx base carries a 20.25 MB layer of modules
never loaded; alpine-slim, 26.56 → ~6.31 MB) and OPENJPH-C-ABI (the HTJ2K glue on embind, 14.6 KB gz against ~3.4 on a
C ABI; after DECODER-REPIN). AV1's dav1d and the dial's lookup cited to their rows, not redone.
Limits: counted not timed; AV1 and the WASM client not counted; image start not timed (no daemon); bytes gz derived; server
datagram counts unreliable, unused. Gate stopped at prerequisites (wasm-pack absent); its checks of the change run by hand.
Owner: nothing to decide; the server image's base (29 MB) stays unless a host's first pull matters (page §5).
