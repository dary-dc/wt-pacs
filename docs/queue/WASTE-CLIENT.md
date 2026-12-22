state: done
started: 2026-12-22 15:30 UTC
heartbeat: 2026-12-22 15:53 UTC
by: zv6m1v1p
outputs: claude/waste-client 0acec6f46 (rows 8a5abc31b); docs/queue/WASTE-CLIENT/page.md; no PR (the brief names none)

## Plan

Decided: for `client/transport`, `client/view`, `client/viewer`, each resource's floor (theory) against what the product
does (counted) over one session (open, scroll, jump, fill, stop); every ratio over 1.2 named needed or waste down to the
function; a waste with a clear fix gets a fix row and its review (at most three).
Options, simplest first: (1) count with the product's own counters (`?telemetry=1`, the downloader's and store's
counters) in headless Chromium against a local server on a synthetic fixture; (2) where it has no counter, count in the
check script from outside the product (wrap `postMessage`/`fetch`/OPFS in the page and workers by an init script, the
product unchanged); (3) only where neither reaches, read the code and label it theory.
Ruled out: timing anything (counts only, the brief); a phone or the lab host (the file's rules).
Checked: the page (decision, outcomes, predictions) pushed before the first counted run, its commit cited; raw rows
committed on `claude/waste-client`; the table recomputed by a script from them; a blind review row exists already.

## Resume

2026-12-22 15:48 UTC: 15:55 UTC: counted run done (rows 8a5abc31b on claude/waste-client), page results pushed; next: append the three fix rows and reviews to docs/queue-measure-2026-12-22.md, the line doc, a draft PR, then done
2026-12-22 15:40 UTC: 15:41 UTC: page pushed (4d3275440, times fixed a6800e5f7+) before the counted run; harness 94178ce35 on claude/waste-client; running: count.mjs --rounds 5 --out lab/waste-client/rows/2026-12-22.jsonl (fixture: lab/waste-client/make_series.sh DIR 600); next: table.py, page Results, fix rows
2026-12-22 15:39 UTC: 16:45 UTC: page pushed (4d3275440) before any counted run; harness c17bfbb2e on claude/waste-client; next: counted run, 5 rounds: NODE_PATH=$(npm root -g) node lab/waste-client/count.mjs --series <ct600>/ct.sbnd --rounds 5 --out lab/waste-client/rows/2026-12-22.jsonl (fixture: lab/waste-client/make_series.sh <dir> 600)
2026-12-22 15:34 UTC: 16:05 UTC: plan pushed; built server, fixture generator lab/waste-client/make_series.sh (600 frames 512² CT, running), writing the CDP count harness lab/waste-client/count.mjs; next: page.md pushed before the first counted run
2026-12-22 15:30 UTC: claimed. Next: the brief.

## Result

Counted (not timed) one reading session (open, 30 steps, jump, fill, 5 s still; then a warm reopen), 5 rounds, on the product unchanged, probed over CDP: `docs/queue/WASTE-CLIENT/page.md` (pushed 15:38 before the counted run 15:41), rows `lab/waste-client/rows/2026-12-22.jsonl` on `claude/waste-client` `8a5abc31b`, table by `lab/waste-client/table.py`.
Fixture: 600 synthetic CT-like 512² 12-bit lossless HTJ2K frames (158.2 MB), loopback, 4-core container, Chromium 159 headless, TS client, preset nearby; no phone, no lossy link, no WASM client, no AV1 or exact pair.
Within 1.05× of the floor: frames and bytes on the wire (600, 158.2 MB; 631 once, the ended run's frames resent), decodes = puts (600), wants (1 for the whole scroll), memory (264 MiB vs 256), OPFS writes/reads (600/600).
Waste, fix rows appended with reviews (need this row's review): WANT-ORDER-ONCE — `controller.js` `#arrived` re-sorts the whole order 2–3× a frame landed (1 792 `wantOrder` calls vs 33; 57 % of the view worker's busy CPU samples); KEPT-PASS-ON-NEED — `downloader.js` `serveKept` scans the whole decode order on every event (1 803 passes, 810 776 callbacks; 26 % cold, 38 % reopen of the downloader's busy samples); CACHE-WRITE-NO-COPY — `cache.js` `store` copies every frame's bytes to append the 8-byte digest (158 MB a cold visit).
Needed or below the bar: `take` copy (open owner decision on BYOB), the cache's hash (decided), the `cached` message (5th a frame), the stall watch re-armed each arrival (3 %); prediction R11 refuted: one stall-watch wake-up ≈3 s after the fill (left to the stall row already queued). Paint's window table rebuilt every paint is WASTE-DECODE's P6.
Gate not run here: its prerequisites need the WASM client build (wasm-pack), absent in this container; CI does not run on this branch. Comment budget passed; the line doc is 12 286 bytes.
Plain words: the data the client moves, decodes and keeps is what the session needs. The CPU is not: the view worker re-sorts the series' order for every arriving frame (over half its work during a fill, on the thread that paints), the downloader re-scans its want on every event, and the cache makes one needless copy a frame. Each fix must prove by an interleaved run that it slows nothing. Container counts only; no phone time is claimed.
