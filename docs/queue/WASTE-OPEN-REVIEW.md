state: done
started: 2026-12-22 16:28 UTC
heartbeat: 2026-12-22 16:44 UTC
by: t7sovzWM
outputs: claude/work-ledger 3b5950c6e; docs/queue/WASTE-OPEN-REVIEW/findings.md; no PR

## Plan

Decided by §Reviews: blind review of a measurement (WASTE-OPEN), not merged; ends "ready to merge" or fix rows.
1. Page before first count: the method commit 19e251635 against the rows' commit f70997681 (git log order and dates).
2. Rows say what the page says: read lab/page-open/rows/open-counts-2026-12-22.json against page.md's table.
3. Recompute: requests, bytes gz, JS coverage share, ratios from the rows by a short script; any mismatch is a finding.
4. Rerun the counting script here once (NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs OUT 3) if it runs;
   the claim's scope checked against the fixtures (TS client, HTJ2K grey-16 x24, headless Chromium, dev host).
5. Arms below their best: the floor's derivation and each 'needed' verdict read to the function in code; the two fixes'
   numbers (nginx slim sizes, embind glue) recomputed from the manifests / built files where reachable.
6. Findings to docs/queue/WASTE-OPEN-REVIEW/findings.md; blockers append fix rows and reviews.
Checked by: the recompute script and its output pushed beside the findings.

## Resume

2026-12-22 16:33 UTC: 16:55 image manifests and glue sizes confirmed; build done. Next: rerun NODE_PATH=$(npm root -g) node lab/page-open/open-counts.mjs $SCRATCH/rerun 1, then findings
2026-12-22 16:30 UTC: 16:40 plan pushed; rows read: raw 541.2 KB, JS 122.1/202.0 recomputed; cold gz recomputes 174.1 not 176.0; visit-report counted inside 'to first'; list-first variant missing. Next: image manifests, glue sizes, rerun script, findings
2026-12-22 16:28 UTC: claimed. Next: the brief.

## Result

Done, blind; not merged (the row's rule). Findings `docs/queue/WASTE-OPEN-REVIEW/findings.md` at `3b5950c6e`, with
`recompute.py`, its output, and one rerun's rows (identical host request sets, cold 36 and warm 4).
Confirmed: raw 541.2 KB; JS run before the picture 122.1 of 202.0 KB (59-63 % over visits); nothing twice on the wire;
fix A's sizes from Docker Hub (alpine 25.99 / 25.81 MB amd64/arm64, alpine-slim 5.74 / 6.10, index = 1.29.8) and fix
B's glue (55 574 B against dav1d's 10 779). WEB-IMAGE-SLIM and OPENJPH-C-ABI stand as written.
Corrected in place on WASTE-OPEN's page: cold bytes 174.1 KB gz, not 176.0; the visit-report offer sits inside every
"to the first picture" count (35 cold, 3 warm = the floor); the request floor counts the hasher (10); the planned
list-first variant was not counted. Process: predictions were not pushed before the first count (counts deterministic,
no number moves).
Fixtures: TS client, one HTJ2K grey-16 series x24, headless Chromium on a dev host over HTTP/1.0, counted not timed.
No fix row. Owner: the page called the many requests free on HTTP/2; the same measured line says carrying the
first scripts in the page took about one round trip off the first frame (lab page, HTTP/2 and HTTP/3), opt-in. Whether
to take it is already your open decision (docs/ARCHITECTURE.md §Open, the opt-in rows of the session open).
