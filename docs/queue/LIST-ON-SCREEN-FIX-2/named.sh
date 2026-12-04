#!/bin/sh
# dash named.sh: the refusal of LIST-ON-SCREEN.md §4.1 as written (sorted lines, comm -3, the ids named) on the cases of
# LIST-ON-SCREEN-FIX-REVIEW/routes.sh plus a series removed; a sketch, not the product.
set -eu
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; mkdir -p "$t/s" "$t/src"
sums() { for sbnd in "$1"/*.sbnd; do id=$(basename "$sbnd" .sbnd); [ -f "$1/$id.metadata.json" ] || continue; echo "$id $(cksum <"$1/$id.metadata.json" | cut -d' ' -f1)"; done | LC_ALL=C sort; }
check() {
  [ -f "$1/index.sums" ] || { echo "refused: index.sums missing"; return; }
  sums "$1" >"$t/now"; LC_ALL=C sort "$1/index.sums" >"$t/was"
  ids=$(LC_ALL=C comm -3 "$t/now" "$t/was" | cut -d' ' -f1 | tr -d '\t' | LC_ALL=C sort -u | tr '\n' ' ')
  [ -z "$ids" ] && echo started || echo "refused: $ids"
}
write() { sums "$t/s" >"$t/s/index.sums"; }
for id in a b; do echo x >"$t/s/$id.sbnd"; echo "{\"id\":\"$id\"}" >"$t/s/$id.metadata.json"; done
echo "0 no sums: $(check "$t/s")"
write; echo "1 fresh: $(check "$t/s")"
echo x >"$t/src/c.sbnd"; echo '{"id":"c"}' >"$t/src/c.metadata.json"; touch -d '2026-11-20' "$t"/src/*; cp -a "$t/src/." "$t/s/"
echo "2 c coded earlier, copied in with its times: $(check "$t/s")"
write; echo '{"id":"a","v":2}' >"$t/s/a.metadata.json"; touch -d '2026-11-20' "$t/s/a.metadata.json"
echo "3 a replaced by an earlier-coded copy: $(check "$t/s")"
write; rm "$t/s/b.sbnd"; echo "4 b removed: $(check "$t/s")"
write; echo "5 the writer run again: $(check "$t/s")"
