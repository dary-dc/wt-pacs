# Link conditions

The sources and the summaries behind [`docs/transport/link-conditions.md`](../../docs/transport/link-conditions.md).
Nothing fetched is committed; the outputs `out-*.txt` and the per-pair RIPE Atlas rows `pairs-*.tsv` are.

```bash
lab/link-conditions/fetch.sh /tmp/links            # every source, checked against SHA256SUMS
python3 -m venv /tmp/lv && /tmp/lv/bin/pip install pyarrow==27.0.0 numpy==2.6.0 shapely==2.2.0
/tmp/lv/bin/python -I lab/link-conditions/ookla_tiles.py /tmp/links/2026-07-01_performance_{mobile,fixed}_tiles.parquet
python3 -I lab/link-conditions/mlab_stats.py /tmp/links/mlab-*-2024.json
python3 -I lab/link-conditions/atlas_rtt.py /tmp/atlas 2026-12-30 > out-atlas.txt   # ~420 MB of public results
/tmp/lv/bin/python -I lab/link-conditions/by_place.py /tmp/links/ne_10m_admin_0_countries.geojson \
  /tmp/links/2026-07-01_performance_{mobile,fixed}_tiles.parquet > out-by-place.txt   # --options: out-options.txt
```

Cloud regions, read 2026-12-31 (pages that change, so not hashed):
`docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html`,
`aws.amazon.com/about-aws/global-infrastructure/localzones/locations/`, `cloud.google.com/compute/docs/regions-zones`,
`learn.microsoft.com/en-us/azure/reliability/regions-list`, `docs.oracle.com/en-us/iaas/Content/General/Concepts/regions.htm`.
