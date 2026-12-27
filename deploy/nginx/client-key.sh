#!/bin/sh
# Names ROOT/client by a key of its bytes: the pages name their code at /client/<key>/, and ROOT/client.key holds the key
# for keep-client.sh. Run once per build, after every file of client/ is in place: deploy/README.md §The client under its key.
# usage: deploy/nginx/client-key.sh ROOT    (the image: /srv/wt-pacs)
set -eu
root=$(cd "$1" && pwd)
key=$(cd "$root/client" && find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-16)
for page in "$root"/client/viewer/index.html "$root"/client/viewer/list.html; do
  sed -i "s#\"/client/#\"/client/$key/#g" "$page"
done
printf '%s\n' "$key" > "$root/client.key"
