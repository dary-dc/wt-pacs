# ABBA per round, a fresh node per visit; rows to cells.jsonl.
cd "${ARMS:?a directory holding parent/ and branch/ worktrees, each with .probe/timed.mjs, and cell.mjs}"
IFS="|" read -ra SPECLIST <<< "${SPECS:-300 74 60 19:2|100 74 60 19:4|50 74 60 19:4}"
for spec in "${SPECLIST[@]}"; do
  set -- ${spec%%:*}; rounds=${spec##*:}
  for r in $(seq 1 $rounds); do
    for arm in parent branch branch parent; do
      s=$SECONDS; out=$(timeout 300 node cell.mjs $arm "$@" 2>/dev/null); rc=$?; echo "{\"round\":$r,\"secs\":$((SECONDS-s)),\"exit\":$rc,\"row\":${out:-null}}" >> cells.jsonl
    done
  done
done
echo done >> cells.jsonl
