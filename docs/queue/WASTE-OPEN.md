state: started
started: 2026-12-22 15:42 UTC
heartbeat: 2026-12-22 15:42 UTC
by: sFsi7nbX
outputs: (none yet)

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

2026-12-22 15:42 UTC: claimed. Next: the brief.

## Result
