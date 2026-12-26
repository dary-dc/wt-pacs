# The want on the wire, against today's messages

[`docs/transport/evidence/want-on-the-wire.md`](../../docs/transport/evidence/want-on-the-wire.md): the far jump's rig
([`../far-jump/`](../far-jump/README.md)) with two links, one series, and the server's tally of what it wrote. Nothing
here is proposed for the product.

| file | what |
| --- | --- |
| `series.mjs` | the fixture: `dbts_b1`'s 50 exact frame sizes as padded 16×16 HTJ2K codestreams, its metadata `dbts_b1`'s size |
| `run.mjs` | the visits, arms interleaved by `lab/order.mjs`; one row a visit; an arm ending in `+` reaches a server with the addendum's send window, `A-bound` one under `--congestion bbr-bound` |
| `forms.mjs` | the one want written three ways over `wantOrder`, and the messages a gesture sends under each send rule; `--check` traces the list's 27 on RETURN; nothing run on a link |
| `fours.py` | the fours on each link, cell and arm, against the relay's drops, the asks written and fills |
| `summary.py` | each link and cell, each arm: step waits, messages and bytes up, bytes sent for each byte needed |
| `gestures.py` | the gestures' trial (`docs/design/evidence/list-every-gesture.md` §10): the stop's wait, bytes up, frames passed over, frames twice |
| `jump_line.py` | the jumped frame's line of time from the server's stamps (`docs/design/evidence/list-small-jump.md`): `--wire` every frame's time on the wire, `--ratio` two arms' medians |
| `begin_line.py` | from the jump's gesture to its frame's begin: the page's write, the server's read, and where the walk held it (`docs/design/evidence/list-jump-begin.md`) |
| `twice.py` | the I arm's frames written twice on BURST: which copy the page handed on, and the steps without the second copies |
| `rows/` | the rows, committed as they land; `walk-*.jsonl` the server walk's frames twice, before and at its fix (`docs/design/evidence/list-with-a-bound.md` §2); `unsent-check.jsonl` the bound's reading at each frame begun (§3); `small-jump-*.jsonl` the stamps and the rank's repair (`list-small-jump.md`); `jump-begin*.jsonl` the begin's stamps and the bound's repair (`list-jump-begin.md`) |

```bash
cargo build --release -p series-server -p pack-series --features series-server/lab-levers
./server/scripts/gen_dev_cert.sh --if-needed
node lab/want-message/series.mjs /tmp/wm && target/release/pack-series --metadata /tmp/wm/metadata.json \
  --frames /tmp/wm/frames --output /tmp/wm/series.sbnd
BASE=$PWD DIR=/tmp/wm RUNS=4 OUT=lab/want-message/rows/counted.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/summary.py lab/want-message/rows/counted.jsonl
# the addendum, C at its best:
BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=A,C,C+,A+ CELLS=RETURN,SCROLL OUT=lab/want-message/rows/best.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/summary.py lab/want-message/rows/best.jsonl
# why A lands in fours on r150: each visit also keeps landings, asks written, the path line and the relay's drops
BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=A,A+ CELLS=RETURN LINKS=r150,r40 OUT=lab/want-message/rows/fours.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/fours.py lab/want-message/rows/fours.jsonl
# the fours under `bbr-bound`
BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=A,A-bound,A+ CELLS=RETURN,SCROLL LINKS=r150 OUT=lab/want-message/rows/bound.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/fours.py lab/want-message/rows/bound.jsonl
# the gestures' trial, set 1 (sets 2 and 3: list-every-gesture.md §10)
BASE=$PWD DIR=/tmp/wm RUNS=4 ARMS=S,A4,W,LA,N CELLS=RUN,FLICK,JUMPS STEP_MS=15000 OUT=lab/want-message/rows/gestures.jsonl NODE_PATH=$(npm root -g) node lab/want-message/run.mjs
python3 lab/want-message/gestures.py lab/want-message/rows/gestures.jsonl --steps
# the jumped frame's stamps, Chromium off the relay's core; LR-before the binary before the rank's repair
BASE=$PWD DIR=/tmp/sm RUNS=6 ARMS=LR-before,LR,A4 CELLS=SMALL LINKS=r150 QUEUED=1 BEFORE_BIN=/tmp/series-server-before OUT=lab/want-message/rows/small-jump-repair.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/want-message/run.mjs
python3 lab/want-message/jump_line.py lab/want-message/rows/small-jump-repair.jsonl --ratio LR/LR-before LR/A4
# where the jump's begin waits (the small-frame series: FRAMES=600 FRAME_BYTES=50000 SIDE=400 node lab/want-message/series.mjs /tmp/sm, then pack-series as above)
BASE=$PWD DIR=/tmp/sm FIXTURE=small-600x50000 RUNS=8 ARMS=A4,LR CELLS=SMALL LINKS=r150 QUEUED=1 OUT=lab/want-message/rows/jump-begin.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/want-message/run.mjs
python3 lab/want-message/begin_line.py lab/want-message/rows/jump-begin.jsonl
```
