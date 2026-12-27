# controllers-same-start: four controller arms of one build, the viewer on eight links

The protocol, the page and the verdict: `docs/queue/CONTROLLERS-SAME-START/` on `claude/work-ledger`. Nothing here is a result but the rows.

| file | what |
| --- | --- |
| `run.mjs` | the visits: an arm's server, the relay of `--rig`, the page host and a browser, one JSON row a visit |
| `run-all.sh` | every link in the protocol's order, six rounds, one rows file a link; resumes a run cut short |
| `summary.py ROWS...` | the protocol's rule: medians, paired differences, the grid, losses per arm, the two for the phone |
| `rows/<link>.jsonl` | the counted visits; `rows/smoke-not-counted.jsonl` the tool's check before the protocol, not counted |
| `summary-2026-12-27.md` | `summary.py` over the eight rows files |

```bash
git worktree add --detach /home/user/rig 751595282 && git -C /home/user/rig merge --no-ff b934dbec1   # docs conflicts: keep ours
# in the rig: fetch_openjph.sh, fetch_xxh3.sh, client/transport/ts/build.sh, cargo build --release -p series-server -p pack-series, lab/link-recordings/fetch.sh
python3 /home/user/rig/lab/release-whole/fixture.py /home/user/series16 OJPH_COMPRESS /home/user/rig/target/release/pack-series --frames 16
RIG=/home/user/rig SERIES=/home/user/series16 lab/controllers-same-start/run-all.sh
python3 lab/controllers-same-start/summary.py lab/controllers-same-start/rows/[!s]*.jsonl
```
