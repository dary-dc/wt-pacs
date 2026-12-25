#!/usr/bin/env bash
# The native phone plan's A5: run.sh's first visit, 5 rounds, the shell in its fallback form (LINK=fallback), with the
# series server's UDP port dropped on this host by a firewall rule added here and removed at exit; DROP=0, the same
# visits with no rule. Void when the rule is in place and the server's log shows a QUIC session: the rule did not hold.
#   lab/viewer-shell/android/udp_dropped.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   as run.sh, OUT= and APK= too; sudo
#   docs/native/evidence/viewer-in-app-shell.md §A network that drops UDP
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/../serve.sh"
OUT="$(mkdir -p "${OUT:-$HERE/out-udp-dropped}" && cd "${OUT:-$HERE/out-udp-dropped}" && pwd)"
DROP="${DROP:-1}"
export OUT LINK="${LINK:-fallback}"
# No interface named: the emulator's 10.0.2.2 arrives on this host's loopback, a phone's dial on its network's.
RULE=(INPUT -p udp --dport "$SERVER_PORT" -j DROP)
if [[ $DROP == 1 ]]; then
  sudo iptables -I "${RULE[@]}"
  trap 'sudo iptables -D "${RULE[@]}"' EXIT
fi
sudo iptables -S INPUT | grep -- "--dport $SERVER_PORT" | tee "$OUT/rule.txt" || echo "no rule" | tee "$OUT/rule.txt"
ROUNDS=5 VISITS=first "$HERE/run.sh" "$@"
# The server logs to stdout (server/src/main.rs, tracing's default writer): server.log holds only its errors.
quic=$(cat "$OUT"/host-*/server.out | grep -c 'session path' || true)
echo "drop=$DROP quic_sessions_at_the_server=$quic$([[ $DROP == 0 || $quic == 0 ]] || echo ' VOID: UDP reached the server')" | tee "$OUT/udp-dropped.txt"
python3 -I -c 'import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line); p = (r["result"] or {}).get("page") or {}
    over = {True: "over the WebSocket", False: "over WebTransport"}.get(p.get("overWebSocket"), "carrier unread")
    print(r["round"], r["visit"], "exact" if p.get("n") and p.get("exact") == p.get("n") else "not exact", over, p.get("error") or p.get("status", "")[:160])' \
  "$OUT/rows.jsonl" | tee -a "$OUT/udp-dropped.txt"
