#!/bin/sh
# dash routes.sh: the time check as LIST-ON-SCREEN.md §4.1 states it ([ meta -nt rows ]) against content-check.sh,
# on a folder filled the way deploy/README.md fills STUDIES (rsync -a, which keeps each file's time; cp -a here).
set -eu
here=$(cd "$(dirname "$0")" && pwd); t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
mkdir -p "$t/studies" "$t/src"
write() { : >"$t/studies/rows.sums"; for s in "$t"/studies/*.sbnd; do id=$(basename "$s" .sbnd); echo "$id $(cksum <"$t/studies/$id.metadata.json" | cut -d' ' -f1)" >>"$t/studies/rows.sums"; done; }
timecheck() { for m in "$t"/studies/*.metadata.json; do [ "$m" -nt "$t/studies/rows.sums" ] && { echo "refused"; return; }; done; echo "started"; }
for id in a b; do echo x >"$t/studies/$id.sbnd"; echo "{\"id\":\"$id\"}" >"$t/studies/$id.metadata.json"; done
write; echo "1 fresh: content $(dash "$here/content-check.sh" "$t/studies" 2>&1); time $(timecheck)"
echo x >"$t/src/c.sbnd"; echo '{"id":"c"}' >"$t/src/c.metadata.json"; touch -d '2026-11-20' "$t"/src/*; cp -a "$t/src/." "$t/studies/"
echo "2 a series coded earlier, copied in with its times: content $(dash "$here/content-check.sh" "$t/studies" 2>&1 || true); time $(timecheck)"
write; echo '{"id":"a","v":2}' >"$t/studies/a.metadata.json"; touch -d '2026-11-20' "$t/studies/a.metadata.json"
echo "3 a series replaced by an earlier-coded copy: content $(dash "$here/content-check.sh" "$t/studies" 2>&1 || true); time $(timecheck)"
write; echo "4 the writer run again: content $(dash "$here/content-check.sh" "$t/studies" 2>&1); time $(timecheck)"
