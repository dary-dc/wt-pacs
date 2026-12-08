# The run card's new cells, dry-run at their pins (2026-12-08)

PHONE-CARD-COMPLETE, before sitting 2. **No number here is a phone's.** One cloud container (4 cores, x86-64, 15 GB, no GPU),
headless Chromium 158 (Playwright's), software decode only, SwiftShader; the coders from `ingest/tools.sh` (aomenc 3.15.1, dav1d
1.5.4) and `dbts_b1` from `scripts/demo-series.sh`, both at `main`; each cell's tool at the commit the card pins. Run one after
another, nothing else timed beside them (the builds had finished).

| cell | commit | command | time | result |
| --- | --- | --- | --- | --- |
| P, F, M | `claude/us-element` `fb73ee025` | `OUT=... lab/element/phone.sh dry` | 2 min 33 s | green ([`element.log`](element.log)) |
| 5 (cell C, protocol A first) | same | `OUT=... lab/devices/hwclip.sh dry` | 4 min 38 s | green, first attempt ([`hwclip.log`](hwclip.log)) |
| GPU | same | `OUT=... lab/element/gpu_depth.sh dry` | 9 s (clips made before) | green ([`gpu.log`](gpu.log)) |
| C1–C3's decoder per load | same | the committed dry rows' `record_log.py`, then `load_decoders.py`, then `range_cost_summary.py` | seconds | 89 of 89 loads as `expected.json` ([`colour/`](colour/)) |
| 2 at G 8 | `claude/hardware-table` `bff4f67a0` | `make_dbt_units.py BUILD DATA/dbts_b1 --slices 12`, then `node lab/devices/hwdbt.test.mjs --rounds 2` | 1 min, then 7 min 48 s | 24 of 24 ([`hwdbt.log`](hwdbt.log), [`hwdbt/`](hwdbt/)) |
| 12 (sliding arm) | `claude/window-size-trade` `72819d6cd` | `PATH=target/adb-dry:$PATH CDP=http://127.0.0.1:9222 HOST=127.0.0.1 TREE=. DIR=<series> SET=dbts_b1 GS=1 ARMS=S-transfer,S-transfer,S-shared node lab/window-size/run.mjs`, a local headless Chromium on 9222, `adb` stood in by `lab/window-size/adb-dry.py` | 6 min 43 s | three visits whole ([`sliding.jsonl`](sliding.jsonl), [`sliding-summary.txt`](sliding-summary.txt), [`sliding-readings.txt`](sliding-readings.txt)) |

The first `hwdbt.test.mjs` run stopped at its end on a missing `--out` folder (this session's command, not the tool); it was run
again whole. Paths inside the logs are this container's scratch folder.
