# the relay's sessions added by each page-kept visit (run.sh's own stop guards only the first): a3_relay.sh COST_DIR RUN_PID
seen=0; declare -A done_
look(){ for v in "$1"/*-kept/visit.json; do [ -s "$v" ] || continue; d=$(basename "$(dirname "$v")"); [ -n "${done_[$d]:-}" ] && continue
  now=$(grep -c ' session ' "$1/host-kept/relay.log"); add=$((now-seen)); seen=$now; done_[$d]=1
  [ $add -gt 0 ] && echo "$d relay sessions +$add" || echo "$d NO RELAY SESSION"; done; }
while kill -0 $2 2>/dev/null; do look "$1"; sleep 2; done; look "$1"
