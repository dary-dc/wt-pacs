# E: the exact frames as entries N..2N−1 of the view's one bundle

The trial of [`docs/client/evidence/one-connection-for-both-series.md`](../../docs/client/evidence/one-connection-for-both-series.md)
§Under the new goal §5, its page [`docs/client/evidence/exact-frames-as-further-indexes.md`](../../docs/client/evidence/exact-frames-as-further-indexes.md).
The store is the one bundle of `docs/client/evidence/one-downloader-design.md` §2 (`claude/one-downloader-design` `70ed6d753`), made here
rather than paired at the server's open: the wire, the planner, the ranks and the client see the same indexes either way.

* `one-bundle.mjs`: `<view>.sbnd`'s N entries, then its exact series' N, as `<exact>-one.sbnd`.
* The server's lab flag `--exact-from N` (`lab-levers`): a fill with no end stops at N − 1; an ask `≥ N` keeps the fill, ranks
  under the view's asks and over the fill, and its write leaves the session's loop.
* Since `claude/exact-own-file` the server has no `--exact-from`: the exact series stays in its own file, named by the session's
  `?exact=` under `--root` (arm `EF` of `run.mjs`); arm `E` takes `SERVER_BIN_ONE`, a build of `a7a7cad43` or earlier.
* The page's lab key `oneDownloader`: the exact frames asked as `N + i` on the view's downloader, one OpenJPH decoder of their own.
* `log.patch`: the lines `lab/ranked-deep-cause/session.mjs` reads, on this tree (that directory's patch no longer applies).
* `rule.py`: §5's rule, form by form.
* `press.py`: per visit, the view connection's cwnd and losses at the exact frame's write and at the jump, and PRS's exact connection over the jump (`rows/press.txt`).
* `tail-trace.patch`, after `log.patch` on `claude/pr-stop-on-leave` `3c720971d`: `trace.patch`'s stamps, each ask's rank, quinn's cwnd, losses and congestion events at each frame written and each stream acknowledged or stopped, arm `ES` (E with `stopOnLeave`), and `SERVER_ARGS`, added to every server's.

```bash
node lab/one-bundle/one-bundle.mjs demo-series dbts_b1-q8-g8 dbts_b1-one
git worktree add --detach $TREE <commit> && cd $TREE && git apply lab/one-bundle/log.patch
cargo build --release -p series-server --features lab-levers && ./server/scripts/gen_dev_cert.sh
TREE=$TREE DIR=demo-series ARMS=REL,PR,E CELLS=nearby:X,nearby:XJ RUNS=12 OUT=rows.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/exact-pauses/run.mjs
python3 lab/one-bundle/rule.py rows.jsonl
```

The link relay no longer counts bytes; a visit's bytes are quinn's `udp_tx_bytes`, summed over its sessions (C's arm still
reads the relay's count, now absent).
