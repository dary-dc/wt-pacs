#!/usr/bin/env bash
# cells: name|env|args
S=/tmp/claude-0/-home-user-wt-pacs/20764b8c-4607-531d-b19d-2d9885db79f9/scratchpad
E=/home/user/wt-pacs/lab/switch-client/emulate.sh
OUTROOT=${OUTROOT:-$S/emu}
P="--ask pace --pace-ms 50 --frames 0-63"; F="--ask fill --frames 0-63"
while IFS='|' read -r name envs args; do
  [[ -z "$name" ]] && continue
  [[ -n "${ONLY:-}" && " $ONLY " != *" $name "* ]] && continue
  rm -rf "$OUTROOT/$name"; mkdir -p "$OUTROOT/$name"
  if env $envs timeout 200 "$E" "$OUTROOT/$name" $(eval echo "$args") >"$OUTROOT/$name/emulate.out" 2>&1; then r=ok; else r=failed; fi
  echo "$name $r $(grep -P '\tend\t' "$OUTROOT/$name/rows.tsv" | cut -f5)"
done <<'CELLS'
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
