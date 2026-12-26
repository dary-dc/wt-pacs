#!/usr/bin/env bash
# Runs relay_checks.sh once per mutant of lab/loopback-relay/src/lib.rs, then the unmutated tree; prints failing checks.
set -u
cd /home/user/wt-pacs
export CARGO_TARGET_DIR=$PWD/target
S=$1
F=lab/loopback-relay/src/lib.rs
cp $F $S/lib.rs.orig
declare -A M=(
  [no-forget]='s|^\(\s*\)shared.udp_dropped.lock().unwrap().remove(&network);|\1();|'
  [no-probe]='s|tokio::spawn(probe(session, shared.clone(), network));|let _ = probe;|'
  [forget-unanswered]='s|^\(\s*\)let Ok(connecting) = dial(&shared) else {|\1shared.udp_dropped.lock().unwrap().remove(\&network);\n\1let Ok(connecting) = dial(\&shared) else {|'
  [not-remembered]='s|shared.udp_dropped.lock().unwrap().insert(network);|();|'
)
for m in none "${!M[@]}"; do
  cp $S/lib.rs.orig $F
  [[ $m == none ]] || sed -i "${M[$m]}" $F
  cmp -s $F $S/lib.rs.orig && [[ $m != none ]] && { echo "$m: sed changed nothing"; continue; }
  (cd lab && cargo build -q --release -p loopback-relay 2>&1 | grep -E '^error' -A4)
  lab/page-whole/relay_checks.sh $S/mut-$m > $S/mut-$m.txt 2>&1
  echo "$m: exit $? failed: $(grep -o '"check": "[^"]*", "pass": false' $S/mut-$m.txt | cut -d'"' -f4 | tr '\n' ' ')"
done
cp $S/lib.rs.orig $F
(cd lab && cargo build -q --release -p loopback-relay)
