#!/bin/sh
# deploy/nginx/entrypoint.sh, its paths moved under a temp root, envsubst a stub that prints the 443 listen it was given
# and keeps the CSP's origins, nginx one that exits: TLS_ADDR unset, 443 on every address; set, on that address alone;
# anything but an IPv4 address refused; WS_URL's origin joins connect-src, and a WS_URL not wss://host[:port]/ is refused;
# the viewer's page names the transport's origin in a dns-prefetch after its title, once however often it starts.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/templates" "$T/conf.d" "$T/bin" "$T/tls" "$T/srv/client/viewer"
sed -e "s#/etc/nginx/templates/#$T/templates/#g" -e "s#/etc/nginx/conf.d/#$T/conf.d/#g" -e "s#/tls/#$T/tls/#g" -e "s#/srv/wt-pacs/#$T/srv/#g" \
  "$ROOT/deploy/nginx/entrypoint.sh" > "$T/entrypoint.sh"
: > "$T/templates/wt-pacs.conf.template" && : > "$T/tls/cert.pem" && : > "$T/tls/key.pem"
printf '#!/bin/sh\ncat >/dev/null\nprintf "%%s" "$WT_ORIGINS" > "%s/origins"\nprintf "%%s" "${TLS_LISTEN%%%% ssl*}"\n' "$T" > "$T/bin/envsubst"
printf '#!/bin/sh\nexit 0\n' > "$T/bin/nginx"
chmod +x "$T/bin/envsubst" "$T/bin/nginx"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
served() { cp "$ROOT/client/viewer/index.html" "$T/srv/client/viewer/index.html"; rm -f "$T/conf.d/default.conf"; env -u TLS_ADDR -u WS_URL -u WT_URL PATH="$T/bin:$PATH" "$@" sh "$T/entrypoint.sh" 2>"$T/err" && cat "$T/conf.d/default.conf"; }

check "$(served)" "listen 443" "TLS_ADDR unset: 443 on every address, as the published port reaches it"
check "$(served TLS_ADDR=192.0.2.7)" "listen 192.0.2.7:443" "TLS_ADDR set, web on the host's network: 443 on that address alone"
check "$(served TLS_ADDR='0.0.0.0:80; root /' || echo refused)" "refused" "TLS_ADDR not an address: the container refuses to start"
check "$(cat "$T/err")" 'TLS_ADDR "0.0.0.0:80; root /" is not an IPv4 address' "and says why"
origins() { served "$@" >/dev/null && cat "$T/origins"; }
check "$(origins WT_URL=https://pacs.example:4433/)" "https://pacs.example:4433 wss://pacs.example:4433" \
  "WT_URL on 4433, no WS_URL: the transport's origins alone"
check "$(origins WT_URL=https://pacs.example/ WS_URL=wss://pacs.example:4433/)" \
  "https://pacs.example wss://pacs.example wss://pacs.example:4433" "WT_URL on 443, WS_URL on 4433: the WebSocket's origin too"
check "$(origins WT_URL=https://pacs.example/ "WS_URL=wss://pacs.example/; script-src *" || echo refused)" "refused" \
  "a WS_URL that is not wss://host[:port]/: the container refuses to start"
check "$(cat "$T/err")" 'WS_URL "wss://pacs.example/; script-src *" is not wss://host[:port]/' "and says why"

PAGE="$T/srv/client/viewer/index.html"
hints() { grep -A2 '</title>' "$PAGE" | tail -n +2 | grep -F dns-prefetch; }
served >/dev/null
check "$(hints)" '<link rel="dns-prefetch" href="https://127.0.0.1:4433">' "WT_URL unset: the default transport's origin after the title"
served WT_URL=https://pacs.example.org:4433/ >/dev/null
check "$(hints)" '<link rel="dns-prefetch" href="https://pacs.example.org:4433">' "WT_URL: its origin, port kept, path dropped"
check "$(grep -c '<link rel="preload"' "$PAGE")" "$(grep -c '<link rel="preload"' "$ROOT/client/viewer/index.html")" "the rest of the page kept"
env -u TLS_ADDR -u WS_URL PATH="$T/bin:$PATH" WT_URL=https://b.example:4433/ sh "$T/entrypoint.sh" >/dev/null 2>"$T/err"
env -u TLS_ADDR -u WS_URL PATH="$T/bin:$PATH" WT_URL=https://b.example:4433/ sh "$T/entrypoint.sh" >/dev/null 2>"$T/err"
check "$(grep -c dns-prefetch "$PAGE")" 1 "a restart: one hint, not one per start"
check "$(hints)" '<link rel="dns-prefetch" href="https://b.example:4433">' "and the restart's origin"
check "$(served 'WT_URL=https://a.example"><script>/' || echo refused)" "refused" "a WT_URL whose origin is not a host and port: refused"
check "$(cat "$T/err")" 'WT_URL "https://a.example"><script>/" has no https origin' "and says why"
exit $failed
