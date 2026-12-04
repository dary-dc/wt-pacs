#!/bin/sh
# A sketch, not the product: the start's check keyed on content, not time. $1 is STUDIES; the writer is
# assumed to have written $1/rows.sums, one line "<id> <cksum of <id>.metadata.json>" a series, in the order the
# shell's glob lists them. Exit 1, by name, when any served series is missing, extra or changed.
set -eu
now=""
for sbnd in "$1"/*.sbnd; do
  id=$(basename "$sbnd" .sbnd)
  [ -f "$1/$id.metadata.json" ] || continue
  now="$now$id $(cksum <"$1/$id.metadata.json" | cut -d' ' -f1)
"
done
[ -f "$1/rows.sums" ] || { echo "rows file missing" >&2; exit 1; }
[ "$now" = "$(cat "$1/rows.sums")
" ] || { echo "rows file is not the served folder's" >&2; exit 1; }
echo started
