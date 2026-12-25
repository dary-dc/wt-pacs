# One downloader against the release (the final check)

`run.mjs` runs the protocol of [`docs/client/evidence/exact-frames-as-further-indexes.md`](../../docs/client/evidence/exact-frames-as-further-indexes.md)
§The final check: arm REL, the release as it serves a pair (two servers, two downloaders), against arm OD, this branch
(one server under `--root`, one downloader), each from its own tree with `log.patch` applied and its server built; cells
X and XJ; forms LTE and LOSS of `28c873d82:lab/exact-pauses/run.mjs` on `lab/scripts/link_impair.py`; arms alternated by
`lab/order.mjs`. `rule.py` gives the verdict, form by form.

```bash
for t in $REL $OD; do (cd $t && git apply lab/one-downloader-check/log.patch 2>/dev/null || git apply $OD/lab/one-downloader-check/log.patch
  cargo build --release -p series-server && ./server/scripts/gen_dev_cert.sh --if-needed); done
REL=$REL OD=$OD DIR=demo-series RUNS=6 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node $OD/lab/one-downloader-check/run.mjs
python3 $OD/lab/one-downloader-check/rule.py rows.jsonl
```

`DIR` holds `dbts_b1-q8-g8` and `dbts_b1` as `scripts/demo-series.sh` writes them.
