#!/usr/bin/env bash
# Times two pack-series binaries on one series, interleaved A B B A, each run from no dirty pages.
# docs/disk-layout/README.md §The writer.
#
#   lab/pack-durability/time.sh BEFORE AFTER FRAMES_DIR OUT_DIR PAIRS > rows.csv
set -euo pipefail
before=$1 after=$2 frames=$3 out=$4 pairs=$5
mkdir -p "$out"
cat "$frames"/* >/dev/null
echo "pair,arm,ms"
for ((i = 0; i < pairs; i++)); do
  arms="before after"
  ((i % 2)) && arms="after before"
  for arm in $arms; do
    bin=$before
    [[ $arm == after ]] && bin=$after
    rm -f "$out/s.sbnd"
    sync
    t0=$(date +%s%N)
    "$bin" --metadata "$frames/metadata.json" --frames "$frames" --output "$out/s.sbnd" >/dev/null
    t1=$(date +%s%N)
    echo "$i,$arm,$(((t1 - t0) / 1000000))"
  done
done
rm -f "$out/s.sbnd"
