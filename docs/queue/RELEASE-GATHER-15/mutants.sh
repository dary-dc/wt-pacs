#!/usr/bin/env bash
# Each review's mutants redone on gather 15's joined tree: apply, run the named tests, expect red, revert.
# INGEST_BUILD must name built decoders for the native mutants.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
mutate() { # id file old new cmd...
  local id=$1 f=$2 old=$3 new=$4; shift 4
  python3 - "$f" "$old" "$new" <<'PY' || { echo "$id not-applied"; return; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1, s.count(o); open(p,"w").write(s.replace(o,n))
PY
  if "$@" > /tmp/mutant.log 2>&1; then echo "$id SURVIVED"; else echo "$id killed: $(grep -oE '^---- [^ ]+' /tmp/mutant.log | cut -c6- | tr '\n' ' ')"; fi
  git checkout -q -- "$f"
}
P=server/src/transport/planner.rs V=client/native/src/view.rs
srv() { cargo test -q -p series-server --lib transport::planner; }
nat() { cargo test -q -p native-client --features decode --lib -- view::; }
mutate S07-1046 $P "self.exact_from.is_some_and(|n| *f >= n)" "self.exact_from.is_some_and(|n| *f > n)" srv
mutate R1-1026 $P "position(|a| exact_room || !self.is_exact(a))" "position(|_| true)" srv
mutate R2-1026 $P "self.exact_from.is_some_and(|n| *f >= n) && *f < self.frames" "self.exact_from.is_some_and(|n| *f >= n)" srv
mutate N1-1042 $V "                            w.retain(|&i| i != d.index);
" "" nat
mutate N2-idle $V "                tokio::time::sleep(RETRY).await;
                if want.wait_for(|w| !w.is_empty()).await.is_err() {" "                tokio::time::sleep(RETRY).await;
                if want.wait_for(|_| true).await.is_err() {" nat
