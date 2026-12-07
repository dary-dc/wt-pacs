#!/bin/bash
# Two leaves of one test authority swapped across a server restart, a page open on demand across it: deploy/README.md
# §Why each step, *Renewal*. Needs the release `series-server` and `pack-series`, and the authority trusted in Chromium's NSS store
# (`certutil`; the script prints the command). Appends to lab/cert-swap/rows/<date>.tsv: run, phase, the serial's last
# byte on TCP, ms from the stop to the new server's TLS answer, the check's exit code.
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"
W="${W:-$(mktemp -d)}" OUT="$R/lab/cert-swap/rows/$(date -u +%F).tsv" RUNS="${RUNS:-5}" BAD="${BAD:-}"
cd "$W"
ca() { openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ca.key -out ca.pem -days 2 -nodes \
  -subj /CN=wt-pacs-test-ca -addext basicConstraints=critical,CA:TRUE -addext keyUsage=critical,keyCertSign 2>/dev/null; }
leaf() {
  openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$1.key" -out "$1.csr" -nodes -subj /CN=127.0.0.1 2>/dev/null
  printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=IP:127.0.0.1\n' > ext
  openssl x509 -req -in "$1.csr" -CA ca.pem -CAkey ca.key -CAcreateserial -days 2 -out "$1.leaf" -extfile ext 2>/dev/null
  cat "$1.leaf" ca.pem > "$1.pem"
}
[ -f ca.pem ] || { ca; leaf a; leaf b; echo "trust it: certutil -d sql:\$HOME/.pki/nssdb -A -t C,, -n wt-pacs-test-ca -i $W/ca.pem"; exit 0; }
# BAD=1: the second leaf self-signed, which the page must refuse: the check's own mutant.
[ -n "$BAD" ] && openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout b.key -out b.pem -days 2 -nodes \
  -subj /CN=127.0.0.1 -addext subjectAltName=IP:127.0.0.1 2>/dev/null
mkdir -p frames tls
for i in 000 001 002; do cp "$R/client/contract/frames/grey-16.j2c" "frames/$i.htj2k"; done
d="$(cat "$R/client/contract/frames/grey-16.xxh3")"
printf '{"frameCount": 3, "codec": "htj2k", "photometric": "MONOCHROME2", "modality": "OT", "window": {"center": [30000], "width": [60000], "function": "LINEAR"}, "digests": {"algorithm": "xxh3-64", "frames": ["%s", "%s", "%s"]}}\n' "$d" "$d" "$d" > metadata.json
"$R/target/release/pack-series" --metadata metadata.json --frames frames --output grey.sbnd >/dev/null
printf '#!/bin/sh\nexec %s --webtransport-developer-mode "$@"\n' "${CHROME:-/opt/pw-browsers/chromium-1243/chrome-linux64/chrome}" > chrome
chmod +x chrome
for run in $(seq "$RUNS" | sed "s/^/${BAD:+bad}/"); do
  port=$((4500 + RANDOM % 400)) page=$((8800 + RANDOM % 100))
  cp a.pem tls/cert.pem && cp a.key tls/key.pem
  printf '{"wt_url": "https://127.0.0.1:%s/", "cert_sha256": "", "client": "ts"}\n' "$port" > transport.json
  serve="$R/target/release/series-server --series $W/grey.sbnd --cert-pem $W/tls/cert.pem --key-pem $W/tls/key.pem --port $port --websocket"
  serial() { echo | timeout 3 openssl s_client -connect "127.0.0.1:$port" 2>/dev/null | openssl x509 -noout -serial 2>/dev/null | tail -c 3; }
  setsid $serve >> server.log 2>&1 & echo $! > server.pid
  until [ -n "$(serial)" ]; do sleep 0.05; done
  printf '%s\tbefore\t%s\t\t\n' "$run" "$(serial)" >> "$OUT"
  python3 "$R/server/dev-server.py" --port "$page" --metadata metadata.json --transport transport.json > page.log 2>&1 & host=$!
  # What deploy/renew.sh does to TLS_DIR, then the restart; setsid, since the check kills this command's group.
  cat > restart.sh <<STEP
cp $W/b.pem $W/tls/.c && mv -f $W/tls/.c $W/tls/cert.pem && cp $W/b.key $W/tls/.k && mv -f $W/tls/.k $W/tls/key.pem
t0=\$(date +%s%N); kill -TERM \$(cat $W/server.pid); while kill -0 \$(cat $W/server.pid) 2>/dev/null; do sleep 0.01; done
setsid $serve >> $W/server.log 2>&1 & echo \$! > $W/server.pid
until echo | timeout 1 openssl s_client -connect 127.0.0.1:$port 2>/dev/null | grep -q BEGIN; do sleep 0.01; done
printf '%s\tgap\t\t%s\t\n' "$run" "\$(( (\$(date +%s%N) - t0) / 1000000 ))" >> "$OUT"
echo transport=ok
sleep 600
STEP
  sleep 1
  rc=0; (cd "$R" && CHROME_PATH="$W/chrome" node client/viewer/check.mjs --url "http://127.0.0.1:$page/" --fill 0 --restart "sh $W/restart.sh") || rc=$?
  printf '%s\tafter\t%s\t\t%s\n' "$run" "$(serial)" "$rc" >> "$OUT"
  kill "$host" "$(cat server.pid)" 2>/dev/null || true
done
