# rsync's file list for the metadata call (M-R2)

Measures `docs/ingest/rsync-updates.md` §7 M-R2: the bytes rsync sends for the metadata call's file list, for ct and the
synthetic 2 000, with and without `-z`. Results and verdict: that file's §7.1. The protocol was pre-registered on
2026-12-06 before any row (`claude/work-ledger` at `392ca45a5`); it is summarised here.

* **Fixtures.** ct (`../repetition/series.json`, 262 instances, 526 group files) written by the PCS's parser at the commit
  `../parser-output/build.sh` pins; the synthetic 2 000 (4 002 group files) from `../sync/sync.py`'s `synthetic`, written at
  its paths. Each also with every file given its own mtime (`*-spread`): rsync omits a time equal to the previous entry's.
* **Calls.** `rsync -t --cc=xxh128 -ii --files-from=UNIT.list --from0` from the exam directory, UNIT.list every group of the
  series (`docs/ingest/rsync-delivery.md` §6), and `rsync -t -r` of the series directory without the frame directories
  (the shape `rsync-updates.md` §2 estimated). Compression: none, `--zc=zlib`, `--zc=zstd --zl=1`, `-z` alone. Each as a
  dry run (the file list and the protocol's own bytes) and whole, to an empty destination.
* **Counted** by `count.py`, the remote shell: both ends run here and it counts the bytes each way. Three runs a cell,
  the cells rotated run by run.

```bash
python3 ../repetition/fetch.py DATA ct
PARSER=$(../parser-output/build.sh BUILD)
python3 -c "import sys,glob; sys.path.insert(0,'../parser-output'); import measure_parser as m; \
  m.run_parser('$PARSER', sorted(glob.glob('DATA/ct/*.dcm')), 'TREE')"
python3 measure.py .. TREE WORK rows/calls-$(date -u +%F).jsonl --runs 3
python3 summary.py rows/calls-$(date -u +%F).jsonl
```

Needs rsync ≥ 3.2 (for `--zc`) and `../sync/requirements.txt`. Bytes, not time: the host saturates nothing measured.
