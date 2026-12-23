#!/usr/bin/env bash
# The fetch arm's dry run on one host: S's phone configuration (h3.py phone_config) in a local nginx with HTTP/3 behind the
# relay, headless Chromium; rebinds (moved), a cut (died), the fill under rebinds (whole and short), Alt-Svc alone (the
# round void by the counting rule), the two-worker control; fetch-summary's verdicts printed. docs/transport/evidence/h3-fetch.md
# §The rule for the phone's cells with S
#
#   NGINX_BIN=<nginx 1.29 with --with-http_v3_module> lab/session-survival/fetch_dry.sh [rounds] [out-dir]
# A packaged binary unpacked but not installed needs its compiled-in /var/cache/nginx and /var/log/nginx to exist.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
ROUNDS="${1:-2}"
OUT="${2:-$(mktemp -d)}"
NGINX="${NGINX_BIN:-nginx}"
mkdir -p "$OUT"
T="$(mktemp -d)"
chmod 755 "$T"
PIDS=()
CFG=client/dev-transport.json
[[ -f $CFG ]] && cp "$CFG" "$T/cfg.bak"
cleanup() {
  for p in "${PIDS[@]:-}"; do kill "$p" 2>/dev/null || true; done
  [[ -f $T/nginx.pid ]] && kill "$(cat "$T/nginx.pid")" 2>/dev/null || true
  if [[ -f $T/cfg.bak ]]; then cp "$T/cfg.bak" "$CFG"; else rm -f "$CFG"; fi
  rm -rf "$T"
}
trap cleanup EXIT
trap "exit 143" TERM INT

"$NGINX" -V 2>&1 | grep -q -- --with-http_v3_module || { echo "fetch_dry.sh: $NGINX has no HTTP/3"; exit 2; }
"$NGINX" -v 2>&1 | tee "$OUT/nginx-version.txt"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout "$T/key.pem" \
  -out "$T/cert.pem" -days 2 -nodes -subj '/CN=localhost' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1' 2>/dev/null
SPKI=$(openssl x509 -in "$T/cert.pem" -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64)

SRV=$((30000 + RANDOM % 5000)) IN=$((35000 + RANDOM % 5000)) CTRL=$((40000 + RANDOM % 5000))
HTTP=$((45000 + RANDOM % 5000))
# S's phone configuration, its paths and port moved to this host's, its Alt-Svc naming the relay's port.
python3 - "$T" "$SRV" "$IN" <<'EOF'
import json, os, struct, sys
from pathlib import Path
sys.path.insert(0, "lab/host")
import h3
t, srv, relay = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
frames = [os.urandom(102_400) for _ in range(40)]
meta = json.dumps({"frameCount": len(frames)}).encode()
table, at = b"", 16 + 12 * len(frames) + len(meta)
for f in frames:
    table += struct.pack("<QI", at, len(f))
    at += len(f)
(t / "studies").mkdir()
(t / "studies" / "dry.sbnd").write_bytes(struct.pack("<4sIII", b"SBND", 1, len(meta), len(frames)) + table + meta + b"".join(frames))
h3.content(["dry"], t / "studies", t / "srv")
(t / "logs").mkdir()
for workers in (1, 2):
    conf = (h3.phone_config(workers).replace("4434", srv).replace(f'h3=":{srv}"', f'h3=":{relay}"')
            .replace("/tmp/h3.pid", f"{t}/nginx.pid").replace("/results/", f"{t}/logs/").replace("/tls/", f"{t}/")
            .replace("root /srv/h3;", f"root {t}/srv;"))
    # This host has neither the build's default user nor its temp directories.
    temps = " ".join(f"{k}_temp_path {t}/{k};" for k in ("client_body", "proxy", "fastcgi", "uwsgi", "scgi"))
    conf = "user nobody nogroup;\n" + conf.replace("http {", "http {\n    " + temps, 1)
    (t / f"nginx-{workers}.conf").write_text(conf)
EOF
chmod -R a+rX "$T"
python3 lab/scripts/link_impair.py --udp "$IN:$SRV" --tcp "$IN:$SRV" --control-port "$CTRL" --rate-kbit 5000 \
  --queue-pkts 200 > "$OUT/relay.log" 2>&1 &
PIDS+=("$!")
python3 server/dev-server.py --port "$HTTP" --transport "$CFG" > /dev/null 2>&1 &
PIDS+=("$!")
echo "{\"wt_url\": \"https://127.0.0.1:$IN/\", \"cert_sha256\": \"\"}" > "$CFG"

s_start() {
  "$NGINX" -c "$T/nginx-$1.conf" -p "$T" -g "daemon off;" 2>>"$OUT/nginx-stderr.log" &
  echo "$!" > "$T/nginx.pid.shell"
  sleep 1
  echo "$(date -u +%FT%TZ) S started, worker_processes $1" | tee -a "$OUT/starts.log"
}
s_stop() {
  kill "$(cat "$T/nginx.pid.shell")" 2>/dev/null || true
  sleep 1
  echo "$(date -u +%FT%TZ) S stopped" | tee -a "$OUT/starts.log"
}

QUIC="--origin-to-force-quic-on=127.0.0.1:$IN --ignore-certificate-errors-spki-list=$SPKI"
run() { NODE_PATH="${NODE_PATH:-$(npm root -g)}" node lab/session-survival/handover_dry.mjs --base "http://127.0.0.1:$HTTP" \
  --control "$CTRL" --rounds "$ROUNDS" --arms fetch --series dry --out "$OUT/rows.jsonl" "$@"; }

s_start 1
CHROME_ARGS="$QUIC" run --events rebind,rebind --at 3,6
CHROME_ARGS="$QUIC" run --events cut --at 3
CHROME_ARGS="$QUIC" run --events rebind --at 2 --pace 0
CHROME_ARGS="$QUIC" run --events rebind --at 2 --pace 0 --fill 30
CHROME_ARGS="--ignore-certificate-errors-spki-list=$SPKI" run --events rebind,rebind --at 3,6 --rounds 1
s_stop
s_start 2
CHROME_ARGS="$QUIC" run --events rebind,rebind --at 3,6 --rounds 4
s_stop

python3 - "$T/logs" "$OUT" <<'EOF'
import sys
from pathlib import Path
sys.path.insert(0, "lab/host")
import h3
logs, out = Path(sys.argv[1]), Path(sys.argv[2])
h3.write_logs(logs, out, phone=True)
EOF
python3 lab/session-survival/handover.py fetch-summary "$OUT/rows.jsonl" "$OUT/access.log" "$OUT/error.log" | tee "$OUT/summary.txt"
echo "rows in $OUT"
