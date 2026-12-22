# sent-bytes: the run of the sent-bytes protocol on the transports rig

The run of [`docs/transport/evidence/sent-bytes.md`](../../docs/transport/evidence/sent-bytes.md) on GitHub's
`ubuntu-24.04` runners, `.github/workflows/sent-bytes.yml`: the driver, fixture and checks are
[`lab/htj2k-transports/`](../htj2k-transports/README.md)'s; this directory holds what is this protocol's own. Nothing
here is a result.

| file | what |
| --- | --- |
| `plan.json` | the workflow's mode (`off`, `smoke`, `pilot`, `counted`), forms, runs, the page's commit and the driver's `args` (the six arms), read by `lab/htj2k-transports/plan.py` |
| `kernel_link.py` | form `c150-kernel`'s link: a router namespace, two bridged veth ports, `netem` delay with a `tbf` child each way; prints `READY server_netns=…` and, on SIGTERM, the relay's tally lines from the router's counters (§5) |
| `runner-setup.sh` | the kernel link's modules (`sch_netem`, `sch_tbf`, `bridge`, `veth`) on the runner |
| `timeouts.json` | the pilot's visit timeouts per form, amended into the page before the counted rows |
| `rows/` | the rows, committed as they land |
| `fix-plan.json`, `fix-timeouts.json`, `fix-rows/` | the same for [`the-window-from-the-delivered-rate.md`](../../docs/transport/evidence/the-window-from-the-delivered-rate.md), run by `.github/workflows/sent-bytes-fix.yml` on a change of `fix-plan.json` |
| `once-plan.json`, `once-rows/` | the same for [`a-jump-writes-each-frame-once.md`](../../docs/transport/evidence/a-jump-writes-each-frame-once.md), run by `.github/workflows/fill-written-once.yml` on a change of `once-plan.json`, with `fix-timeouts.json`'s timeouts; `summary.py OUT ROWS… --ref WT0` reads it against today's client |

```bash
node lab/htj2k-transports/run.mjs --form c150-kernel --pilot --arms "WT,WT',WT-window,WT-bound,WT-burst,WS" --out lab/sent-bytes/rows/x.jsonl
python3 lab/htj2k-transports/summary.py OUT lab/sent-bytes/rows/c150-run-1.jsonl lab/sent-bytes/rows/c150-run-2.jsonl
```

The server must be the telemetry build with the lab's levers: `cargo build --release -p series-server --features
lab-get,telemetry,lab-levers`.
