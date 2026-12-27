# controllers-same-start: four controller arms of one build, the viewer on eight links

The protocol, the page and the verdict: `claude/work-ledger:docs/queue/CONTROLLERS-SAME-START/`. Nothing here is a result but the rows.

| file | what |
| --- | --- |
| `run.mjs` | the visits: an arm's server, the relay of `--rig`, the page host and a browser, one JSON row a visit |
| `run-all.sh` | every link in the protocol's order, six rounds, one rows file a link; resumes a run cut short |
| `summary.py ROWS...` | the protocol's rule: medians, paired differences, the grid, losses per arm, the two for the phone |
| `rows/<link>.jsonl` | the counted visits; `rows/smoke-not-counted.jsonl` the tool's check before the protocol, not counted |
| `summary-2026-12-27.md` | `summary.py` over the eight rows files |

```bash
export RIG="$(realpath -m ../rig)" SERIES="$(realpath -m ../series16)"   # any two paths outside this tree
git worktree add --detach "$RIG" 751595282 && git -C "$RIG" merge --no-ff b934dbec1   # docs conflicts: keep ours
# in the rig: fetch_openjph.sh, fetch_xxh3.sh, client/transport/ts/build.sh, cargo build --release -p series-server -p pack-series, lab/link-recordings/fetch.sh
python3 "$RIG/lab/release-whole/fixture.py" "$SERIES" OJPH_COMPRESS "$RIG/target/release/pack-series" --frames 16
lab/controllers-same-start/run-all.sh
python3 lab/controllers-same-start/summary.py lab/controllers-same-start/rows/[!s]*.jsonl
```
