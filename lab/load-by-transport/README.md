# load-by-transport

The run of [`docs/server/evidence/load-by-transport.md`](../../docs/server/evidence/load-by-transport.md) §5, with its
amendments, on GitHub's `ubuntu-24.04` runners: `.github/workflows/load-by-transport.yml` runs what `plan.json`'s mode
says (`off`, `smoke`, `pilot`, `counted`); `ws-dead-reader.yml` and `ws-tunnel-dead-reader.yml` run `fix` (§A4) and
`tunnel-smoke`, `tunnel` (§A5, nginx's WebSocket tunnel from `deploy/nginx/` in the server's namespace). Nothing here is a result; the page holds them.

| file | what |
| --- | --- |
| `run.mjs` | the driver: per visit a fresh link and server, N sessions at once, the arms in a seeded Williams order; rows to `--out` as they land |
| `readings.mjs` | the arms, the orders (`main`, `second`, `hold`, `trace`, `tunnel`, `pilot`) and the readings as functions; `readings.test.mjs` tests them |
| `link.py` | the kernel link of `sent-bytes.md` §5 in its four forms: `clean`, `r1`, `bursts`, `police` |
| `flood.py` | the pilot's flood, TCP and UDP at N × 20 Mbit/s (standard library) |
| `fill.html`, `fill.js` | one browser session over the product's downloader: `fill`, `idle` or `reconnect`, every frame's SHA-256 checked |
| `series.sh` | the series (transport-waste.md §3's exact one) into `.series/`, with each frame's SHA-256 |
| `summary.py` | the rows as the page's tables and §5's verdicts (`aa_rule.py --bar 0.05`) |
| `plan.json`, `plan.py` | the workflow's mode and its jobs |
| `rows/` | the rows, committed as they land |

```bash
cargo build --release -p series-server --features telemetry,lab-levers
cargo build --release -p native-client --bin native-fill && cargo build --release -p pack-series
bash client/transport/ts/build.sh --product && lab/load-by-transport/series.sh
NODE_PATH="$(npm root -g)" node lab/load-by-transport/run.mjs --link clean --order main --run 1 --out /tmp/rows.jsonl
python3 lab/load-by-transport/summary.py lab/load-by-transport/rows/counted
```

The kernel link needs `veth`, `bridge`, `sch_netem`, `sch_tbf`, `act_police` and `cls_matchall`, and unprivileged
user namespaces (`runner-setup.sh`).
