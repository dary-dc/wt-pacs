state: started
started: 2026-12-06 17:42 UTC
heartbeat: 2026-12-06 17:48 UTC
by: stuaqt7M
outputs: claude/us-clip-cells b75876964 (protocol 5389e6c48, tools; no run yet)
## Resume

Scope read: docs/reviews-2026-11-27.md section 5 item 8 (on claude/reviews-2026-11-28) names us-dbt-carry items 4 and 6.
Item 6 (the colour view's sizing) is answered since by COLOUR-VIEW-OPTIONS, COLOUR-PIXELS, COLOUR-VIEW-MEASURE and its review:
cite them, measure nothing. Item 4 (the clip's switch, exact alone where G >= b_E x r) has no cell anywhere: this row runs it.

Done: 5389e6c48 on claude/us-clip-cells (from main ab2cc0fb0): docs/client/evidence/clip-delivery-by-rate.md, theory and protocol,
pre-registered before any load.
Done also: b75876964 lab/clip-switch/ (cell.mjs, summary.mjs, summary.test.mjs in the gate, 7 mutants killed), the lab check's
`arrivals` phase. Running: the data fetch (usb_cine's 1.5 GB archive), then ingest/tools.sh and demo-series.sh.
Next: the series (lab/av1/fetch_data.py, ingest/tools.sh, scripts/demo-series.sh demo-series uscine_crc1 uscine_crc2 uscine_crc3
usb_cine), cargo build --release -p series-server -p pack-series, the client bundles; lab/clip-switch/cell.mjs (from
lab/resolution-preview/time.mjs) and an `arrivals` check phase in lab/viewer/check-view.js; run; summary; verdict; review row.
