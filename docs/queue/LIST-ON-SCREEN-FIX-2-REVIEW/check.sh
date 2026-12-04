#!/bin/sh
# dash check.sh STUDIES: the start's refusal as LIST-ON-SCREEN.md §4.1 now writes it, inside series-root.sh's walk of served ids
# (an id 1 to 22 of A-Z a-z 0-9 _ -, with its metadata); a sketch written from the text, not from named.sh.
set -eu
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
[ -f "$1/index.sums" ] || { echo "refused: index.sums missing"; exit 1; }
for sbnd in "$1"/*.sbnd; do
  id=$(basename "$sbnd" .sbnd)
  [ -f "$1/$id.metadata.json" ] || continue
  printf '%s' "$id" | grep -Eqx '[A-Za-z0-9_-]{1,22}' || continue
  echo "$id $(cksum <"$1/$id.metadata.json" | cut -d' ' -f1)"
done | LC_ALL=C sort >"$t/now"
LC_ALL=C sort "$1/index.sums" >"$t/was"
ids=$(LC_ALL=C comm -3 "$t/now" "$t/was" | tr -d '\t' | cut -d' ' -f1 | LC_ALL=C sort -u | tr '\n' ' ')
[ -z "$ids" ] || { echo "refused: $ids"; exit 1; }
echo started
