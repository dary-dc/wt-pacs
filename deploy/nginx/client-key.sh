#!/bin/sh
# Writes OUT, the nginx lines that serve ROOT/client under a key of its bytes, the page naming its code there,
# so a deploy that changes any file is a new key and no browser runs a cached module of the last one.
# usage: deploy/nginx/client-key.sh ROOT OUT    (the image: /srv/wt-pacs /etc/nginx/client-key.conf)
set -eu
root=$(cd "$1" && pwd)
key=$(cd "$root/client" && find . -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-16)
# `off`: a 304 from the page file's own validators would keep a browser on the old key (stale-client-code.md).
# `expires`, not add_header, which would drop the server's isolation headers here; it sends nothing on an error.
cat > "$2" <<CONF
location ^~ /client/$key/ {
    alias $root/client/;
    expires max;
}
sub_filter '"/client/' '"/client/$key/';
sub_filter_once off;
sub_filter_last_modified off;
CONF
