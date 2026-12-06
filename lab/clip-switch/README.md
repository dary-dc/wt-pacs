# clip-switch

A clip's delivery against the link's rate: `?delivery=exact` and `?delivery=view` at k × *G*\*, *G*\* the exact series'
mean frame bytes × the clip's rate. The question, the theory, the protocol and the results:
[`docs/client/evidence/clip-delivery-by-rate.md`](../../docs/client/evidence/clip-delivery-by-rate.md).

```bash
lab/av1/.venv/bin/python lab/av1/fetch_data.py lab/av1/data.json lab/av1/data uscine_crc1 uscine_crc2 uscine_crc3 usb_cine
ingest/tools.sh && scripts/demo-series.sh demo-series uscine_crc1 uscine_crc2 uscine_crc3 usb_cine
cargo build --release -p series-server
NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/clip-switch/cell.mjs demo-series rows/cell-DATE.jsonl
node lab/clip-switch/summary.mjs rows/cell-DATE.jsonl
```

`cell.mjs` reads each frame's decode-and-store time through the lab check's `arrivals` phase (`lab/viewer/check-view.js`),
so the page runs with `?check=1` and the check's own protocol runs after the fill, outside the times read.
`summary.test.mjs` (in the gate) holds the reading to the protocol's rules on made-up rows.
