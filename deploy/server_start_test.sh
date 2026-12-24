#!/bin/sh
# deploy/server-start.sh's two starts, its paths moved under a temp root and the server a stub that prints its
# arguments behind `timeout`'s duration: with no certificate supplied it mints one, names its hash and restarts on the
# timer; with one, it pins nothing, uses it and runs with no timer.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/certs" "$T/run" "$T/bin"
sed -e "s#/certs/#$T/certs/#g" -e "s#/supplied/#$T/supplied/#g" -e "s#/run/wt-pacs/#$T/run/#g" \
  "$ROOT/deploy/server-start.sh" > "$T/start.sh"
printf '#!/bin/sh\necho "$@"\n' > "$T/bin/series-server"
printf '#!/bin/sh\nprintf "after %%s " "$1"\nshift\nexec "$@"\n' > "$T/bin/timeout"
chmod +x "$T/bin/series-server" "$T/bin/timeout"
failed=0
check() { if [ "$1" = "$2" ]; then echo "ok: $3"; else echo "FAIL: $3 (got '$1', want '$2')"; failed=1; fi; }
field() { sed -n "s/.*\"$1\": \"\([^\"]*\)\".*/\1/p" "$T/run/dev-transport.json"; }

args="$(PATH="$T/bin:$PATH" WT_URL=https://h:4435/ sh "$T/start.sh" --port 4435)"
minted="$(openssl x509 -in "$T/certs/cert.pem" -outform DER | openssl dgst -sha256 | awk '{print $2}')"
check "$(field cert_sha256)" "$minted" "no certificate supplied: the minted one's hash is named"
check "$(field wt_url)" "https://h:4435/" "the transport file names the arm's URL"
check "$(field client)" "ts" "no CLIENT: the transport file names the TypeScript client"
check "$(grep -c ws_url "$T/run/dev-transport.json")" "0" "no WS_URL: no ws_url, so the WebSocket dials the transport's own host and port"
check "$(grep -c reports_url "$T/run/dev-transport.json")" "0" "a minted certificate, which a beacon cannot pin: no reports_url, so the page offers none"
check "$args" "after 9d --series /studies/us_cine_smoke.sbnd --cert-pem $T/certs/cert.pem --key-pem $T/certs/key.pem --port 4435" \
  "the server takes the minted certificate and the arm's flags, and restarts after RESTART_AFTER"
check "$(readlink "$T/certs/serving.pem")" "$T/certs/cert.pem" "the probe's link names the minted certificate"

rm -f "$T/certs/cert.pem" "$T/certs/key.pem"
mkdir -p "$T/supplied"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/supplied/key.pem" \
  -out "$T/supplied/cert.pem" -days 1 -nodes -subj /CN=h 2>/dev/null
args="$(PATH="$T/bin:$PATH" sh "$T/start.sh")"
check "$(grep -c reports_url "$T/run/dev-transport.json") ${args##* }" "0 $T/supplied/key.pem" \
  "VISIT_REPORTS unset, as the exact server runs: no reports_url, no --reports"
args="$(PATH="$T/bin:$PATH" CLIENT=wasm WS_URL=wss://h/ VISIT_REPORTS=1 sh "$T/start.sh")"
check "$(field cert_sha256)" "" "a certificate supplied: no hash, so the browser verifies its chain"
check "$(field ws_url)" "wss://h/id/" "WS_URL: one series' WebSocket under nginx's /id/"
check "$(field client)" "wasm" "CLIENT=wasm: the transport file names it"
check "$args" "after 0 --series /studies/us_cine_smoke.sbnd --cert-pem $T/supplied/cert.pem --key-pem $T/supplied/key.pem --reports /reports" \
  "VISIT_REPORTS=1: the server takes the supplied certificate, with no timed restart, and keeps the visit reports"
check "$(field reports_url)" "https://h/id/visit-report" "WS_URL: the report goes where the WebSocket does, through nginx's /id/"
check "$(ls "$T/certs")" "serving.pem" "nothing minted"
check "$(readlink "$T/certs/serving.pem")" "$T/supplied/cert.pem" "the probe's link names the supplied certificate"
args="$(PATH="$T/bin:$PATH" WT_URL=https://h:4433/ VISIT_REPORTS=1 sh "$T/start.sh")"
check "$(field reports_url)" "https://h:4433/visit-report" "no WS_URL: the report goes to the server's own TCP 4433"
args="$(PATH="$T/bin:$PATH" VISIT_REPORTS=0 sh "$T/start.sh")"
check "$(grep -c reports_url "$T/run/dev-transport.json") ${args##* }" "0 $T/supplied/key.pem" "VISIT_REPORTS=0: no reports_url, no --reports"
check "$(PATH="$T/bin:$PATH" VISIT_REPORTS=yes sh "$T/start.sh" 2>&1 || true)" 'VISIT_REPORTS "yes" is neither 0 nor 1' \
  "VISIT_REPORTS neither 0 nor 1: refused, and said"

# EVERY_SERIES: one --root server over every series of /studies, the default transport file SERIES' own.
rm -rf "$T/supplied" "$T/run"/* && mkdir -p "$T/studies"
for id in a1 b2; do echo BUNDLE >"$T/studies/$id.sbnd"; echo '{"frameCount": 1}' >"$T/studies/$id.metadata.json"; done
mkdir -p "$T/run/gone" && sed -e "s# /studies # $T/studies #" "$T/start.sh" >"$T/every.sh"
cp "$ROOT/scripts/series-root.sh" "$T/bin/series-root.sh"
args="$(PATH="$T/bin:$PATH" EVERY_SERIES=1 SERIES=b2 WT_URL=https://h:4433/ WS_URL=wss://h sh "$T/every.sh")"
check "$args" "after 9d --root $T/run/root --cert-pem $T/certs/cert.pem --key-pem $T/certs/key.pem" "EVERY_SERIES: the server takes the root"
check "$(field wt_url)" "https://h:4433/id/6232" "EVERY_SERIES: the page without ?series= dials SERIES"
check "$(field ws_url)" "wss://h/id/6232" "EVERY_SERIES and WS_URL: each series' WebSocket by its own path"
check "$(cat "$T/run/index.json")" '["a1", "b2"]' "EVERY_SERIES: every series listed"
check "$(ls "$T/run")" "$(printf 'a1\nb2\ndev-transport.json\nindex.json\nroot')" "EVERY_SERIES: what an earlier start left is gone"
# nginx reads the volume as another user: deploy/README.md §Several series.
check "$(stat -c %a "$T/run/dev-transport.json")" "644" "EVERY_SERIES: the default transport file is readable by the web container"
mkdir -p "$T/supplied" && cp "$T/certs/cert.pem" "$T/certs/key.pem" "$T/supplied/"
args="$(PATH="$T/bin:$PATH" EVERY_SERIES=1 VISIT_REPORTS=1 SERIES=b2 WT_URL=https://h:4433/ sh "$T/every.sh")"
check "$(sed -n 's/.*"reports_url": "\([^"]*\)".*/\1/p' "$T/run/a1/dev-transport.json") ${args##* }" "https://h:4433/visit-report /reports" \
  "EVERY_SERIES and a supplied certificate: each series' file names the one reports_url, and the root server keeps them"
rm -rf "$T/supplied"
args="$(PATH="$T/bin:$PATH" SERIES=b2 sh "$T/every.sh")"
check "$(ls "$T/run")" "dev-transport.json" "one series again: the earlier start's series are gone"
check "$(stat -c %a "$T/run/dev-transport.json")" "644" "one series: the transport file is readable by the web container"

# REGISTRY's default and the `server` stage from its FROM down, comments dropped, each COPY's source cut to its last element.
server_stage() {
  awk '/^ARG REGISTRY=/ { print } /^FROM .* AS server$/ { on = 1 } on && /^$/ { exit } on && !/^#/' "$1" \
    | sed -E 's#^COPY (--from=[^ ]+ )?([^ ]*/)?([^ /]+) #COPY \3 #'
}
check "$(server_stage "$ROOT/deploy/Containerfile.prebuilt")" "$(server_stage "$ROOT/deploy/Containerfile")" \
  "Containerfile.prebuilt's server stage is Containerfile's, its binary staged rather than compiled"
# The compose files: one certificate for the page and every server's sessions; on the host's network the exact server takes 4434.
service() { awk -v s="  $2:" '$0 == s { on = 1; next } on && /^ {0,2}[a-z]/ { exit } on' "$1"; }
for s in server exact; do
  check "$(service "$ROOT/deploy/compose.yml" $s | grep -c '"${TLS_DIR:-./no-tls}:/supplied:ro,z"')" "1" "compose: $s reads TLS_DIR at /supplied"
done
check "$(service "$ROOT/deploy/compose.host.yml" exact | grep -c '"--port", "4434"')" "1" "compose.host.yml: the exact server binds 4434 itself"
# The WebSocket through nginx when published, the server's own TCP 4433 on the host's network: deploy/README.md §The WebSocket on 443.
check "$(service "$ROOT/deploy/compose.yml" server | grep -c '4433/tcp')" "0" "compose: the server's TCP 4433 is not published"
check "$(service "$ROOT/deploy/compose.yml" web | grep -c 'WS_UPSTREAM: "server:4433"')" "1" "compose: web tunnels /id/ to the server's listener"
check "$(service "$ROOT/deploy/compose.host.yml" server | grep -c 'WS_URL: "${WS_URL:-}"')" "1" \
  "compose.host.yml: only deploy/.env's WS_URL, set by WT_PORT=443 to the server's own TCP 4433, else no ws_url"
check "$(service "$ROOT/deploy/compose.host.yml" web | grep -c 'WS_UPSTREAM: ""')" "1" "compose.host.yml: no tunnel to a server off web's network"
[ "$failed" = 0 ] && echo "all tests passed"
exit "$failed"
