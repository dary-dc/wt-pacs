#!/usr/bin/env bash
# The native phone plan's A5: run.sh's first visit, 5 rounds, the shell in its fallback form (LINK=fallback), the page's
# WebTransport dial met by silence. DROP=port (no sudo): its wt_url names SILENT_PORT, bound here and never answered;
# DROP=rule: the server's UDP port dropped on this host by a firewall rule added here and removed at exit (sudo);
# DROP=0: neither. Void when silent and the server's log shows a QUIC session.
#   lab/viewer-shell/android/udp_dropped.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   as run.sh, OUT=, APK=, ROUNDS= too
#   docs/native/evidence/viewer-in-app-shell.md §A network that drops UDP
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DROP="${DROP:-port}"
SILENT_PORT=4434
case $DROP in 0 | port | rule) ;; *) echo "DROP is 0, port or rule, not $DROP" >&2; exit 2 ;; esac
missing=()
for tool in adb openssl git python3 $([[ $DROP == rule ]] && echo sudo iptables); do
  command -v "$tool" >/dev/null || missing+=("$tool")
done
for built in "${CARGO_TARGET_DIR:-$ROOT/target}/release/series-server" "${CARGO_TARGET_DIR:-$ROOT/target}/release/loopback-relay" \
  "$ROOT/client/transport/ts/dist/ws-session.js"; do
  [[ -f $built ]] || missing+=("$built (built by §On a phone's commands)")
done
[[ -n ${APK:-} || -n ${GRADLE:-} ]] || missing+=("APK= the kit's, or GRADLE= to build one")
[[ ${#missing[@]} == 0 ]] || { echo "udp_dropped.sh needs: ${missing[*]}" >&2; exit 2; }

source "$HERE/../serve.sh"
OUT="$(mkdir -p "${OUT:-$HERE/out-udp-dropped}" && cd "${OUT:-$HERE/out-udp-dropped}" && pwd)"
export OUT LINK="${LINK:-fallback}"
if [[ $DROP == port ]]; then
  python3 -I -c 'import socket, sys, time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", int(sys.argv[1]))); time.sleep(86400)' "$SILENT_PORT" &
  SILENT=$!
  trap 'kill "$SILENT"' EXIT
  export WT_PORT=$SILENT_PORT
  echo "no rule; wt_url names UDP $SILENT_PORT, bound and silent" | tee "$OUT/rule.txt"
elif [[ $DROP == rule ]]; then
  # No interface named: the emulator's 10.0.2.2 arrives on this host's loopback, a phone's dial on its network's.
  RULE=(INPUT -p udp --dport "$SERVER_PORT" -j DROP)
  sudo iptables -I "${RULE[@]}"
  trap 'sudo iptables -D "${RULE[@]}"' EXIT
  sudo iptables -S INPUT | grep -- "--dport $SERVER_PORT" | tee "$OUT/rule.txt"
else
  echo "no rule" | tee "$OUT/rule.txt"
fi
ROUNDS="${ROUNDS:-5}" VISITS=first "$HERE/run.sh" "$@"
# The server logs to stdout (server/src/main.rs, tracing's default writer): server.log holds only its errors.
quic=$(cat "$OUT"/host-*/server.out | grep -c 'session path' || true)
echo "drop=$DROP quic_sessions_at_the_server=$quic$([[ $DROP == 0 || $quic == 0 ]] || echo ' VOID: UDP reached the server')" | tee "$OUT/udp-dropped.txt"
python3 -I -c 'import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line); p = (r["result"] or {}).get("page") or {}
    over = {True: "over the WebSocket", False: "over WebTransport"}.get(p.get("overWebSocket"), "carrier unread")
    print(r["round"], r["visit"], "exact" if p.get("n") and p.get("exact") == p.get("n") else "not exact", over, p.get("error") or p.get("status", "")[:160])' \
  "$OUT/rows.jsonl" | tee -a "$OUT/udp-dropped.txt"
