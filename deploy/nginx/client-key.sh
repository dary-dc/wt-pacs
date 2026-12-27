#!/bin/sh
# Names ROOT/client under a key of its bytes: the pages name their code at /client/<key>/, and OUT holds nginx's
# location for it, kept for good. Run once per build, after every file of client/ is in place: deploy/README.md.
# usage: deploy/nginx/client-key.sh ROOT OUT    (the image: /srv/wt-pacs /etc/nginx/client-key.conf)
set -eu
root=$(cd "$1" && pwd)
key=$(cd "$root/client" && find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-16)
for page in "$root"/client/viewer/index.html "$root"/client/viewer/list.html; do
  sed -i "s#\"/client/#\"/client/$key/#g" "$page"
done
# `expires`, not add_header, which would drop the server's isolation headers at this level.
cat > "$2" <<CONF
location ^~ /client/$key/ {
    alias $root/client/;
    expires max;
}
CONF
