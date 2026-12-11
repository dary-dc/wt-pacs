#!/usr/bin/env bash
# toggle.sh run <block_s> <blocks> <log> | read | restore: tcp_slow_start_after_idle in every TCP sender's network
# namespace, switched on the host's clock in blocks 0, 1, 1, 0, ..., each read back at its start and end; 1 at the end.
# docs/queue/TCP-IDLE-CHECK.md
set -uo pipefail
KEY=net.ipv4.tcp_slow_start_after_idle
CONTAINERS=(wt-pacs-web-1 wt-pacs-server-1 wt-pacs-h3)
CYCLE=(0 1 1 0)

# each namespace's value, read back; with a value, written first
each() {
  [[ -n ${1:-} ]] && sysctl -qw "$KEY=$1"
  local out="host=$(sysctl -n "$KEY")" c pid
  for c in "${CONTAINERS[@]}"; do
    pid=$(docker inspect -f '{{.State.Pid}}' "$c" 2>/dev/null || echo 0)
    if ((pid > 0)) && { [[ -z ${1:-} ]] || nsenter -t "$pid" -n sysctl -qw "$KEY=$1"; }; then
      out+=" $c=$(nsenter -t "$pid" -n sysctl -n "$KEY")"
    else
      out+=" $c=absent"
    fi
  done
  echo "$out"
}

case ${1:-} in
  read) echo "$(date -u +%s%3N),read,-,$(each)" ;;
  restore) echo "$(date -u +%s%3N),restore,1,$(each 1)" ;;
  run)
    block=${2:?block_s} blocks=${3:?blocks} log=${4:?log}
    trap 'echo "$(date -u +%s%3N),end,1,$(each 1)" >>"$log"; exit' EXIT TERM INT
    for ((k = 0; k < blocks; k++)); do
      v=${CYCLE[k % 4]}
      echo "$(date -u +%s%3N),$k,$v,$(each "$v")" >>"$log"
      sleep "$block" & wait $!
      echo "$(date -u +%s%3N),$k-read,$v,$(each)" >>"$log"
    done ;;
  *) echo "toggle.sh run <block_s> <blocks> <log> | read | restore" >&2; exit 2 ;;
esac
