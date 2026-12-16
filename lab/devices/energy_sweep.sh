#!/usr/bin/env bash
# How often the cell calls each verdict on a modelled battery, 20 seeds a cell (derived, not measured). docs/decode/hardware.md §24.3
set -euo pipefail
E="$(dirname "$0")/energy.py"; W=$(mktemp -d)
echo '{"prefer-hardware":"x","prefer-software":"y"}' > "$W/arms.json"
echo "delta_mw load_sd step_uah update_s rounds measure verdict count"
for delta in 0 50 100 200; do for load in 0.01 0.03; do for step in 1000; do for upd in 10; do
  for seed in $(seq 1 20); do
    python3 "$E" synthetic "$W/r" --arms "$W/arms.json" --rounds 6 --power-mw "prefer-hardware=1000,prefer-software=$((1000 + delta))" \
      --load-sd $load --step-uah $step --update-s $upd --seed $seed > /dev/null
    python3 "$E" read "$W/r" | grep -- "prefer-hardware - prefer-software" | sed -E "s/^(\w+) .*: (.*)$/\1 \2/" | sed "s/^/$delta $load $step $upd 6 /"
  done | sort | uniq -c | awk '{c=$1; $1=""; print substr($0,2), c}'
done; done; done; done
