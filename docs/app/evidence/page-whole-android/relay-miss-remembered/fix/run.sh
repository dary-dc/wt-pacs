#!/usr/bin/env bash
# relay_checks.sh once on the fix, once on its parent's lib.rs (b8d46921c), once per mutant of the fix; prints failing checks.
#   docs/app/evidence/page-whole-android/relay-miss-remembered/fix/run.sh OUT    root, as relay_checks.sh
set -u
cd "$(dirname "$0")/../../../../../.."
export CARGO_TARGET_DIR=$PWD/target
S=$(realpath -m "$1")
mkdir -p "$S"
F=lab/loopback-relay/src/lib.rs
cp $F "$S/lib.rs.orig"
declare -A M=(
  [no-forget]='s|^\(\s*\)shared.udp_dropped.lock().unwrap().remove(&network);|\1();|'
  [no-probe]='s|tokio::spawn(probe(session, shared.clone(), network));|let _ = probe;|'
  [forget-unanswered]='s|^\(\s*\)let Ok(connecting) = dial(&shared) else {|\1shared.udp_dropped.lock().unwrap().remove(\&network);\n\1let Ok(connecting) = dial(\&shared) else {|'
  [not-remembered]='s|shared.udp_dropped.lock().unwrap().insert(network);|();|'
)
for m in fixed parent "${!M[@]}"; do
  cp "$S/lib.rs.orig" $F
  case $m in
    fixed) ;;
    parent) git show b8d46921c:$F > $F ;;
    *) sed -i "${M[$m]}" $F; cmp -s $F "$S/lib.rs.orig" && { echo "$m: sed changed nothing"; continue; } ;;
  esac
  (cd lab && cargo build -q --release -p loopback-relay 2>&1 | grep -E '^error' -A4)
  lab/page-whole/relay_checks.sh "$S/$m" > "$S/$m.txt" 2>&1
  echo "$m: exit $? failed: $(grep -o '"check": "[^"]*", "pass": false' "$S/$m.txt" | cut -d'"' -f4 | tr '\n' ' ')"
done
cp "$S/lib.rs.orig" $F
(cd lab && cargo build -q --release -p loopback-relay)
