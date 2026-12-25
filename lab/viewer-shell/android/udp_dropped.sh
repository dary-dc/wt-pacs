#!/usr/bin/env bash
# The native phone plan's A5: run.sh's first visit, 5 rounds, with the series server's UDP port dropped on this host by a
# firewall rule added here and removed at exit. Void when the server's log shows a QUIC session: the rule did not hold.
#   lab/viewer-shell/android/udp_dropped.sh SERIES.sbnd METADATA.json WEBVIEW_LABEL   as run.sh, OUT= and APK= too; sudo
#   docs/native/evidence/viewer-in-app-shell.md §A network that drops UDP
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
source "$HERE/../serve.sh"
OUT="$(mkdir -p "${OUT:-$HERE/out-udp-dropped}" && cd "${OUT:-$HERE/out-udp-dropped}" && pwd)"
export OUT
# The relay dials the server at 127.0.0.1 (serve.sh), so the IPv4 table holds every packet the rule must drop.
RULE=(INPUT -p udp --dport "$SERVER_PORT" -j DROP)
sudo iptables -I "${RULE[@]}"
trap 'sudo iptables -D "${RULE[@]}"' EXIT
sudo iptables -S INPUT | grep -- "--dport $SERVER_PORT" | tee "$OUT/rule.txt"
ROUNDS=5 VISITS=first "$HERE/run.sh" "$@"
quic=$(cat "$OUT"/host-*/server.log | grep -c 'session path' || true)
echo "quic_sessions_at_the_server=$quic$([[ $quic == 0 ]] || echo ' VOID: UDP reached the server')" | tee "$OUT/udp-dropped.txt"
python3 -I -c 'import json, sys
for line in open(sys.argv[1]):
    r = json.loads(line); p = (r["result"] or {}).get("page") or {}
    print(r["round"], r["visit"], "exact" if p.get("n") and p.get("exact") == p.get("n") else "not exact", p.get("error") or p.get("status", "")[:160])' \
  "$OUT/rows.jsonl" | tee -a "$OUT/udp-dropped.txt"
