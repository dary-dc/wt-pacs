# The next run after its run's frames: REL against FIX

The protocol of [`docs/client/evidence/next-run-after-its-frames.md`](../../docs/client/evidence/next-run-after-its-frames.md).
`fix-arm.patch` adds the arm FIX to `lab/exact-pauses/run.mjs` of `claude/one-downloader-trial` (`2f051f131`): the page from a
second tree, `TREE_FIX`, served on port 8767. `TREE_FIX` is `TREE` with the fix's own hunk (`19cec357c`'s diff to
`client/transport/downloader.js`) and nothing else; the 12-23 rows took `19cec357c`'s whole file, `claude/release-v0`'s
downloader, instead (the page's §Correction).

```bash
git worktree add --detach $TREE 2f051f131 && git worktree add --detach $TREE_FIX 2f051f131
(cd $TREE && git apply lab/one-bundle/log.patch $OLDPWD/lab/next-run/fix-arm.patch)
(cd $TREE_FIX && git apply lab/one-bundle/log.patch && git diff 19cec357c~1 19cec357c -- client/transport/downloader.js | git apply)
cd $TREE && cargo build --release -p series-server --features lab-levers && ./server/scripts/gen_dev_cert.sh
scripts/demo-series.sh demo-series dbts_b1
TREE=$TREE TREE_FIX=$TREE_FIX DIR=demo-series ARMS=REL,FIX FORMS=LTE CELLS=nearby:X RUNS=12 OUT=rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs
python3 $OLDPWD/lab/next-run/summary.py rows.jsonl
```
