state: started
started: 2026-12-22 16:28 UTC
heartbeat: 2026-12-22 16:33 UTC
by: t7sovzWM
outputs: (none yet)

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
