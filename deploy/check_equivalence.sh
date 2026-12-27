#!/usr/bin/env bash
# The web image must answer exactly as server/dev-server.py does: same status, same three
# isolation headers, same content type, same bytes, on every path the viewer loads; everything
# else a 404; gzip, and no version in its Server header. And the transport's PEM must carry its own chain.
# SERIES is served as the exact series of an optimal-quality series made from its metadata, both by id from the one
# server's `--root` tree as EVERY_SERIES writes it, so the pair's paths are checked too.
# usage: deploy/check_equivalence.sh [--local] [STUDIES_DIR SERIES]   (default: the smoke series)
#        deploy/check_equivalence.sh --cert [PEM]        the PEM check alone
# IMAGE names the web image; RUNTIME is podman, else docker.
# --local runs nginx on this host from the template, so the config is checked without a
# container runtime; the image itself is not.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# A PEM holding one certificate that something else issued leaves the browser to fetch the
# intermediate over AIA on every cold open. docs/ARCHITECTURE.md §What production adds.
cert_chain() {  # pem named
  local pem="$1" named="$2" n subject issuer
  if [ ! -r "$pem" ]; then
    if [ "$named" -eq 1 ]; then printf '  FAIL %-38s no such PEM: %s\n' "cert chain" "$pem"; return 1; fi
    printf '  skip %-38s no such PEM\n' "cert chain"; return 0
  fi
  n=$(grep -c -- '-----BEGIN CERTIFICATE-----' "$pem")
  if [ "$n" -gt 1 ]; then printf '  ok   %-38s %s certificates\n' "cert chain" "$n"; return 0; fi
  subject=$(openssl x509 -in "$pem" -noout -subject -nameopt rfc2253 | cut -d= -f2-)
  issuer=$(openssl x509 -in "$pem" -noout -issuer -nameopt rfc2253 | cut -d= -f2-)
  if [ "$subject" = "$issuer" ]; then
    printf '  ok   %-38s one self-signed certificate\n' "cert chain"
    return 0
  fi
  printf '  WARN %-38s one certificate, issued by "%s"\n' "cert chain" "$issuer"
  printf '       a browser fetches that intermediate over AIA on every cold open; append it\n'
  return 1
}

LOCAL=0
if [ "${1:-}" = "--cert" ]; then cert_chain "${2:-$ROOT/server/dev-cert/cert.pem}" "$(( $# > 1 ))"; exit; fi
if [ "${1:-}" = "--local" ]; then LOCAL=1; shift; fi
STUDIES="$(cd "${1:-$ROOT/fixtures/us_cine_smoke}" && pwd)"
SERIES="${2:-us_cine_smoke}"
if [ "$LOCAL" -eq 0 ]; then
  RUNTIME="${RUNTIME:-$(command -v podman || command -v docker)}"
  IMAGE="${IMAGE:-wt-pacs-web:latest}"
  # The page and nginx files the image carries, against this tree's: deploy/web-files.sh's and the Containerfile's.
  # Its pages are compared without the build key, which they name (deploy/nginx/client-key.sh).
  in_image='cd /srv/wt-pacs && find client -type f ! -path "client/transport/ts/dist/*" ! -path "client/transport/wasm/pkg/*" ! -name "*.html" -exec sha256sum {} + &&
    for f in $(find client -name "*.html"); do sed "s#\"/client/[0-9a-f]\{16\}/#\"/client/#g" "$f" | sha256sum | sed "s#  -\$#  $f#"; done &&
    sha256sum /etc/nginx/templates/wt-pacs.conf.template /etc/nginx/templates/websocket.conf /usr/local/bin/entrypoint.sh /usr/local/bin/client-key.sh /usr/local/bin/keep-client.sh | sed "s#  /.*/#  deploy/nginx/#"'
  in_tree() {
    local t; t=$(mktemp -d)
    "$ROOT/deploy/web-files.sh" "$t" && (cd "$t" && find client -type f -exec sha256sum {} +)
    rm -rf "$t"
    sha256sum deploy/nginx/wt-pacs.conf.template deploy/nginx/websocket.conf deploy/nginx/entrypoint.sh deploy/nginx/client-key.sh deploy/nginx/keep-client.sh
  }
  image=$("$RUNTIME" run --rm --entrypoint sh "$IMAGE" -c "$in_image" 2>/dev/null | LC_ALL=C sort -k2) && [ -n "$image" ] \
    || { echo "no image $IMAGE: docker compose -f deploy/compose.yml build web" >&2; exit 2; }
  stale=$(cd "$ROOT" && diff <(echo "$image") <(in_tree | LC_ALL=C sort -k2) | grep '^[<>]' | awk '{print $3}' | sort -u)
  [ -z "$stale" ] || { printf 'stale image %s, these differ from the tree:\n%s\ndocker compose -f deploy/compose.yml build web\n' \
    "$IMAGE" "$stale" >&2; exit 2; }
fi
PY_PORT=18765
NG_PORT=18766
WT="$(mktemp -d)" SEVERAL="$(mktemp -d)"
printf '{"wt_url": "https://127.0.0.1:4433/", "cert_sha256": "%064d"}\n' 0 > "$WT/dev-transport.json"
python3 -c 'import json, sys; m = json.load(open(sys.argv[1])); print(json.dumps({**m, "codec": "av1", "lossy": {"q": 8, "g": 1, "depth": 8}, "exactSeries": sys.argv[2]}))' \
  "$STUDIES/$SERIES.metadata.json" "$SERIES" > "$SEVERAL/$SERIES-oq.metadata.json"
# Several series by id, as EVERY_SERIES writes them into the transport volume: deploy/README.md §Several series.
for id in several-a several_b "$SERIES"; do cp "$STUDIES/$SERIES.metadata.json" "$SEVERAL/$id.metadata.json"; done
for id in several-a several_b "$SERIES" "$SERIES-oq"; do : >"$SEVERAL/$id.sbnd"; done
sh "$ROOT/scripts/series-root.sh" "$SEVERAL" "$WT" https://127.0.0.1:4433/ "$(printf '%064d' 0)"
chmod 0755 "$WT" "$SEVERAL"
PATHS=(/ /client/viewer/index.html /client/viewer/viewer.js /client/transport/downloader.js /client/decode/decoder.js
       /client/transport/wasm/session-adapter.js
       /client/decode/wasm/built/openjph/openjph.wasm /client/decode/wasm/build/manifest.sha256
       /wt/dev-transport.json /series/metadata "/series/$SERIES/metadata" "/wt/$SERIES/dev-transport.json"
       "/series/$SERIES-oq/metadata" "/wt/$SERIES-oq/dev-transport.json" /nope-404
       "/?series=several-a" /client/viewer/list.js /series/index.json /series/several-a/metadata /wt/several_b/dev-transport.json /series/nope/metadata-404)
# What the image must not answer: the dev server's lab routes, the checkout, the studies themselves.
HIDDEN=(/harness/ /lab/order.mjs /lab/viewer/levers.js /fixtures/us_cine_smoke/metadata.json /server/dev-cert/key.pem /deploy/compose.yml
        "/studies/$SERIES.sbnd" /wt/ /client/contract/run.mjs /client/paint/check.html /lab/painter/painter.js
        /client/viewer/check.mjs /client/telemetry/tap.ts /client/transport/ts/session.ts /client/decode/av1.test.mjs
        /client/decode/wasm/build/build.sh /client/transport/wasm/src/session.rs /client/transport/wasm/Cargo.toml
        /client/transport/wasm/build.sh /client/transport/wasm/pkg/package.json /client/README.md
        /list /series/several.a/metadata /wt/index.json /wt/several-a/metadata.json "/wt/root/id/$(printf several-a | od -An -tx1 | tr -d ' \n').sbnd")

python3 "$ROOT/server/dev-server.py" --port "$PY_PORT" --metadata "$SEVERAL/$SERIES-oq.metadata.json" \
  --transport "$WT/dev-transport.json" --series-dir "$WT" >/dev/null 2>&1 &
PY=$!
if [ "$LOCAL" -eq 1 ]; then
  NG=$(mktemp -d)
  chmod 0755 "$NG"  # nginx started as root reads as nobody
  mkdir -p "$NG/tmp" "$NG/root"
  "$ROOT/deploy/web-files.sh" "$NG/root" || { kill $PY; exit 2; }
  # The image's wasm stage builds these; here they are the tree's build.
  install -D -m 0644 -t "$NG/root/client/transport/wasm/pkg" "$ROOT"/client/transport/wasm/pkg/transport_wasm{.js,_bg.wasm} \
    || { kill $PY; exit 2; }
  "$ROOT/deploy/nginx/client-key.sh" "$NG/root" && "$ROOT/deploy/nginx/keep-client.sh" "$NG/root"
  ln -s "$WT" "$NG/root/wt"
  sed -e 's#\${SERIES}#'"$SERIES-oq"'#g' -e 's#\${TLS_LISTEN}##' -e 's#\${VISIT_REPORT}##' -e 's#\${WEBSOCKET}##' \
    -e 's#\${WT_ORIGINS}#https://127.0.0.1:4433 wss://127.0.0.1:4433#' -e "s#/srv/wt-pacs#$NG/root#g" -e "s#/studies/#$SEVERAL/#g" \
    -e 's#\${HTTP_LISTEN}#127.0.0.1:'"$NG_PORT"'#' "$ROOT/deploy/nginx/wt-pacs.conf.template" > "$NG/server.conf"
  printf 'pid %s/nginx.pid;\nerror_log %s/error.log error;\nevents {}\nhttp {\n  access_log off;\n  default_type application/octet-stream;\n' "$NG" "$NG" > "$NG/nginx.conf"
  for d in client_body proxy fastcgi uwsgi scgi; do printf '  %s_temp_path %s/tmp;\n' "$d" "$NG"; done >> "$NG/nginx.conf"
  printf '  include %s/server.conf;\n}\n' "$NG" >> "$NG/nginx.conf"
  nginx -c "$NG/nginx.conf" || { kill $PY; exit 2; }
  trap 'kill $PY 2>/dev/null; nginx -s stop -c "$NG/nginx.conf" 2>/dev/null; rm -rf "$NG" "$WT" "$SEVERAL"' EXIT
else
  "$RUNTIME" rm -f wtpacs-web-check >/dev/null 2>&1
  "$RUNTIME" run -d --rm --name wtpacs-web-check -e SERIES="$SERIES-oq" \
    -p "127.0.0.1:$NG_PORT:8765" -v "$SEVERAL:/studies:ro,z" -v "$WT:/srv/wt-pacs/wt:ro,z" "$IMAGE" >/dev/null || { kill $PY; exit 2; }
  trap 'kill $PY 2>/dev/null; "$RUNTIME" rm -f wtpacs-web-check >/dev/null 2>&1; rm -rf "$WT" "$SEVERAL"' EXIT
fi

for port in "$PY_PORT" "$NG_PORT"; do
  for _ in $(seq 40); do curl -sf "http://127.0.0.1:$port/" -o /dev/null && break; sleep 0.25; done
done

# The image's pages name their code under the build key (deploy/nginx/client-key.sh); their bytes are compared without it.
KEY=$(curl -s "http://127.0.0.1:$NG_PORT/" | grep -oE '"/client/[0-9a-f]{16}/' | head -1 | cut -d/ -f3)
fail=0
if [ -n "${CERT_PEM:-}" ]; then cert_chain "$CERT_PEM" 1 || fail=1
else cert_chain "$ROOT/server/dev-cert/cert.pem" 0 || fail=1; fi
probe() {  # port path -> "status|coop|coep|corp|ctype|cache-control|sha"
  local url="http://127.0.0.1:$1$2"
  local h; h=$(curl -sS -D- -o /tmp/body.$$ "$url" 2>/dev/null)
  # The image's entrypoint adds the transport's hint to the viewer's page, asserted below.
  case $2 in / | /client/viewer/index.html | "/?series="*) sed -i '/^<link rel="dns-prefetch"/d' /tmp/body.$$ ;; esac
  if [ -n "$KEY" ] && printf '%s' "$h" | grep -qi '^content-type: text/html'; then sed -i "s#\"/client/$KEY/#\"/client/#g" /tmp/body.$$; fi
  local get; get() { printf '%s' "$h" | grep -i "^$1:" | head -1 | tr -d '\r' | cut -d' ' -f2-; }
  printf '%s|%s|%s|%s|%s|%s|%s' \
    "$(printf '%s' "$h" | head -1 | awk '{print $2}')" \
    "$(get cross-origin-opener-policy)" "$(get cross-origin-embedder-policy)" \
    "$(get cross-origin-resource-policy)" \
    "$(get content-type | cut -d';' -f1 | tr -d ' ')" "$(get cache-control)" \
    "$(sha256sum /tmp/body.$$ | cut -c1-12)"
  rm -f /tmp/body.$$
}
for p in "${PATHS[@]}"; do
  a=$(probe "$PY_PORT" "$p"); b=$(probe "$NG_PORT" "$p")
  # An error page's body is the server's own; status and headers are what must match.
  case $p in *404*) a=${a%|*}; b=${b%|*} ;; esac
  if [ "$a" = "$b" ]; then printf '  ok   %-38s %s\n' "$p" "$a"
  else printf '  DIFF %-38s\n    dev-server %s\n    nginx      %s\n' "$p" "$a" "$b"; fail=1; fi
done
# A host of one series: with no index.json in the transport volume, nginx's `/` is the viewer.
mv "$WT/index.json" "$WT/.index.json"
if [ "$(probe "$NG_PORT" /)" = "$(probe "$NG_PORT" /client/viewer/index.html)" ]; then printf '  ok   %-38s %s\n' / "the viewer, with no index.json"
else printf '  DIFF / with no index.json is not the viewer\n'; fail=1; fi
mv "$WT/.index.json" "$WT/index.json"
for p in "${HIDDEN[@]}"; do
  s=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$NG_PORT$p")
  if [ "$s" = 404 ]; then printf '  ok   %-38s 404, not served\n' "$p"
  else printf '  OPEN %-38s %s\n' "$p" "$s"; fail=1; fi
done
# The WASM client's build, the image's own and so not compared: served, isolated, the module as WebAssembly.
for p in transport_wasm.js:text/javascript transport_wasm_bg.wasm:application/wasm; do
  got=$(probe "$NG_PORT" "/client/transport/wasm/pkg/${p%:*}" | cut -d'|' -f1-5)
  if [ "$got" = "200|same-origin|require-corp|same-origin|${p#*:}" ]; then printf '  ok   %-38s %s\n' "pkg/${p%:*}" "$got"
  else printf '  MISS %-38s 200, isolated, %s; got %s\n' "pkg/${p%:*}" "${p#*:}" "$got"; fail=1; fi
done
# Deliberate divergences from dev-server.py, so they are asserted rather than compared. lab/page-open/README.md
gzipped() {  # path -> content-encoding
  curl -sS -H 'Accept-Encoding: gzip' -o /dev/null -D- "http://127.0.0.1:$NG_PORT$1" | grep -i '^content-encoding:' \
    | head -1 | tr -d '\r' | cut -d' ' -f2-
}
large=$(( $(curl -s "http://127.0.0.1:$NG_PORT/series/metadata" | wc -c) > 1024 ))
for p in /client/viewer/viewer.js /client/decode/wasm/built/openjph/openjph.wasm $([ $large -eq 1 ] && echo /series/metadata); do
  enc=$(gzipped "$p")
  if [ "$enc" = "gzip" ]; then printf '  ok   %-38s gzip\n' "$p"
  else printf '  MISS %-38s gzip, got "%s"\n' "$p" "$enc"; fail=1; fi
done
[ $large -eq 1 ] || printf '  skip %-38s under 1 KiB, sent as it is\n' "/series/metadata gzip"
if [ "$LOCAL" -eq 1 ]; then printf '  skip %-38s the image renders them\n' "dns-prefetch to the server"
else
  got=$(curl -s "http://127.0.0.1:$NG_PORT/?series=several-a" | grep -A2 '</title>' | grep -F dns-prefetch | tr '\n' ' ')
  case $got in
    '<link rel="dns-prefetch" href="https://127.0.0.1:4433"> ')
      printf '  ok   %-38s after the title\n' "dns-prefetch to the server" ;;
    *) printf '  MISS %-38s got "%s"\n' "dns-prefetch to the server" "$got"; fail=1 ;;
  esac
fi
# The policy on the page and on a worker's script, naming the one server; the dev host's page differs in connect-src alone.
csp() { curl -sS -o /dev/null -D- "http://127.0.0.1:$1$2" | grep -i '^content-security-policy:' | tr -d '\r' | cut -d' ' -f2-; }
for p in / /client/transport/downloader.js; do
  case $(csp "$NG_PORT" "$p") in
    *"connect-src 'self' https://127.0.0.1:4433 wss://127.0.0.1:4433;"*) printf '  ok   %-38s CSP, connecting to the one server\n' "$p" ;;
    *) printf '  MISS %-38s CSP naming the one server, got "%s"\n' "$p" "$(csp "$NG_PORT" "$p")"; fail=1 ;;
  esac
done
if [ "$(csp "$PY_PORT" / | sed 's/connect-src [^;]*;//')" = "$(csp "$NG_PORT" / | sed 's/connect-src [^;]*;//')" ]; then
  printf '  ok   %-38s %s\n' "CSP on /" "the dev host's, bar connect-src"
else printf '  DIFF %-38s\n    dev-server %s\n    nginx      %s\n' "CSP on /" "$(csp "$PY_PORT" /)" "$(csp "$NG_PORT" /)"; fail=1; fi
server=$(curl -sS -o /dev/null -D- "http://127.0.0.1:$NG_PORT/" | grep -i '^server:' | tr -d '\r' | cut -d' ' -f2-)
if [ "$server" = "nginx" ]; then printf '  ok   %-38s %s\n' "Server header" "$server"
else printf '  MISS %-38s "%s", not "nginx"\n' "Server header" "$server"; fail=1; fi

# The code under the build key: the same bytes and isolation, kept by the browser for good; another key is no build's.
if [ -z "$KEY" ]; then printf '  MISS %-38s the page names no build key\n' /; fail=1
else
  for p in /client/viewer/viewer.js /client/decode/wasm/built/openjph/openjph.wasm; do
    a=$(probe "$NG_PORT" "$p" | cut -d'|' -f1-5,7); b=$(probe "$NG_PORT" "/client/$KEY${p#/client}")
    if [ "$a" = "$(printf '%s' "$b" | cut -d'|' -f1-5,7)" ] && [ "$(printf '%s' "$b" | cut -d'|' -f6)" = "max-age=315360000" ]; then
      printf '  ok   %-38s %s\n' "/client/<key>${p#/client}" "$b"
    else printf '  DIFF %-38s\n    unkeyed %s\n    keyed   %s\n' "/client/<key>${p#/client}" "$a" "$b"; fail=1; fi
  done
  s=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$NG_PORT/client/0123456789abcdef/viewer/viewer.js")
  if [ "$s" = 404 ]; then printf '  ok   %-38s 404, not this build\n' "/client/<another key>/"
  else printf '  OPEN %-38s %s\n' "/client/<another key>/" "$s"; fail=1; fi
fi
[ $fail -eq 0 ] && echo "equivalent on ${#PATHS[@]} paths, ${#HIDDEN[@]} hidden; the WASM client's build served; the code under its key; gzip, the CSP, the Server header and the PEM's chain hold" || echo "NOT equivalent"
exit $fail
