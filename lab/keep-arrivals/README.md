# Keep arrivals: the reading

KEEP-ARRIVALS-BUILD's first step (`claude/work-ledger:docs/queue-client-2026-12-09.md`): how often a jump throws arrivals away, and how many
bytes are asked again, per data usage preset and relay form. The rule and the result are in the row's status file on
`claude/work-ledger` (`claude/work-ledger:docs/queue/KEEP-ARRIVALS-BUILD.md`).

* `count.patch`: counters only, for a scratch copy of the tree, never the product: every frame the session delivers (to a
  waiter, the fill owing it or not, or no one) and what the downloader's `landed` does with it, into the worker's
  `__arrivals`. It applies to this branch's code; the release's reading used its first form, `git show b3104a55f:lab/keep-arrivals/count.patch`.
* `run.mjs`: cells J1 and J3 of `lab/window-v0/jump.mjs`, the presets as interleaved arms, forms CLEAN, LTE, LOSS, DEEP18.
* `summary.mjs`: per jump, thrown (unread), asked again, savable (asked again after a copy was thrown); the rule's verdict.
* `timing.mjs`: the jump's time of two trees run interleaved (`TREES=P=tree,N=tree`, arms `P:preset`, `AA:preset`, `N:preset`), N / P with its interval and the noise band.

```bash
cp -r . /tmp/count && git -C /tmp/count apply lab/keep-arrivals/count.patch   # plus its target/release and dev cert
TREE=/tmp/count DIR=demo-series ID=dbts_b1-q8-g8 FORMS=CLEAN,LTE,LOSS,DEEP18 RUNS=3 OUT=rows.jsonl \
  NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/keep-arrivals/run.mjs
node lab/keep-arrivals/summary.mjs rows.jsonl
```
