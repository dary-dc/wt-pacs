#!/usr/bin/env bash
# The review's arms on the tip's relay_checks.sh: parent b8d46921c, the author's four mutants, miss-only, fixed under CPU load x2.
set -u
cd /tmp/wt-tip
export CARGO_TARGET_DIR=/tmp/wt-tip/target
R=$1; F=lab/loopback-relay/src/lib.rs
cp $F $R/lib.rs.orig
declare -A M=(
  [no-forget]='s|^\(\s*\)shared.udp_dropped.lock().unwrap().remove(&network);|\1();|'
  [no-probe]='s|tokio::spawn(probe(session, shared.clone(), network));|let _ = probe;|'
  [forget-unanswered]='s|^\(\s*\)let Ok(connecting) = dial(&shared) else {|\1shared.udp_dropped.lock().unwrap().remove(\&network);\n\1let Ok(connecting) = dial(\&shared) else {|'
  [not-remembered]='s|shared.udp_dropped.lock().unwrap().insert(network);|();|'
)
build() { (cd lab && cargo build -q --release -p loopback-relay 2>&1 | grep -E '^error' -A4); }
one() { lab/page-whole/relay_checks.sh "$R/$1" > "$R/$1.txt" 2>&1; echo "$1: exit $? failed: $(grep -o '"check": "[^"]*", "pass": false' "$R/$1/relay-checks.jsonl" | cut -d'"' -f4 | tr '\n' ' ')" >> $R/summary.txt; }
for m in parent miss-only "${!M[@]}"; do
  cp $R/lib.rs.orig $F
  case $m in
    parent) git show b8d46921c:$F > $F ;;
    miss-only) python3 - $F <<'PY'
import sys; p=sys.argv[1]; s=open(p).read()
a="""        if shared.udp_dropped.lock().unwrap().contains(&network) {
            tokio::spawn(probe(session, shared.clone(), network));
        }
"""
assert a in s; s=s.replace(a,"")
b="shared.udp_dropped.lock().unwrap().insert(network);\n"
assert s.count(b)==1; s=s.replace(b,b+"                    tokio::spawn(probe(session, shared.clone(), network));\n")
open(p,'w').write(s)
PY
    ;;
    *) sed -i "${M[$m]}" $F ;;
  esac
  cmp -s $F $R/lib.rs.orig && { echo "$m: changed nothing" >> $R/summary.txt; continue; }
  git diff --no-index $R/lib.rs.orig $F > $R/$m.diff
  build; one $m
done
cp $R/lib.rs.orig $F; build
for i in 1 2; do
  for c in $(seq $(nproc)); do (while :; do :; done) & done
  one fixed-loaded-$i
  kill $(jobs -p) 2>/dev/null; wait 2>/dev/null
done
echo ARMS-END >> $R/summary.txt
