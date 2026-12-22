#!/usr/bin/env bash
# The emulated cells, each one run of emulate.sh, checked against the rows it must show (README §The emulated switch).
#   cells.sh OUT_ROOT [CELL...]   every cell, or those named; exit 1 when any cell misses
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(mkdir -p "$1" && cd "$1" && pwd)"
shift
P="--ask pace --pace-ms 50 --frames 0-63"
F="--ask fill --frames 0-63"
SWITCH="src=10.1.0.2->10.2.0.2"

has() { awk -F'\t' -v e="$1" -v n="$2" '$2 == e && index($5, n) { f = 1 } END { exit !f }' "$rows"; }
check() {
  if "$@"; then return; fi
  echo "  missed: $*"
  missed=1
}
lacks() { ! has "$@"; }
# udp_rx at most 3.5% over the frames' bytes: 2.4-2.7% in every run that ended done (README), past it a count is doubled.
lean() {
  awk -F'\t' '$2 == "last_byte" { b += $4 } $2 == "end" { n = split($5, kv, /[ =]/); for (i = 1; i < n; i++) v[kv[i]] = kv[i + 1] }
    END { exit !(v["udp_rx"] <= 1.035 * (b + v["twice"])) }' "$rows"
}

failed=()
while IFS='|' read -r name envs args; do
  [[ $# -gt 0 && " $* " != *" $name "* ]] && continue
  out="$ROOT/$name"
  rm -rf "$out"
  env $envs timeout 240 "$HERE/emulate.sh" "$out" $args >"$ROOT/$name.log" 2>&1
  rows="$out/rows.tsv"
  missed=0
  echo "$name: $(awk -F'\t' '$2 == "end" { print $5 }' "$rows")"
  if [[ $name == none-os-fill ]]; then
    check has end timeout
    check has change "os $SWITCH"
  else
    check has end done
    check lean
  fi
  case $name in
    migrate-os-*) check has change "os $SWITCH"; check has move socket=1; check has end conns=1 ;;
    reconnect-0rtt-os-pace) check has change "os $SWITCH"; check has handshake "conn=1 0rtt"; check has end conns=2 ;;
    reconnect-os-pace-b-late-35) check has error "dial: handshake: timed out"; check has end conns=3 ;;
    reconnect-os-*) check has change "os $SWITCH"; check has dial "conn=1 socket=1"; check has end conns=2 ;;
    migrate-stall-*) check has change "send_error $SWITCH"; check has move socket=1; check has end conns=1 ;;
    reconnect-stall-*) check has change "send_error $SWITCH"; check has dial "conn=1 socket=1"; check has end conns=2 ;;
    none-os-pace) check has dial "bound=0.0.0.0"; check has change "os $SWITCH"; check lacks move ""; check has end conns=1 ;;
  esac
  [[ $missed == 1 ]] && failed+=("$name")
done <<CELLS
migrate-os-pace||--mode migrate $P
migrate-os-fill||--mode migrate $F
reconnect-os-pace||--mode reconnect $P
reconnect-os-fill||--mode reconnect $F
reconnect-0rtt-os-pace||--mode reconnect --zero-rtt $P
migrate-stall-pace||--mode migrate --trigger stall $P
reconnect-stall-pace||--mode reconnect --trigger stall $P
migrate-stall-pace-937||--mode migrate --trigger stall --ask pace --pace-ms 937 --frames 0-11
none-os-pace||--mode none $P
none-os-fill||--mode none $F
reconnect-os-pace-b-late-35|B_LATE=35|--mode reconnect $P
CELLS

[[ ${#failed[@]} == 0 ]] && echo "every cell as expected" || { echo "missed: ${failed[*]}"; exit 1; }
