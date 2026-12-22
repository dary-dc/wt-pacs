# The view's fill paused while an exact frame is owed (EXACT-PAUSES-FILL)

`run.mjs` runs `docs/design/exact-behind-fill.md` §5 (`claude/exact-behind-fill` `050087d5b`) on the relay of
`lab/read-ahead/run.mjs`: arms REL, P, B, PB, PR and, under wider, PK; cells nearby X and XJ, wider X, XK and XJ; four forms;
Williams order. The arms, cells, readings, rule and limits: [`docs/client/evidence/exact-frame-behind-the-fill.md`](../../docs/client/evidence/exact-frame-behind-the-fill.md).

The tree it runs (`TREE`) is this branch with `lab/ranked-deep-cause/log.patch` applied and the server built with
`--features lab-levers` (B's `--send-window-follows-cwnd`), its dev certificate made:

```bash
git worktree add --detach $TREE <commit> && cd $TREE && git apply lab/ranked-deep-cause/log.patch
cargo build --release -p series-server --features lab-levers && ./server/scripts/gen_dev_cert.sh
TREE=$TREE DIR=demo-series RUNS=10 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs
python3 lab/exact-pauses/summary.py rows.jsonl          # each arm against the release
REF=P python3 lab/exact-pauses/summary.py rows.jsonl    # against P: whether B, R or P' adds to it
```

`summary.py`'s last column says `faster` or `slower` when the interval excludes zero; for bytes sent twice read it as fewer or more.
