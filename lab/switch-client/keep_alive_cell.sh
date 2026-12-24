#!/usr/bin/env bash
# The keep-alive cell (docs/native/evidence/client-keep-alive.md): C0, C0 with a keep-alive and E-err, each a fill on
# Wi-Fi lost by emulate.sh, ROUNDS rounds in an order shuffled by SEED; one directory of rows per run.
#   keep_alive_cell.sh OUT ROUNDS SEED
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
FILL="--ask fill --frames 0-63 --timeout-s 60"
declare -A ARMS=(
  [C0]="--mode none $FILL"
  [C0-ka]="--mode none --keep-alive-ms 1500 $FILL"
  [E-err]="--mode migrate --trigger stall $FILL"
)
python3 -I -c 'import random, sys
rng = random.Random(int(sys.argv[2]))
print(f"# seed {sys.argv[2]}")
for r in range(int(sys.argv[1])):
    arms = ["C0", "C0-ka", "E-err"]
    rng.shuffle(arms)
    print(r, *arms, sep="\t")' "$2" "$3" >"$OUT/order.tsv"
grep -v '^#' "$OUT/order.tsv" | while read -r round arms; do
  for arm in $arms; do
    run="$OUT/$round-$arm"
    timeout 120 "$HERE/emulate.sh" "$run" ${ARMS[$arm]} >"$run.log" 2>&1
    rm -rf "$run/series" "$run/key.pem" "$run/cert.pem"
    echo "$round $arm: $(awk -F'\t' '$2 == "end" { print $5 }' "$run/rows.tsv")"
  done
done
