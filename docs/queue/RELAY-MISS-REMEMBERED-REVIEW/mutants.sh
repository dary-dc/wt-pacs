#!/usr/bin/env bash
# Reran by RELAY-MISS-REMEMBERED-REVIEW in its container on claude/relay-miss-remembered b8d46921c (work tree /tmp/wt-tip); arg: scratch dir.
set -u
cd /tmp/wt-tip
export CARGO_TARGET_DIR=/tmp/wt-target
S=$1
F=lab/loopback-relay/src/lib.rs
cp $F $S/lib.rs.orig
git show 7268ee38d:$F > $S/lib.rs.parent
declare -A M=(
  [no-forget]='s|^\(\s*\)shared.udp_dropped.lock().unwrap().remove(&network);|\1();|'
  [no-probe]='s|tokio::spawn(probe(session, shared.clone(), network));|let _ = probe;|'
  [forget-unanswered]='s|^\(\s*\)let Ok(connecting) = dial(&shared) else {|\1shared.udp_dropped.lock().unwrap().remove(\&network);\n\1let Ok(connecting) = dial(\&shared) else {|'
  [not-remembered]='s|shared.udp_dropped.lock().unwrap().insert(network);|();|'
  [probe-awaited]='s|tokio::spawn(probe(session, shared.clone(), network));|probe(session, shared.clone(), network).await;|'
)
for m in parent probe-awaited no-forget no-probe forget-unanswered not-remembered; do
  if [[ $m == parent ]]; then cp $S/lib.rs.parent $F; else cp $S/lib.rs.orig $F; sed -i "${M[$m]}" $F; cmp -s $F $S/lib.rs.orig && { echo "$m: sed changed nothing"; continue; }; fi
  (cd lab && cargo build -q --release -p loopback-relay 2>&1 | grep -E '^error' -A4)
  timeout 600 lab/page-whole/relay_checks.sh $S/mut-$m > $S/mut-$m.txt 2>&1
  echo "$m: exit $? failed: $(grep -o '"check": "[^"]*", "pass": false' $S/mut-$m.txt | cut -d'"' -f4 | tr '\n' ' ')"
done
cp $S/lib.rs.orig $F
(cd lab && cargo build -q --release -p loopback-relay)
git -C /tmp/wt-tip status --short
