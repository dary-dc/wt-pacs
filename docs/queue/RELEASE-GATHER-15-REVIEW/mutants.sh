#!/usr/bin/env bash
# The reviewer's own mutants (none of them the gatherer's) on gather 15's joined tree: apply, run, expect red, revert.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
mutate() { # id file old new cmd...
  local id=$1 f=$2 old=$3 new=$4; shift 4
  python3 -I - "$f" "$old" "$new" <<'PY' || { echo "$id not-applied"; return; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1, s.count(o); open(p,"w").write(s.replace(o,n))
PY
  if "$@" > /tmp/mutant.log 2>&1; then echo "$id SURVIVED"; else echo "$id killed: $(grep -oE '^---- [^ ]+|FAIL .{0,90}' /tmp/mutant.log | head -3 | tr '\n' ' ')"; fi
  git checkout -q -- "$f"
}
P=server/src/transport/planner.rs V=client/native/src/view.rs D=client/transport/downloader.js
srv() { cargo test -q -p series-server --lib transport::planner; }
nat() { cargo test -q -p native-client --features decode --lib -- view::; }
dl() { timeout 300 node client/transport/downloader.test.mjs | grep -q '^all\|passed' && ! node client/transport/downloader.test.mjs 2>&1 | grep -q 'FAIL'; }
dl() { out=$(timeout 300 node client/transport/downloader.test.mjs 2>&1); s=$?; echo "$out" | grep FAIL; [[ $s -eq 0 ]] && ! grep -q FAIL <<<"$out"; }
case "${1:-all}" in srv|all)
mutate P1-names-unfiltered $P "                        .filter(|a| exact_room || !self.is_exact(a))
" "" srv
mutate P2-fill-to-frames $P "fill_range(from, to, self.exact_from.unwrap_or(self.frames))" "fill_range(from, to, self.frames)" srv
mutate P3-exact-ends-fill $P "            if !self.is_exact(&ask) {
                self.fill = None;
            }" "            self.fill = None;" srv
;;& dl|all)
mutate D1-dialMs-any-epoch $D 'if (ep === epoch && e?.name === "DialTimeoutError")' 'if (e?.name === "DialTimeoutError")' dl
mutate D2-fallback-any-epoch $D 'if (!cfg.fallback || ep !== epoch || !(overWebSocket || e?.unreached)) throw e;' 'if (!cfg.fallback || !(overWebSocket || e?.unreached)) throw e;' dl
mutate D3-overtake-keeps-dialling $D '  asksInFlight = 0;
  dialling = null;' '  asksInFlight = 0;' dl
;;& nat|all)
mutate V1-refetch-counts-as-delivered $V 'if let (Some(owed), false) = (&owed, d.refetch) {' 'if let (Some(owed), _) = (&owed, d.refetch) {' nat
mutate V2-view-change-ignored $V '                        owed.send_replace(view.borrow_and_update().clone());' '                        view.borrow_and_update();' nat
;; esac
