state: started
started: 2026-12-22 15:30 UTC
heartbeat: 2026-12-22 15:48 UTC
by: zv6m1v1p
outputs: claude/waste-client 8a5abc31b; page docs/queue/WASTE-CLIENT/page.md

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
