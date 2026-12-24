#!/bin/sh
# deploy/nginx/entrypoint.sh, its paths moved under a temp root, envsubst a stub that prints the 443 listen it was given
# and keeps the CSP's origins, nginx one that exits: TLS_ADDR unset, 443 on every address; set, on that address alone;
# anything but an IPv4 address refused; WS_URL's origin joins connect-src, and a WS_URL not wss://host[:port]/ is refused.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/templates" "$T/conf.d" "$T/bin" "$T/tls"
sed -e "s#/etc/nginx/templates/#$T/templates/#g" -e "s#/etc/nginx/conf.d/#$T/conf.d/#g" -e "s#/tls/#$T/tls/#g" \
  "$ROOT/deploy/nginx/entrypoint.sh" > "$T/entrypoint.sh"
: > "$T/templates/wt-pacs.conf.template" && : > "$T/tls/cert.pem" && : > "$T/tls/key.pem"
printf '#!/bin/sh\ncat >/dev/null\nprintf "%%s" "$WT_ORIGINS" > "%s/origins"\nprintf "%%s" "${TLS_LISTEN%%%% ssl*}"\n' "$T" > "$T/bin/envsubst"
printf '#!/bin/sh\nexit 0\n' > "$T/bin/nginx"
chmod +x "$T/bin/envsubst" "$T/bin/nginx"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
served() { rm -f "$T/conf.d/default.conf"; env -u TLS_ADDR -u WS_URL -u WT_URL PATH="$T/bin:$PATH" "$@" sh "$T/entrypoint.sh" 2>"$T/err" && cat "$T/conf.d/default.conf"; }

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
exit $failed
