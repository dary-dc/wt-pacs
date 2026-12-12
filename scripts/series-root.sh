#!/bin/sh
# Every series of STUDIES under one `series-server --root OUT/root`, and the files a static host serves for each:
# OUT/<id>/metadata.json, OUT/<id>/dev-transport.json naming the series' own URL, OUT/<id>/clip.mp4 where STUDIES holds
# <id>.mp4, and OUT/index.json listing the ids.
# client/README.md §The viewer, *Several series*
#   scripts/series-root.sh STUDIES OUT WT_URL CERT_SHA256 [CLIENT] [WS_URL]    STUDIES holds <id>.sbnd and <id>.metadata.json
set -eu
# A static host reads these as another user: deploy/README.md §Several series.
umask 022
STUDIES=$1 OUT=$2 WT_URL=${3%/} HASH=$4 CLIENT=${5:-ts} WS_URL=${6:-}
mkdir -p "$OUT/root/id"
ids=""
for sbnd in "$STUDIES"/*.sbnd; do
  id=$(basename "$sbnd" .sbnd)
  [ -f "$STUDIES/$id.metadata.json" ] || continue
  # A server's segment is a coded UID, at most 44 of `0-9 A-Z _ a-z ~`: the id's bytes in hex. docs/WIRE.md §Naming the series
  if ! printf '%s' "$id" | grep -Eqx '[A-Za-z0-9_-]{1,22}'; then
    echo "series-root: $id skipped — an id is 1 to 22 of letters, digits, _ and -" >&2
    continue
  fi
  coded=$(printf '%s' "$id" | od -An -tx1 | tr -d ' \n')
  ln -sfn "$(cd "$STUDIES" && pwd)/$id.sbnd" "$OUT/root/id/$coded.sbnd"
  mkdir -p "$OUT/$id"
  cp "$STUDIES/$id.metadata.json" "$OUT/$id/metadata.json"
  if [ -f "$STUDIES/$id.mp4" ]; then cp "$STUDIES/$id.mp4" "$OUT/$id/clip.mp4"; else rm -f "$OUT/$id/clip.mp4"; fi
  ws=""; [ -z "$WS_URL" ] || ws=$(printf ', "ws_url": "%s/id/%s"' "${WS_URL%/}" "$coded")
  printf '{"wt_url": "%s/id/%s"%s, "cert_sha256": "%s", "client": "%s"}\n' "$WT_URL" "$coded" "$ws" "$HASH" "$CLIENT" >"$OUT/$id/.dev-transport.json"
  mv -f "$OUT/$id/.dev-transport.json" "$OUT/$id/dev-transport.json"
  ids="$ids${ids:+, }\"$id\""
done
printf '[%s]\n' "$ids" >"$OUT/.index.json"
mv -f "$OUT/.index.json" "$OUT/index.json"
