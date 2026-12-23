# PR with the exact frame's stream stopped on leaving its slice (PRS)

The trial of [`docs/client/evidence/exact-stream-stopped-on-leaving.md`](../../docs/client/evidence/exact-stream-stopped-on-leaving.md).
The client's lab key `stopOnLeave` cancels an exact ask when the reader leaves its slice; the runner is
`lab/exact-pauses/run.mjs` (arm `PRS`), the servers built as `lab/one-bundle/README.md` says, no bundle of its own.

```bash
git worktree add --detach $TREE <commit> && cd $TREE && git apply lab/one-bundle/log.patch
cargo build --release -p series-server --features lab-levers && ./server/scripts/gen_dev_cert.sh
TREE=$TREE DIR=demo-series REFILL_XJ=1 ARMS=REL,PR,PRS CELLS=nearby:X,nearby:XJ RUNS=12 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs
python3 lab/stop-on-leave/rule.py rows.jsonl
```
