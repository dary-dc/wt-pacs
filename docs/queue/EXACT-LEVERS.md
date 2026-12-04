state: started
started: 2026-12-04 09:06 UTC
heartbeat: 2026-12-04 10:54 UTC
by: uxdzVjUC
outputs: claude/exact-levers (06b9b29d8 and on): the three levers off by default, lab/exact-levers/ (runner, floors, predictions, summary)
## Resume
Done: the levers built at fa25b18a0 (pause in controller/consumer/downloader, warm in decoder.js via viewer.js, the 38 400 B start as EXACT_SERVER_ARGS on demo-pair.sh); floors and predictions committed before any row at 06b9b29d8 (lab/exact-levers/README.md).
Done: loopback (240 rows) and 18 Mbit/s 46 ms 20 ms (200 rows), 0 failed, summaries beside the rows; the drop-log diagnostic (rows/18m-46-20-drops-1204.*). Running (2026-12-04 10:33 UTC): queue 800 ms, rows to lab/exact-levers/rows/18m-46-800-1204.jsonl. Next: its summary, README Results and verdict, docs/lines/client.md, gate --quick, this file done.
Setup from empty: PATH=$PWD/lab/av1/.venv/bin:$PATH scripts/demo-series.sh OUT dbts_b1; lab/av1/.venv/bin/python lab/exact-levers/warm.py ingest/.build lab/av1/data/dbts_b1 lab/exact-levers/warm; cargo build --release -p series-server; bash client/decode/wasm/fetch_openjph.sh; bash client/transport/ts/build.sh; then the commands of lab/exact-levers/README.md.
## Result
