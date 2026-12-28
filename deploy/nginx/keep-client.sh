#!/bin/sh
# Serves this build's client under its key, ROOT/kept/<key>, and keeps the build before it there for a tab still open on it.
# usage: deploy/nginx/keep-client.sh ROOT    (the web container's start: /srv/wt-pacs, kept/ its volume)
set -eu
kept="$1/kept" key=$(cat "$1/client.key")
mkdir -p "$kept"
[ -d "$kept/$key" ] || { rm -rf "$kept/.new" && cp -R "$1/client" "$kept/.new" && mv "$kept/.new" "$kept/$key"; }
touch "$kept/$key"
ls -1t "$kept" | tail -n +3 | while read -r old; do rm -rf "${kept:?}/$old"; done
