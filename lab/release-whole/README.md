# release-whole: three commits' viewers, run as a reader meets them

The protocol: `docs/queue/RELEASE-NEXT-WHOLE/protocol.md` on `claude/work-ledger` at `91becd76a`. Nothing here is a result.

| file | what |
| --- | --- |
| `fixture.py OUT OJPH_COMPRESS PACK_SERIES` | the synthetic series: 64 frames of 1024×1024 at 12 bits, lossless HTJ2K, digests, `sizes.json` |
| `run.mjs` | the visits: each arm's page and server behind `lab/scripts/link_impair.py`, one JSON row a visit |
| `summary.py ROWS` | the protocol's verdict: each arm's median, and each pair's median difference with its count of worse rounds |
| `rows/` | the rows, one file a link; `edge.jsonl` the host's edge (2 Gbit/s: 17 of 18 visits void) |
| `rows/first-flight-*.jsonl` | one build, four server flags: `docs/queue/FIRST-PICTURE-UNDER-CUBIC-RESTART/protocol.md` on `claude/work-ledger` |
| `rows/relay-bytes-balance.jsonl` | one round of `open` and `jump` on cellular, `cubic-restart` and `bbr`, with the sent bytes and the kernel's drops: `docs/queue/RELAY-BYTES-BALANCE/page.md` on `claude/work-ledger` at `dffbd8027` |
| `rows/first-flight-pause-q50.jsonl`, `rows/first-flight-q{10,32}.jsonl` | the same arms after a pause, a restart, behind 10 and 32 packets (`--queue-pkts`; 50 is the relay's default): `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE/protocol.md` on `claude/work-ledger` at `0091547fc` |

```bash
for a in v0:2c2fc1849 g13:f85ee6319 next:edf816bd5; do git worktree add --detach /tmp/rnw/${a%%:*} ${a#*:}; done
# in each tree: the TS client (--product), fetch_openjph.sh, fetch_xxh3.sh, cargo build --release -p series-server -p pack-series
python3 lab/release-whole/fixture.py /tmp/rnw/series OJPH_COMPRESS /tmp/rnw/target-next/release/pack-series
NODE_PATH=$(npm root -g) node lab/release-whole/run.mjs --arms v0=/tmp/rnw/v0:/tmp/rnw/target-v0,g13=/tmp/rnw/g13:/tmp/rnw/target-g13,next=/tmp/rnw/next:/tmp/rnw/target-next \
  --series /tmp/rnw/series --link cellular --rounds 5 --out lab/release-whole/rows/cellular.jsonl
```
