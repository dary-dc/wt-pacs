#!/bin/bash
# lab/visit-report/mut-page.sh — each mutant of the page's telemetry applied alone; lab/visit-report/check.mjs must fail. About 2 min each.
cd "$(git rev-parse --show-toplevel)"
P=client/viewer/viewer.js; tmp=$(mktemp)
mutate() { # name old new
  cp $P "$tmp"
  python3 -c "import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,('count',s.count(o));open(p,'w').write(s.replace(o,n))" $P "$2" "$3" || { echo "NOAPPLY $1"; return; }
  out=$(NODE_PATH=$(npm root -g) timeout 600 node lab/visit-report/check.mjs 2>&1)
  if [ $? -eq 0 ]; then echo "SURVIVED $1"; else echo "KILLED $1: $(grep FAIL <<<"$out" | head -2 | tr '\n' ' ')"; fi
  cp "$tmp" $P
}
mutate "the address asks all the same" 'if (visit.asked || visit.by === "address") return;' 'if (visit.asked) return;'
mutate "no send at the fill" '    visit.filled ||= p.fillMs !== null;
' ''
mutate "turned on after the fill, no send at the fill" '  if (on) polled();
  sendFilled();' '  if (on) polled();'
mutate "the fill's send more than once" ' || visit.fillSent) return;' ') return;'
mutate "the address keeps a choice" '  if (by === "user") choose(on);' '  choose(on);'
mutate "the address shows no panel" '    telemetryEl.hidden = false;
    sending(true, "address");' '    sending(true, "address");'
