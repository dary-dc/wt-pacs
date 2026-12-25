# tcp-controllers: each transport under each controller, through the transports rig

The run of [`docs/transport/evidence/tcp-controllers.md`](../../docs/transport/evidence/tcp-controllers.md) on GitHub's
`ubuntu-24.04` runners, `.github/workflows/tcp-controllers.yml` (on a change of `plan.json` on `claude/tcp-controllers`).
The driver, fixture and checks are [`lab/htj2k-transports/`](../htj2k-transports/README.md)'s; this directory holds what is
this protocol's own. Nothing here is a result.

| file | what |
| --- | --- |
| `plan.json` | the workflow's mode (`off`, `smoke`, `pilot`, `counted`), forms, runs, the page's commit, the job minutes per mode and the driver's `args` (the six arms) |
| `timeouts.json` | the pilot's visit timeouts per form, amended into the page before the counted rows |
| `summary.py OUTDIR ROWS…` | §7's tables: per form, metric and pair the median ratio and `aa_rule.py`'s verdict, with the bytes, drops and server CPU |
| `rows/` | the rows, committed as they land |

```bash
node lab/htj2k-transports/run.mjs --form r1-40 --pilot --arms "WT,WT',WT-cubic,WT-delivered,WS,WS-cubic" --out lab/tcp-controllers/rows/x.jsonl
python3 lab/tcp-controllers/summary.py OUT lab/tcp-controllers/rows/*run*.jsonl
```

The server is the telemetry build with the lab's levers: `cargo build --release -p series-server --features lab-get,telemetry,lab-levers`.
